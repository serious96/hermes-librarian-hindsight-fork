# Hermes Librarian + Hindsight — Fork Kit (empty-bank replication)

> **For the next agent:** building a **new host** that replicates this
> ecosystem's Librarian + Hindsight setup from zero? Follow
> [`FORK.md`](FORK.md) top to bottom, then add the secrets in
> [`SECRETS-CHECKLIST.md`](SECRETS-CHECKLIST.md). Same profiles, same bank
> topology, same curated-review workflow — but the Hindsight banks and the
> built-in memory start **empty** and grow only by curation on the new host.

**Fork ≠ restore.** The sibling repo
[`serious96/hermes-librarian-hindsight-backup`](https://github.com/serious96/hermes-librarian-hindsight-backup)
is a point-in-time restore kit (it ships a `pg_dump` release asset with all
accumulated facts). **This repo never uses that dump.** If you find yourself
running `pg_restore` or downloading a `.pgdump`, stop — you are restoring,
not forking. Use the backup repo + its `RESTORE.md` for that job.

Source snapshot: **2026-12-13** · Source host: Fedora 45 (Server Edition),
all-root host, SELinux enforcing, Hermes Agent **v1.0.2** (config v57),
Python 3.14.9, PostgreSQL 18.3, `hindsight-api@1.3.1`, hindsight plugin 2.0.0,
advanced-delegation 1.2.1.

**This repo is secret-free by construction.** Every `.env` value, dashboard
password hash/secret, and Postgres password are excluded or redacted
(placeholders read `<redacted: see SECRETS-CHECKLIST.md>`). Verified before
push: no known secret value appears in any file; live values were only ever
compared by hash, never printed. There are **no release assets** in this
repo — nothing to download, nothing to restore.

## What's in here

| Path | What it is |
|---|---|
| `FORK.md` | The fork guide: step-by-step new-host build with empty banks, annotated `[FORK-DELTA]`s vs restore, skills, workflow, verification gates |
| `SECRETS-CHECKLIST.md` | Every secret this setup needs, where it lives, how to re-supply it — **no values** |
| `profiles/<p>.config.yaml` | Redacted `config.yaml` snapshots for all 6 profiles (shape/keys/models/delegation) |
| `soul/README.md` | Soul cores — the identity/boundary/principle cores each new profile's `SOUL.md` must be written from (orchestrator + librarian required; specialists as pattern). **No literal personas**: a fork may run a different setup |
| `builtins/<p>.MEMORY.md`, `<p>.USER.md` | Reference only: the source host's built-in files. **A fork starts empty — do not copy these in** (see FORK.md §6) |
| `hindsight/configs/<bank>.config.json` | Per-profile `$HERMES_HOME/hindsight/config.json` (plugin client config) |
| `hindsight/banks.json` | Source-host `GET /v1/default/banks` snapshot (bank IDs, fact counts, missions) — use the **missions**, not the counts |
| `hindsight/hindsight-api.service` + `.d/` | User systemd unit + drop-ins (memory caps, fd limits) |
| `hindsight/uvx-wrapper` | `/usr/local/bin/uvx` wrapper (uv needs `tool run`, a symlink fails) |
| `skills/default-orchestrator/` | Default (orchestrator) profile skill: routing, delegation verification, Librarian handoff, permission boundaries (+ Flow storyboard reference) |
| `skills/librarian-protocols/` | Librarian curation skill (SKILL.md + 4 references): lifecycle, Hindsight protocol, Postgres protocol, operations |
| `memory-review/` | Curated-review data plane: `prompt.txt`, `extract_transcripts.py`, `finalize_review.py`, `bin/hermes-default`, `state.json` (fresh checkpoint), `README.md` (lives under the **default** home by design) |
| `delegation/DELEGATION.md` | Who routes to whom (profile_routes maps, profile descriptions, model table) |
| `nightly-backup/hermes-backup.sh` | Full-host backup script template (audit paths before enabling — see FORK.md §8) |
| `systemd/` | Unit files: `hermes-backup.{service,timer}`, `hindsight-restart.{service,timer}` |
| `.gitleaks.toml` | Secret-scan config (run before every push) |

## The topology in one picture

```text
Hermes profiles (6)
  default      orchestrator        bank hermes-default     model <your provider/model>
  coder        engineering         bank hermes-coder       model <...>   [no advanced-delegation plugin — intentional]
  melati       creative CHIEF      bank hermes-melati      model <...>   (optional bot)
  penaskrip    script/copy worker  bank hermes-penaskrip   model <...>   reports to melati
  videografer  video/visual worker bank hermes-videografer model <...>   reports to melati
  librarian    knowledge curator   bank hermes-librarian   model <...>   (no bot)

Hindsight daemon (local_external, http://127.0.0.1:9177, hindsight-api@1.3.1)
  ├─ PostgreSQL 18.3 (system, db+role `hindsight`, pgvector + pg_trgm + btree_gin + pg_stat_statements)
  ├─ uvx wrapper → ~/.hermes/tools/uv-*/uv tool run   (symlink uvx FAILS)
  └─ all profiles: auto_retain=false, auto_recall=true, memory_mode=hybrid,
     mirror_builtin_memory=false, retain_cron=false, recall_cron=false
       recall: own bank + hermes-shared
         librarian additionally recalls hermes-default/-melati/-coder/-penaskrip/-videografer
         penaskrip/videografer additionally recall hermes-melati

Librarian scheduled review (cron, Mon/Thu 04:00 UTC, deliver local)
  reviews DEFAULT-profile transcripts → publishes to hermes-shared → private record in hermes-librarian
  helpers in ~/.hermes/memory-review/  (NOT under the librarian profile)

Model routing (profile_routes)
  default → coder, melati, librarian
  melati  → penaskrip, videografer (+ coder, librarian)
  workers → melati (up only; never peer-to-peer)
  librarian → coder, melati, librarian
  coder → none (intentional: no plugin; generic children only)
```

Fork starting point (the proof you're forking, not restoring): every bank's
`fact_count = 0` and built-in `MEMORY.md`/`USER.md` empty. The source host's
snapshot in `hindsight/banks.json` (shared 182, default 146, librarian 31,
melati 9, coder 6) is reference only. Legacy source-host banks (`hermes`,
`coder`, `melati`, `librarian`) are **not** part of the fork shape — don't
create them.

## Updating this fork kit

After changing the fork template (soul cores, skills, configs, prompt):

```bash
gitleaks detect --config .gitleaks.toml --no-git -v   # must be clean
git add -A && git commit -m "fork: <what changed>" && git push
```

Never commit `.env` values; `*.pgdump` is git-ignored by design in this repo
too (a fork that suddenly needs a dump is no longer a fork kit).

## Caveats

- Config snapshots are **templates, not bootable configs**: redacted
  values must be replaced per `SECRETS-CHECKLIST.md`, and models/providers
  may legitimately differ — what must match is the *structure* (plugins,
  memory provider, delegation backend, bank topology). Each profile's
  `SOUL.md` is written fresh from the cores in `soul/` (Step D of FORK.md),
  never copied as a persona.
- `coder` intentionally has **no** advanced-delegation plugin while its
  `config.yaml` still carries `delegation.backend: default`. Don't "fix".
- The review cron prompt lives in **two** places that must stay in sync:
  `~/.hermes/memory-review/prompt.txt` and the job's stored snapshot
  (`hermes -p librarian cron edit <id> --prompt ...`).
- SOUL files are identity cores, not project rules; if you change a SOUL, also
  check that profile's cron prompts for a stale report template.
