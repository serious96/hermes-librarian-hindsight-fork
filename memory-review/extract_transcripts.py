#!/usr/bin/env python3
"""Prepare compact conversation transcripts for the scheduled Hindsight memory review.

Reads the review checkpoint from state.json, exports every Hermes session whose
activity is newer than the checkpoint (via the supported `hermes sessions export`
CLI), drops non-conversation sources (cron/webhook/push/kanban/tool), and writes
compact markdown transcripts plus a manifest.json for the reviewing agent.

No direct database access is used: only the official `hermes sessions export`
command and the JSONL it produces.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

EXCLUDED_SOURCES = {"cron", "webhook", "push", "kanban", "tool"}
SESSION_ID_RE = re.compile(r"\b[a-z][a-z0-9_]*-(?:[0-9a-f]{16,})\b", re.IGNORECASE)

USER_CHAR_LIMIT = 1500
ASSISTANT_CHAR_LIMIT = 2200


def iso(ts: float | str | None) -> str:
    if ts is None or ts == "":
        return ""
    try:
        return datetime.fromtimestamp(float(ts), tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    except (TypeError, ValueError):
        return str(ts)


def parse_iso(value: str | None) -> datetime | None:
    if not value:
        return None
    text = value.strip()
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    try:
        dt = datetime.fromisoformat(text)
    except ValueError:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def clip(text: str, limit: int) -> str:
    text = (text or "").strip()
    if len(text) <= limit:
        return text
    head = limit * 2 // 3
    tail = limit - head - 20
    return text[:head] + "\n…[truncated]…\n" + text[-tail:]


def render_session(session: dict, limit: int) -> str:
    title = (session.get("title") or "").strip() or "(untitled)"
    lines = [
        f"# Session: {title}",
        f"- id: {session.get('id')}",
        f"- source: {session.get('source')}",
        f"- started: {iso(session.get('started_at'))}",
        f"- last active: {iso(session.get('last_activity_at'))}",
        "",
    ]
    body: list[str] = []
    for msg in session.get("messages") or []:
        role = (msg.get("role") or "").lower()
        if role not in {"user", "assistant"}:
            continue
        content = (msg.get("content") or "").strip()
        if not content:
            continue
        if role == "user":
            content = clip(content, USER_CHAR_LIMIT)
        else:
            content = clip(content, ASSISTANT_CHAR_LIMIT)
        stamp = iso(msg.get("timestamp"))
        body.append(f"## [{stamp}] {role}\n{content}\n")
    text = "\n".join(lines) + "\n" + "\n".join(body)
    if len(text) > limit:
        head = limit * 2 // 3
        tail = limit - head - 30
        text = text[:head] + "\n…[session truncated]…\n" + text[-tail:]
    return text


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--state", default=str(Path.home() / ".hermes/memory-review/state.json"))
    ap.add_argument("--work-dir", default=str(Path.home() / ".hermes/memory-review/work"))
    ap.add_argument("--overlap-minutes", type=int, default=60)
    ap.add_argument("--max-chars-per-session", type=int, default=12000)
    ap.add_argument("--max-total-chars", type=int, default=90000)
    ap.add_argument("--since", help="Override checkpoint (ISO-8601 UTC)")
    args = ap.parse_args()

    state_path = Path(args.state)
    state = {}
    if state_path.exists():
        try:
            state = json.loads(state_path.read_text())
        except Exception as exc:  # noqa: BLE001
            print(f"ERROR: cannot parse state file: {exc}", file=sys.stderr)
            return 2

    checkpoint = parse_iso(args.since) or parse_iso(state.get("last_success_utc"))
    if checkpoint is None:
        checkpoint = datetime.now(timezone.utc) - timedelta(days=14)
    window_start = checkpoint - timedelta(minutes=max(0, args.overlap_minutes))
    window_end = datetime.now(timezone.utc)

    free = shutil.disk_usage(str(Path.home())).free
    if free < 2 * 1024**3:
        print(
            json.dumps(
                {
                    "ok": False,
                    "error": f"low disk space: {free / 1024**3:.1f} GiB free (need >= 2 GiB)",
                }
            )
        )
        return 4

    run_id = window_end.strftime("%Y%m%d-%H%M%S")
    run_dir = Path(args.work_dir) / run_id
    (run_dir / "sessions").mkdir(parents=True, exist_ok=True)

    since_arg = window_start.strftime("%Y-%m-%d %H:%M:%S")
    export_path = run_dir / "hermes_sessions.jsonl"
    cmd = [
        os.environ.get("HERMES_BIN", "hermes"),
        "sessions",
        "export",
        "--format",
        "jsonl",
        "--newer-than",
        since_arg,
        str(export_path),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0 or not export_path.exists():
        print(
            json.dumps(
                {
                    "ok": False,
                    "error": "session export failed",
                    "returncode": proc.returncode,
                    "stdout": proc.stdout[-2000:],
                    "stderr": proc.stderr[-2000:],
                    "window_start": window_start.isoformat(),
                }
            )
        )
        return 3

    sessions: list[dict] = []
    excluded: dict[str, int] = {}

    def load_export(path: Path) -> list[dict]:
        loaded = []
        with path.open() as fh:
            for line in fh:
                line = line.strip()
                if not line:
                    continue
                try:
                    loaded.append(json.loads(line))
                except json.JSONDecodeError:
                    continue
        return loaded

    # Filtered exports only include sessions that have already ended; an open
    # session (e.g. a long-running CLI chat) is skipped by --newer-than. Add the
    # most recent sessions explicitly by id so live conversations are reviewed
    # once they are quiet, then filter on last_activity_at below.
    seen_ids = set()
    for session in load_export(export_path):
        sid = str(session.get("id") or "")
        if sid:
            seen_ids.add(sid)
            sessions.append(session)

    extra_ids: list[str] = []
    try:
        listing = subprocess.run(
            [os.environ.get("HERMES_BIN", "hermes"), "sessions", "list", "--all", "--limit", "40"],
            capture_output=True,
            text=True,
            timeout=60,
        ).stdout
        for match in SESSION_ID_RE.findall(listing):
            if match not in seen_ids and match not in extra_ids:
                extra_ids.append(match)
    except Exception:
        extra_ids = []

    for sid in extra_ids:
        single = run_dir / f"active-{sid}.jsonl"
        proc_single = subprocess.run(
            [
                os.environ.get("HERMES_BIN", "hermes"),
                "sessions",
                "export",
                "--format",
                "jsonl",
                "--session-id",
                sid,
                str(single),
            ],
            capture_output=True,
            text=True,
            timeout=120,
        )
        if proc_single.returncode == 0 and single.exists():
            for session in load_export(single):
                if str(session.get("id") or "") == sid:
                    sessions.append(session)
            single.unlink(missing_ok=True)

    # De-duplicate by session id, then apply source/length/activity filters.
    unique: dict[str, dict] = {}
    for session in sessions:
        sid = str(session.get("id") or "")
        if sid and sid not in unique:
            unique[sid] = session
    sessions = list(unique.values())

    window_start_ts = window_start.timestamp()
    kept: list[dict] = []
    for session in sessions:
        source = (session.get("source") or "").lower()
        if source in EXCLUDED_SOURCES:
            excluded[source] = excluded.get(source, 0) + 1
            continue
        messages = session.get("messages") or []
        if len(messages) < 2:
            excluded["short"] = excluded.get("short", 0) + 1
            continue
        if not any((m.get("role") or "").lower() == "user" for m in messages):
            excluded["no_user"] = excluded.get("no_user", 0) + 1
            continue
        try:
            last_active = float(session.get("last_activity_at") or 0)
        except (TypeError, ValueError):
            last_active = 0.0
        if last_active and last_active < window_start_ts:
            excluded["stale"] = excluded.get("stale", 0) + 1
            continue
        kept.append(session)
    sessions = kept

    # Newest activity first so the total budget keeps the most relevant sessions.
    sessions.sort(key=lambda s: float(s.get("last_activity_at") or 0), reverse=True)

    manifest_sessions: list[dict] = []
    skipped: list[dict] = []
    total_chars = 0
    for idx, session in enumerate(sessions, start=1):
        sid = str(session.get("id") or "")
        title = (session.get("title") or "").strip() or "(untitled)"
        rendered = render_session(session, args.max_chars_per_session)
        if total_chars + len(rendered) > args.max_total_chars and manifest_sessions:
            skipped.append({"id": sid, "title": title, "reason": "total_char_budget"})
            continue
        filename = f"{idx:03d}-{sid.replace('local-', '')[:12]}.md"
        (run_dir / "sessions" / filename).write_text(rendered, encoding="utf-8")
        total_chars += len(rendered)
        manifest_sessions.append(
            {
                "id": sid,
                "title": title,
                "source": session.get("source"),
                "started_at": iso(session.get("started_at")),
                "last_active_at": iso(session.get("last_activity_at")),
                "message_count": session.get("message_count"),
                "file": str(run_dir / "sessions" / filename),
                "chars": len(rendered),
            }
        )

    manifest = {
        "run_id": run_id,
        "window_start": window_start.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "window_end": window_end.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "generated_at": window_end.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "sessions_reviewed": len(manifest_sessions),
        "total_transcript_chars": total_chars,
        "sessions": manifest_sessions,
        "skipped_sessions": skipped,
        "excluded_session_counts": excluded,
        "run_dir": str(run_dir),
    }
    manifest_path = run_dir / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

    summary = {
        "ok": True,
        "run_id": run_id,
        "window_start": manifest["window_start"],
        "window_end": manifest["window_end"],
        "sessions_reviewed": manifest["sessions_reviewed"],
        "total_transcript_chars": total_chars,
        "skipped_sessions": len(skipped),
        "excluded": excluded,
        "manifest": str(manifest_path),
        "run_dir": str(run_dir),
    }
    print(json.dumps(summary))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
