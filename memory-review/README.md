# Curated memory review (Hindsight)

Recurring, selective review of Hermes conversations into curated long-term memory.

## Schedule

- Cron job: `519117e095c3` — "Curated memory review (Hindsight)", owned by the `librarian` profile
- Schedule: `0 4 * * 1,4` in UTC (VPS local timezone is UTC), i.e. Monday and Thursday 04:00 UTC, once per scheduled day.
- Delivery: local (run output under `/root/.hermes/profiles/librarian/cron/output/519117e095c3/`; full report written to `reports/`).
- Catch-up: on — a run missed while the host was off fires once on return.

## Profile placement

The job runs as the `librarian` profile but curates the **default** profile's data plane — the sessions, bank and memory files every normal chat uses:

- Sessions: `/root/.hermes`, read through `bin/hermes-default` (forces `hermes -p default`; passed as `HERMES_BIN` in STEP 1 of the prompt).
- Hindsight banks: the librarian's own bank is `hermes-librarian` (its hindsight tools write there); approved knowledge is published to the shared bank `hermes-shared` with the CLI retain command in STEP 3. Its recall additionally covers `hermes-shared`, `hermes-default`, `hermes-melati` and `hermes-coder` (read-only). It never writes to a specialist bank.
- Built-in memory: `/root/.hermes/memories/MEMORY.md` and `USER.md`, edited directly with read_file + patch. The `memory` tool must not be used: it would write the librarian profile's own files.

## Memory policy

- Built-in Hermes memory (MEMORY.md / USER.md) stays enabled and is the home for operational context and user preferences.
- Hindsight is the curated long-term knowledge base (bank `hermes`): auto-retain OFF, auto-recall ON, manual/curated writes only.
- Scheduled reviews are the only routine writers to Hindsight. Sub-agents and cron runs are not auto-retained.
- Automatic mirroring of built-in memory writes into Hindsight is disabled to keep the bank curated.

Relevant config (per profile, `$HERMES_HOME/hindsight/config.json`):
`auto_retain=false`, `auto_recall=true`, `mirror_builtin_memory=false`,
`retain_cron=false`, `recall_cron=false`, `memory_mode=hybrid`; `bank_id` is
`hermes-default` / `hermes-melati` / `hermes-coder` / `hermes-librarian`, and
`recall_additional_banks` adds `hermes-shared` for every profile plus the three
specialist banks for the librarian.

## Files

- `state.json` — checkpoint. `last_success_utc` is advanced only after a fully successful review; failed runs keep the old checkpoint so the same window is retried.
- `extract_transcripts.py` — reads the checkpoint, exports sessions active since then with `hermes sessions export` (including still-open sessions, exported explicitly by id), drops cron/webhook/push/kanban/tool sources, and writes compact transcripts + `manifest.json` under `work/<run_id>/`. Refuses to run with < 2 GiB free disk.
- `finalize_review.py` — atomically records success/failure in `state.json`; success advances the checkpoint, failure records the error and leaves the checkpoint unchanged.
- `bin/hermes-default` — wrapper that runs `hermes -p default`, so the helper's session export always targets the default profile even when the job runs under `librarian`.
- `prompt.txt` — the exact cron prompt (data plane, analysis, dedupe, retain format, MEMORY/USER review, skill evaluation, report template, finalize).
- `reports/` — one markdown report per review.
- `work/` — per-run transcripts and manifests (safe to prune old runs manually).

## Review guarantees

- Retrieval failure is never reported as success; checkpoint stays put.
- Overlap is 60 minutes; repeated or overlapping reviews are idempotent because every candidate is checked with `hindsight_recall` before retaining, and Hindsight observations consolidate duplicates.
- A Hindsight contradiction is retained as a dated new conclusion that names the superseded finding, preserving history.
- Every publication is read back before it is counted (STEP 3b): an unconfirmed or still-processing write is reported as pending, never as a success.
- Only the Librarian writes to `hermes-shared`; its own bookkeeping goes to `hermes-librarian`, and it never writes to a specialist bank.
- Reports follow the Librarian reporting standard — Scope, Findings, Actions, Evidence, Verification, Risks and Next Steps — and distinguish completed actions from recommendations and unverified attempts.
- Hermes cron skips a fire when the same job is already running, so reviews never overlap.
- Each report records exact counts and distinguishes completed changes from pending approvals.

## Manual use

Run now:

    hermes -p librarian cron run 519117e095c3

Inspect:

    hermes -p librarian cron runs 519117e095c3
    hermes -p librarian cron list

Transcript prep only (no LLM, dry inspection):

    HERMES_BIN=/root/.hermes/memory-review/bin/hermes-default \
        /root/.hermes/tools/python-3.14.9+20261021-linux-x64/bin/python \
        /root/.hermes/memory-review/extract_transcripts.py

Restore an older checkpoint (to re-review a period): edit `last_success_utc` in `state.json`
to the desired ISO timestamp, then run the job. Dedupe prevents duplicate memories.

`hermes cron run` blocks while the job executes. If the calling shell dies early (short
tool timeout), the execution row can read `unknown` until the worker finishes and records
itself; the run itself still completes. Trigger it in the background or with a generous timeout.

## Test record (2026-12-09)

- Run 1 (`20261209-103008`): 4 sessions reviewed, 2 curated memories created, MEMORY.md updated (518/2200 chars), report written, checkpoint advanced.
- Run 2 (`20261209-103500`): 3 sessions reviewed (60-min overlap), prior findings recognized and not duplicated; 1 new memory created for genuinely new implementation facts; report written.
- Run 3 (`20261209-103931`): 3 sessions reviewed; deployment/architecture/pipeline cluster recognized as already retained and skipped as a duplicate cluster; 1 new technical finding (cron interpreter one-liners blocked approval-free) retained; report written.
- Auto-retain check: `memory_units` remained 51 → 51 after a normal `hermes chat` turn. Auto-recall check: a normal chat answered from recalled Hindsight facts (`RECALL ... 51 facts`).
- Failure-path check: on a copy of `state.json`, a simulated failed review left `last_success_utc` unchanged and recorded the error; a success advanced it.
- Run 4 (`20261209-1318`, first run owned by the `librarian` profile): 15 default-profile sessions reviewed through `bin/hermes-default`, 4 curated memories written to bank `hermes`, MEMORY.md 2136/2200 and USER.md 422/1375 updated directly, report `reports/2026-12-09-1318.md`, checkpoint advanced to `2026-12-09T13:13:52Z`.
- Run 5 (`20261209-1332`, first run on the Librarian reporting standard): 8 sessions reviewed, 6 duplicate clusters skipped, 2 memories retained and read back by document id (`b3cebb5c`, `73fc51dd`; tags verified, incl. `status:unresolved`), MEMORY.md/USER.md unchanged, report `reports/2026-12-09-1332.md`.
- Run 6 (`20261209-140432`, first run on the five-bank topology): 12 sessions reviewed, 6 duplicate clusters declined, 2 memories published to `hermes-shared` (`review-20261209-140432-1/-2`, read back via `document get`), private run record kept in `hermes-librarian`, MEMORY.md bank references corrected, report `reports/2026-12-09-1415.md`.
