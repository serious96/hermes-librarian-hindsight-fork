#!/usr/bin/env python3
"""Record the outcome of a scheduled Hindsight memory review.

On success, advance last_success_utc to the reviewed window end and record the
report path. On failure, keep the previous checkpoint so the missed window is
retried by the next run; record the error instead.
"""

from __future__ import annotations

import argparse
import json
import os
import tempfile
from datetime import datetime, timezone
from pathlib import Path


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--state", default=str(Path.home() / ".hermes/memory-review/state.json"))
    ap.add_argument("--status", required=True, choices=["success", "failed"])
    ap.add_argument("--run-id", default="")
    ap.add_argument("--sessions", type=int, default=0)
    ap.add_argument("--window-start", default="")
    ap.add_argument("--window-end", default="")
    ap.add_argument("--report", default="")
    ap.add_argument("--error", default="")
    ap.add_argument("--checkpoint-at", default="", help="Override checkpoint to store (ISO UTC)")
    args = ap.parse_args()

    state_path = Path(args.state)
    state = {}
    if state_path.exists():
        try:
            state = json.loads(state_path.read_text())
        except Exception:
            state = {}

    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    state["last_run_id"] = args.run_id or state.get("last_run_id", "")
    state["last_run_at_utc"] = now
    state["last_run_status"] = args.status
    state["window_start_utc"] = args.window_start or state.get("window_start_utc", "")
    state["window_end_utc"] = args.window_end or state.get("window_end_utc", "")
    state["sessions_reviewed_last_run"] = args.sessions

    if args.status == "success":
        state["last_success_utc"] = args.checkpoint_at or args.window_end or now
        state["last_success_at_utc"] = now
        state["last_error"] = None
        if args.report:
            state["last_report"] = args.report
    else:
        state["last_error"] = args.error or "review failed (no error detail provided)"
        state["last_failure_at_utc"] = now

    state_path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=str(state_path.parent), prefix=".state-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(state, fh, indent=2)
            fh.write("\n")
        os.replace(tmp, state_path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)

    print(json.dumps(state, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
