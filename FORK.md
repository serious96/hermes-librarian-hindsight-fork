# FORK — new host, empty banks (replicate the Librarian + Hindsight setup from zero)

**For the next agent:** you are building a **new host** that *replicates* this
ecosystem's shape — same profiles, same bank topology, same curated-review
workflow — but starts with **empty Hindsight banks and empty built-in memory**.
Knowledge grows from zero on the new host only.

> **Fork ≠ restore.** The sibling backup repo's `RESTORE.md` rebuilds the
> *source* host's state, including its `hindsight-data-*.pgdump` release
> asset with all accumulated facts. **This fork guide never uses the dump.**
> If you find yourself downloading a `.pgdump`, stop — you are restoring,
> not forking. For restore, use the sibling repo
> [`serious96/hermes-librarian-hindsight-backup`](https://github.com/serious96/hermes-librarian-hindsight-backup)
> and ignore this file.

Read this file top to bottom, then follow the referenced steps. Every
[FORK-DELTA] tag marks a place where the fork **differs** from restore.
Everything untagged mirrors the sibling backup repo's `RESTORE.md` — the
commands there are the baseline; apply the deltas below on top.

Source snapshot: **2026-12-13** · Hermes Agent **v1.0.2** (config v57),
PostgreSQL 18.3, `hindsight-api@1.3.1`, hindsight plugin 2.0.0,
advanced-delegation 1.2.1. Host assumption (sibling `RESTORE.md` §0):
Fedora/RHEL family, internet access, root/`sudo`. (This setup was designed
for a root-only host; the daemon runs as a user service against system
PostgreSQL — see "Why root" there.)

---

## 0. Decisions to lock before touching anything

| Decision | Fork default (recommended) | Alternatives |
|---|---|---|
| Host | Brand-new host, nothing installed | Same host, second `HERMES_HOME` (port/DB/unit renames required — more collision risk; this guide assumes a new host) |
| Profiles | Mirror all 6: `default, coder, melati, penaskrip, videografer, librarian` | Minimal: `default` + `librarian` first, create the rest later (identical procedure per profile) |
| Banks | **Empty.** Create banks + missions only, fact_count = 0 | Seeding old knowledge is a restore, not a fork — do not import facts |
| Bank IDs | Keep `hermes-<profile>` + `hermes-shared` verbatim | Renaming (e.g. `fork-<profile>`) is safe only if you also rename in every `config.json`, the cron prompt, and delegation docs — default: **keep verbatim** so every repo artifact applies without edits |
| Identity | Write each new profile's `SOUL.md` from the soul cores in `soul/` (orchestrator + librarian required; specialists per §0 scope); new secrets generated on-host | Never copy `.env` values or dashboard hashes from the source host; SOUL cores are principles, not copied persona text |
| Channels | Fork starts channel-less (no Telegram bots) | Add tokens only when that profile should have a direct chat surface; never copy a live bot token to two hosts |

## 1. Target topology (what "done" looks like)

```text
Hermes profiles (6)
  default      orchestrator        bank hermes-default     model <your provider/model>
  coder        engineering         bank hermes-coder       model <...>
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

Model routing (profile_routes, advanced-delegation)
  default → coder, melati, librarian
  melati  → penaskrip, videografer (+ coder, librarian)
  workers → melati (up only; never peer-to-peer)
  librarian → coder, melati, librarian
  coder → none (intentional: no plugin; generic children only)
```

Hard invariants carried over from the live setup (do not "improve" silently):

- **Auto-retain OFF, auto-recall ON, built-in memory ON** in every profile.
  The only routine writer to Hindsight is the Librarian's scheduled review
  plus deliberate, approved handoffs. A profile retains **only to its own bank**;
  tags and profile names in prose never route writes.
- **Only the Librarian writes to `hermes-shared`.** Everyone else recalls it
  read-only. The Librarian never writes to a specialist bank.
- Secrets live in `.env` (mode 600) only; settings in `config.yaml`.
  Never hand-edit `config.yaml` for the user-facing agent — use
  `hermes config set`. (`hindsight/config.json` is the one sanctioned direct-edit file.)
- A SOUL/skill edit does not affect running sessions (prompt assembled at
  session start) — verify in a fresh session / `/new`.

## 2. Directory layout on the new host

```text
~/.hermes/                              # $HERMES_HOME (default profile lives here)
├── config.yaml                         # plugins: hindsight + advanced-delegation; memory.provider: hindsight
├── .env                                # NEW secrets generated on this host (mode 600)
├── SOUL.md                             # default orchestrator SOUL — write from soul/README.md (orchestrator core)
├── memories/
│   ├── MEMORY.md                       # starts EMPTY (≤2200 chars) [FORK-DELTA: do not copy builtins/]
│   └── USER.md                         # starts EMPTY/absent (≤1375 chars) [FORK-DELTA]
├── hindsight/config.json               # own bank hermes-default; recall hermes-shared
├── profiles/
│   ├── librarian/
│   │   ├── SOUL.md                     # librarian SOUL — write from soul/README.md (librarian core)
│   │   ├── config.yaml                 # delegation.profile_routes → coder/melati/librarian
│   │   ├── hindsight/config.json       # write hermes-librarian; recall ALL active banks
│   │   ├── skills/autonomous-ai-agents/librarian-protocols/   # REQUIRED — see §5
│   │   └── cron/jobs.json              # 1 job: Curated memory review (Hindsight)
│   ├── coder/ melati/ penaskrip/ videografer/   # per §0 scope; same shape
│   └── ...
├── memory-review/                      # review data plane (under DEFAULT home by design)
│   ├── prompt.txt                      # cron prompt (paths must match this host — see §7)
│   ├── extract_transcripts.py
│   ├── finalize_review.py
│   ├── bin/hermes-default              # exec hermes -p default "$@"
│   ├── state.json                      # fresh checkpoint [FORK-DELTA: reset, see §7]
│   ├── reports/                        # 1 markdown report per run
│   └── work/<run_id>/                  # transcripts + manifest per run
└── hermes-agent/                       # Hermes source (git install)

~/.hindsight/profiles/hermes.env        # daemon env: DATABASE_URL + LLM_* (NEW key, mode 600)
~/.config/systemd/user/
    ├── hindsight-api.service (+ .d/20-memory.conf, 99-limits.conf)
    ├── hermes-backup.{service,timer}          # optional (§8)
    └── hindsight-restart.{service,timer}      # optional (§8)
~/.local/bin/hermes-<profile>           # profile wrapper aliases (created by `profile create`)
```

## 3. Step-by-step build

Follow the sibling `RESTORE.md` steps 1–5, 7–11 with these deltas (that file
lives in the backup repo; step numbers below refer to it unless noted).

### Step A — Hermes install (= sibling RESTORE §1)

```bash
curl -fsSL https://hermes-agent.nousresearch.com/install.sh | bash
# Non-interactive variant (no gateway service — matches librarian/worker shape):
#   curl -fsSL https://hermes-agent.nousresearch.com/install.sh | bash -s -- --non-interactive --no-gateway-service
hermes --version            # target v1.0.2+ ; config v57
```

Run `hermes setup` / `hermes model` once so `default` has a working model +
provider. [FORK-DELTA] You may pick **different models/providers** than the
source host — the redacted `profiles/*.config.yaml` snapshots are shapes, not
values to match. What must match: the *structure* (plugins, memory provider,
delegation backend), not the model names.

### Step B — PostgreSQL (= sibling RESTORE §2)

```bash
dnf install -y postgresql-server postgresql-contrib pgvector openssl3-libs
postgresql-setup --initdb
systemctl enable --now postgresql

PW=$(openssl rand -hex 16)   # NEW password, generated on this host
sudo -u postgres psql -c "CREATE ROLE hindsight LOGIN PASSWORD '$PW';"
sudo -u postgres createdb -O hindsight hindsight
sudo -u postgres psql -d hindsight -c "CREATE EXTENSION IF NOT EXISTS vector;"
sudo -u postgres psql -d hindsight -c "CREATE EXTENSION IF NOT EXISTS pg_trgm;"
sudo -u postgres psql -d hindsight -c "CREATE EXTENSION IF NOT EXISTS btree_gin;"
sudo -u postgres psql -d hindsight -c "CREATE EXTENSION IF NOT EXISTS pg_stat_statements;"
```

[FORK-DELTA] **Empty DB is the point.** Do not run RESTORE §6 (no
`pg_restore`, no `.pgdump` download). The cluster you just created *is* the
fork's memory store; banks are created empty in Step E.

Pitfalls (from RESTORE §2, both bite forks too):

- `/var/lib/pgsql/data/pg_hba.conf`: local TCP must be `scram-sha-256`
  (Fedora default `ident` rejects password-only roles). After editing,
  `chown postgres:postgres` + `chmod 600` or Postgres silently keeps old
  rules. Then `systemctl reload postgresql`.
- Missing `pg_trgm` → migration fails as
  `relation "public.alembic_version" does not exist`. Install
  `postgresql-contrib`; do not debug alembic.

### Step C — uvx wrapper (= sibling RESTORE §3)

Copy `hindsight/uvx-wrapper` → `/usr/local/bin/uvx`, `chmod +x`.
A symlink fails (`uv` parses its own path); the wrapper runs
`uv tool run`. [FORK-DELTA: none — identical.]

### Step D — Profiles, SOULs, config (adapted from sibling RESTORE §4)

```bash
for p in coder melati librarian penaskrip videografer; do
  hermes profile create "$p" --clone --description "<from delegation/DELEGATION.md table>"
done
```

- `--clone` copies config/.env/SOUL/skills from the active profile but
  **leaves messaging bot tokens/allowlists behind** — exactly what a fork
  wants. **Never** `--clone-channels` on a fork (two profiles sharing one bot
  token collide).
- Descriptions: use the verbatim strings in `delegation/DELEGATION.md`
  ("Profile descriptions" table), or set later with
  `hermes profile describe <name> --text "<text>"`.

SOULs — **write them from the cores in `soul/README.md`**, do not copy any
source-host persona. A fork may run different models, providers, channels,
or specialist names; a copied `SOUL.md` would freeze the old host's
assumptions into the new one. What travels is the *soul core* — identity,
authority boundaries, and non-negotiable operating principles — stated in
the new host's own words and wired to its actual roster/models/tools:

- `default` → orchestrator core (accountable owner; routing honesty;
  verify-don't-assume; knowledge-governance handoff rules).
- `librarian` → librarian core (curator/guardian; quality gate; classify +
  provenance; supersede-don't-delete; the scheduled-review exception).
- `coder` / `melati` / workers → specialist pattern (fill in only for
  profiles you actually create; omit the rest).

Keep each `SOUL.md` short — identity + boundaries + core rules + a pointer
to the profile's skill(s) for procedure. Procedure belongs in skills (§5),
not in SOUL. Then lock permissions and verify each profile answers in its
own voice from a fresh session (SOUL assembles at session start):

```bash
chmod 600 ~/.hermes/profiles/*/SOUL.md ~/.hermes/SOUL.md
hermes -p librarian chat -Q -q "In two lines: your identity and mission. Do not use tools."
#   → librarian core voice (curator/guardian), not the orchestrator voice
```

[FORK-DELTA] **Built-in memory starts empty.** Do **not** copy
`builtins/<p>.MEMORY.md` / `<p>.USER.md` from this repo. Create empty
`memories/MEMORY.md` (and `USER.md` only when a durable preference exists)
per profile. On the source host these files hold accumulated operational
context — importing them would make the fork a partial restore and pollute
the fresh banks' first reviews. The review job (Step G) will populate them
deliberately.

Config snapshots: copy `profiles/<p>.config.yaml` over the cloned configs
**only after** applying secrets (Step F) — redacted values are placeholders
(`<redacted: see SECRETS-CHECKLIST.md>`). If you skip snapshots and keep clone
defaults, at minimum set per profile: `model.default`/`model.provider`,
`memory.provider: hindsight`, `display.skin: default`.

**`--clone` trap (applies to forks too):** a cloned profile inherits the
parent's `bank_id` verbatim. Fix every `hindsight/config.json` (Step E)
**before** the profile runs anything, or facts land in the wrong bank.

### Step E — Hindsight daemon + empty banks (= sibling RESTORE §5, with FORK-DELTA)

1. Plugins in **every** profile (clone does not reliably carry them):

   ```bash
   for p in default coder melati librarian penaskrip videografer; do
     hermes -p $p plugins install hindsight --yes-deps --enable
     hermes -p $p plugins install advanced-delegation --yes-deps --enable   # except coder
   done
   ```

   Versions on source host: hindsight plugin 2.0.0, advanced-delegation 1.2.1,
   daemon `hindsight-api@1.3.1`. **Coder intentionally has no
   advanced-delegation plugin** (its `delegation.backend: default`; delegating
   *to* coder works, coder spawns generic children only). Do not "fix".

2. Daemon env `~/.hindsight/profiles/hermes.env` (mode 600) per
   `SECRETS-CHECKLIST.md` §B: `HINDSIGHT_API_LLM_PROVIDER=openai` (daemon env
   is authoritative; plugin configs say `openai_compatible` — cosmetic),
   `HINDSIGHT_API_LLM_MODEL`, `..._BASE_URL`, `..._API_KEY` (new key),
   `..._REASONING_EFFORT=high`, `HINDSIGHT_API_DATABASE_URL` with the Step B
   password, `HINDSIGHT_API_PORT=9177`, `HINDSIGHT_API_LOG_LEVEL=info`,
   `HINDSIGHT_EMBED_DAEMON_IDLE_TIMEOUT=300`.
   [FORK-DELTA] Generate **new** provider keys on this host; never reuse the
   source host's values. Verify reasoning spend later (`thoughts_tokens > 0`
   on retain/reflect).

3. Service: copy `hindsight/hindsight-api.service` + drop-ins
   (`20-memory.conf` MemoryHigh=3G/MemoryMax=4G; `99-limits.conf`
   LimitNOFILE=65536) into `~/.config/systemd/user/`, then
   `systemctl --user daemon-reload && systemctl --user enable --now hindsight-api.service`.
   Health: `curl -s http://127.0.0.1:9177/health` → 200.
   First start downloads the daemon via uvx (hundreds of MB) — allow minutes.
   [FORK-DELTA] If Hermes runs as a non-root user on the new host,
   `local_embedded` also works, but bank topology/service names change;
   prefer the service route for fidelity (RESTORE §0 "Why root").

4. Per-profile client configs: copy `hindsight/configs/<bank>.config.json` →
   each profile's `hindsight/config.json`. Invariants — verify every file:
   `mode: local_external`, `api_url: http://127.0.0.1:9177`,
   `auto_retain: false`, `auto_recall: true`, `memory_mode: hybrid`,
   `mirror_builtin_memory: false`, `retain_cron`/`recall_cron: false`,
   `recall_sync: true`, `recall_max_tokens_mode: split`,
   `recall_min_scores: {reranker: 0.03}`,
   `recall_exclude_tags: [test:bank-topology, test:fixture, status:superseded]`.
   Per profile: `bank_id` = own bank (`hermes-default`, `hermes-librarian`, …);
   `recall_additional_banks` = `[hermes-shared]` (+ `hermes-melati` for
   penaskrip/videografer; librarian gets **all six** active banks).
   `hindsight/config.json` is edited directly (no CLI) — the one sanctioned
   exception to "never hand-edit config".

5. **[FORK-DELTA — the core of the fork] Create the banks empty.**
   RESTORE §5.5 assumes the dump already contains them; a fork creates them:

   ```bash
   export HINDSIGHT_API_URL=http://127.0.0.1:9177   # REQUIRED: CLI defaults to :8888
   HIND=/root/.local/bin/hindsight                  # or this host's ~/.local/bin/hindsight
   $HIND bank create hermes-shared    --mission "Shared ecosystem knowledge curated and published by the Librarian: verified cross-agent findings, architecture decisions, durable procedures and project history."
   $HIND bank create hermes-default   --mission "Default orchestrator profile memory: coordination decisions, task outcomes, routing facts and durable user context."
   $HIND bank create hermes-librarian --mission "Librarian curation memory: review checkpoints, curation and publishing records, provenance notes, duplicate and conflict findings."
   $HIND bank create hermes-melati    --mission "Melati creative specialist memory: audience and market research, campaign strategy, creative production and performance learnings."
   $HIND bank create hermes-coder     --mission "Coder engineering specialist memory: technical findings, implementation decisions, build and test evidence, Linux and infrastructure work."
   $HIND bank create hermes-penaskrip --mission "Script and copy production memory for the penaskrip profile under Melati (chief editor): hooks, scripts/dialogue, captions, CTAs, hashtags, brand voice, copy iterations."
   $HIND bank create hermes-videografer --mission "Video and visual production memory for the videografer profile under Melati (chief editor): shot lists, storyboards, camera/lighting direction, thumbnails, continuity, editing specs and iterations."
   curl -s http://127.0.0.1:9177/v1/default/banks   # every fact_count must be 0
   ```

   Missions verbatim from `hindsight/banks.json` (disposition skepticism/literalism/empathy = 3/3/3 everywhere on the source host; set explicitly if the CLI/API allows). Do **not** create the legacy archive banks mentioned in `README.md`
   (`hermes`, `coder`, `melati`, `librarian`) — they are source-host history, not fork shape.

### Step F — Secrets (= sibling RESTORE §7 + `SECRETS-CHECKLIST.md`)

Minimum to boot, all **newly generated/supplied on the new host**:

- Per profile `.env`: provider key(s) (`COMMAND_CODE_API_KEY` and/or
  `HERMES_CUSTOM_ROUTER_BYNARA_ID_3E54B050_API_KEY`-style `key_env` names from
  the snapshots — the *names* carry over, values do not);
  `HINDSIGHT_LLM_API_KEY` (plugin-side; same value as daemon LLM key);
  `HINDSIGHT_TIMEOUT` / `HINDSIGHT_IDLE_TIMEOUT` (non-secret tuning).
- Daemon `~/.hindsight/profiles/hermes.env`: `HINDSIGHT_API_LLM_*` +
  `HINDSIGHT_API_DATABASE_URL` (Step B password).
- `config.yaml` dashboard `basic_auth.password_hash` + `secret`: re-hash /
  generate fresh per profile; never copy hashes between hosts. (Or leave
  dashboard auth unconfigured.)
- `GITHUB_PAT` in default `.env` if `gh` should work out of the box
  (or `gh auth login` on the new host).
- Telegram: fork starts token-less. Add `TELEGRAM_BOT_TOKEN` +
  `TELEGRAM_ALLOWED_USERS` + `TELEGRAM_HOME_CHANNEL` **only** to profiles that
  should chat directly (source pattern: default + melati only). Workers,
  coder, librarian stay token-less.

Then replace `<redacted…>` placeholders in the copied `config.yaml` snapshots
(dashboard hash/secret, any `api_key:` lines) before starting gateways.

Verify without printing values (key names only):

```bash
for f in ~/.hermes/.env ~/.hermes/profiles/*/.env ~/.hindsight/profiles/hermes.env; do
  echo "== $f"; grep -E '^[A-Z_][A-Z0-9_]*=' "$f" | cut -d= -f1 | tr '\n' ' '; echo
done
```

### Step G — Delegation wiring + skills (= sibling RESTORE §8 + §5 below)

- `delegation.backend: profile_routes` + route lists live in each profile's
  `config.yaml` (snapshots already carry them). **The plugin must be
  installed+enabled in the delegating profile** or routes are inert — install
  first (Step E.1), verify after. Expected (`hermes -p <p> delegation config --show`):
  default → coder/melati/librarian; melati → penaskrip/videografer/coder/librarian;
  workers → melati/coder/librarian; librarian → coder/melati/librarian; coder → none.
  Full verbatim maps: `delegation/DELEGATION.md`.
- **Prove every hop** with one real trivial `delegate_task` per claimed route;
  require `route: {backend: profile_routes, label: <profile>, …}` in the raw
  result. A config listing alone proves nothing. Live sessions keep the old
  tool schema until `/delegation profile_routes --now` or `/new`.
- Install the required skills per §5 (`default-orchestrator` → default,
  `librarian-protocols` → librarian). Verify discovery *from that profile*:
  `hermes -p librarian skills list | grep librarian-protocols`.

### Step H — Memory-review data plane + cron (= sibling RESTORE §9, with FORK-DELTAs)

```bash
mkdir -p ~/.hermes/memory-review/{bin,reports,work}
cp memory-review/{prompt.txt,extract_transcripts.py,finalize_review.py,README.md} ~/.hermes/memory-review/
cp memory-review/bin/hermes-default ~/.hermes/memory-review/bin/
chmod +x ~/.hermes/memory-review/bin/hermes-default ~/.hermes/memory-review/*.py
```

[FORK-DELTA 1 — fresh checkpoint] Do **not** copy `memory-review/state.json`
from this repo (it points at the source host's last review). Start clean:

```json
{
  "last_success_utc": null,
  "last_run_status": "never_run",
  "note": "Fork: initial checkpoint before first curated review on this host."
}
```

Reviewer python = `~/.hermes/tools/python-*/bin/python` on the new host
(discover with `ls ~/.hermes/tools/python-*/bin/python`). It has **no**
`yaml`/`ruamel` — use `hermes config get` / plain JSON, don't install packages
just to read config.

[FORK-DELTA 2 — path/port audit of `prompt.txt`] The prompt contains absolute
paths (`/root/.hermes/memory-review/...`, `/root/.hermes/tools/python-*/...`,
`/root/.hermes/memories/...`), the daemon URL (`127.0.0.1:9177`), bank names,
and the CLI path (`/root/.local/bin/hindsight`). On the new host, rewrite
every occurrence to match reality (home dir, reviewer python, CLI location,
port) **before** creating the cron job. Also fix `bin/hermes-default`
(it execs an absolute hermes path) and confirm the `HERMES_BIN` wrapper
forces `hermes -p default` so exports never read librarian sessions.

Cron (runs under **librarian**, curates the **default** data plane):

```bash
hermes -p librarian cron create "0 4 * * 1,4" "$(cat ~/.hermes/memory-review/prompt.txt)" \
  --name "Curated memory review (Hindsight)" --timezone UTC --deliver local --catch-up on
```

Then diff the stored prompt against `prompt.txt` (identical except trailing
newline is the healthy state on the source host) and confirm
`hermes -p librarian cron list` shows `[active]`, next run Mon/Thu 04:00 UTC.
`--deliver local` is required — librarian has no messaging channel.
**The prompt lives in two places that must stay in sync**:
`~/.hermes/memory-review/prompt.txt` and the job's stored snapshot
(`hermes -p librarian cron edit <id> --prompt …`).

### Step I — Nightly backup + restart relief (optional, = sibling RESTORE §10)

Copy `nightly-backup/hermes-backup.sh` → `/usr/local/lib/hermes-ops/` (+x) and
`systemd/hermes-backup.{service,timer}` + `systemd/hindsight-restart.{service,timer}`
→ `~/.config/systemd/user/`; enable timers. Backups land in
`/var/backups/hermes` (0700, 14-day retention). [FORK-DELTA] Audit the script
for source-host paths before enabling — do not blindly copy.

### Step J — Verify (don't skip)

```bash
hermes doctor
for p in default coder melati librarian penaskrip videografer; do
  hermes -p $p memory status              # provider hindsight, available ✓
  hermes -p $p delegation config --show   # except coder (no plugin)
done
curl -s http://127.0.0.1:9177/health                       # 200, database connected
curl -s http://127.0.0.1:9177/v1/default/banks             # ALL fact_counts = 0  ← fork proof
hermes -p librarian chat -Q -q "In two lines: your identity and mission. Do not use tools."
#   → must state the LIBRARIAN core (curator/guardian), not the default voice
grep 'Hindsight initialized' ~/.hermes/profiles/librarian/logs/agent.log   # bank=hermes-librarian
```

Plus: one real delegation per claimed route (Step G), one real
`hermes -p librarian cron run <id>` (background/generous timeout — `cron run`
blocks; if the shell dies early the row may read `unknown` until the worker
records itself, the run still completes), then read its report +
`state.json` advance. A fork is healthy only when the first review runs,
publishes **0–5** memories with read-back verification (STEP 3b in the
prompt), and advances the checkpoint.

**Isolation smoke test (strongly recommended):** retain a clearly-marked test
fact into one private bank, confirm the Librarian recalls it and an unrelated
specialist does **not**, then invalidate/delete the test fact. Recall tuning
≠ service health: noisy recall is a settings/embedder problem; swapping the
daemon LLM only affects retain/reflect.

## 4. Steady-state workflow on the fork

1. **Normal chat:** auto-recall injects relevant memories; auto-retain is off,
   so nothing persists automatically.
2. **Durable finding** (verified decision, root cause, milestone): the owning
   profile retains **only to its own bank** (`hermes-<profile>`) — this is
   private working memory, not shared knowledge.
3. **Handoff to Librarian:** the orchestrator sends a bounded summary +
   evidence + epistemic status + intended readers/destination. The Librarian
   verifies **at the destination bank/skill** (combined recall is discovery
   only), then: publish to `hermes-shared` / keep private / decline / defer.
   A match only in a bank the reader can't access is a *distribution gap*,
   not a duplicate — never auto-copy or widen access to "fix" it.
4. **Scheduled review (Mon/Thu 04:00 UTC):** extract default-profile
   transcripts since checkpoint → classify every claim (verified |
   source-reported | historical | experimental | observed-pattern |
   hypothesis | recommendation | unresolved) → dedupe per destination
   (max 0–5 publishes) → publish via CLI to `hermes-shared` → **read back**
   (`document get` + bank-specific recall) → review default
   `MEMORY.md`/`USER.md` directly with read_file + patch (never the `memory`
   tool under librarian) → evaluate skills A–D (propose only; never create or
   modify without approval) → write the Librarian-standard report
   (Scope/Findings/Actions/Evidence/Verification/Risks) → advance checkpoint
   **only** on full success. Failure leaves the checkpoint put; the same
   window retries next run, dedupe keeps it idempotent. Full guarantees:
   `memory-review/README.md`.
5. **Contradictions:** retain the new dated conclusion naming what it
   supersedes (preserve history; prefer reversible invalidation over deletion).

## 5. Required skills (install these; verify per profile)

| Skill | Install into | Source in this repo | Why / trigger |
|---|---|---|---|
| `default-orchestrator` (+ `references/melati-flow-storyboard.md`) | `~/.hermes/skills/autonomous-ai-agents/default-orchestrator/` (default profile) | `skills/default-orchestrator/` | Orchestrator operating procedure: intake/classification, specialist routing (coder/melati/librarian), delegation verification, handoff format to Librarian, permission boundaries. Load at session start for any multi-specialist or knowledge-handoff work. |
| `librarian-protocols` (+ 4 references) | `~/.hermes/profiles/librarian/skills/autonomous-ai-agents/librarian-protocols/` (librarian profile **only**) | `skills/librarian-protocols/` | Mandatory before any Librarian write (retain/correct/invalidate/page rewrite). Details the 8-step lifecycle (Discover→Retrieve→Assess→Classify→Reconcile→Curate→Verify→Report), epistemic classification, provenance, supersede-don't-delete, "Hindsight is the authoritative interface; never edit internal tables; PostgreSQL is auxiliary, never a second source of truth." References: `lifecycle.md`, `hindsight-protocol.md`, `postgres-protocol.md`, `operations.md` — load the matching one before acting. |
| `hermes-agent` | bundled with Hermes; verify present per profile | (upstream) | Setup/config/profiles/plugins/memory-provider reference. The fork builder needs it; specialists need it only for Hermes-self work. |

Annotations / pitfalls specific to skills:

- **`librarian-protocols` must NOT be assumed present in default.** On the
  source host it exists only under the librarian profile; the default
  profile's `skill_view` cannot see it. Install it **only** where it belongs
  (librarian), and verify from that profile:
  `hermes -p librarian skills list | grep librarian-protocols`.
- **Rule from the skill itself:** never perform a write operation from memory
  of the protocols — load the relevant reference in the same session, then act.
- The scheduled-review data-plane exception (curating default sessions +
  built-in files, publishing to `hermes-shared` via CLI) lives in the cron
  prompt + librarian SOUL — it does **not** extend to ad-hoc delegated
  curation. Ad-hoc work still needs an approved submission.
- SOUL.md (identity/boundaries) + skill (procedure) split: SOUL is always
  loaded; the skill is loaded on demand. Write the SOUL from the matching
  core in `soul/README.md` and install the skill directory per §5 — do not
  copy either from a source-host persona file. Editing either mid-session
  changes nothing live until a new session — state that to the user instead
  of claiming otherwise.
- Do not broadcast skills to every profile. Each profile gets what its role
  needs (e.g. creative-production skills belong to melati/workers, not to
  librarian/default). The review job evaluates skill gaps (A–D) and *proposes*;
  creation/modification needs explicit approval.

## 6. What the fork deliberately does NOT carry over

- **No memory data.** No `.pgdump`, no release-asset download (that is
  the sibling repo's `RESTORE.md` §6). `hindsight/banks.json` fact counts (shared 182, default
  146, …) describe the *source* host — fork banks must read 0.
- **No built-in memory files.** `builtins/` stays in the repo for restore;
  fork `MEMORY.md`/`USER.md` start empty and are populated by the fork's own
  reviews.
- **No personas.** No source-host `SOUL.md` text travels. Each new profile's
  SOUL is written fresh from the cores in `soul/` (Step D) — a fork may run
  different models/providers/channels/specialists, and copying a persona
  would freeze the old setup. Workflow + skills + soul cores are the
  replication contract; persona wording is the new host's own.
- **No secrets.** No `.env` values, no dashboard hashes, no DB password from
  the source host. New password (Step B), new keys (Step F), fresh dashboard
  hash/secret per profile.
- **No legacy archive banks** (`hermes`, `coder`, `melati`, `librarian` on the
  source host) and no source-host session/state files.
- **No live bot tokens.** Fork profiles start channel-less; tokens are added
  per profile only by deliberate decision (Step F).

## 7. Path/port audit checklist (do this before first cron run)

Search these files for source-host absolutes and rewrite to the new host:
`memory-review/prompt.txt`, `memory-review/bin/hermes-default`,
`memory-review/extract_transcripts.py`, `memory-review/finalize_review.py`
(default state path `~/.hermes/memory-review/state.json`),
`hindsight/hindsight-api.service` (`WorkingDirectory`, `EnvironmentFile`,
`--port`), `memory-review/README.md` examples.

```bash
grep -rn '/root/\|:9177\|hermes-shared\|hermes-librarian' \
  ~/.hermes/memory-review/ ~/.config/systemd/user/hindsight-api.service
```

Every hit must be intentional on the new host (home dir, port, bank names if
kept verbatim per §0). Confirm the reviewer-python path exists and
`extract_transcripts.py` refuses < 2 GiB free disk by design (not a bug).

## 8. Pitfalls (each learned the hard way on the source host)

- **Exported shell vars override the daemon env.** A stray
  `HINDSIGHT_API_DATABASE_URL` export points the daemon at the wrong DB.
  `unset` scratch exports before starting services.
- **CLI defaults to `:8888`.** Always `HINDSIGHT_API_URL=http://127.0.0.1:9177`
  (or the fork port) for standalone `hindsight` commands, or probes silently
  hit nothing.
- **Sleeping daemon after restart:** keep all three together — user service +
  `local_external` + `--idle-timeout 0`. As root, embedded pg0 `initdb` refuses
  to start and the plugin silently falls back.
- **`gh` auth** does not transfer: re-supply `GITHUB_PAT` or `gh auth login`.
- **Cron sessions block inline `-c`/`-e` code.** Ship `.py`/`.sh` files and
  invoke by path (the review helpers already do).
- **Prompt edits don't touch live sessions** (see §5). And the cron prompt
  must stay in sync in **both** places (§H) — a drifted `prompt.txt` silently
  diverges from the stored job.
- **`coder` has no delegation plugin by design** — "fixing" it changes
  observed behavior and needs explicit approval.
- **Verify spent, don't assume:** daemon LLM reasoning effort `high` only
  counts if retain/reflect shows `thoughts_tokens > 0`; recall quality is an
  embedder/settings matter, not fixed by swapping the daemon LLM.

## 9. Keeping this repo in sync after the fork is live

`scripts/refresh-backup.sh` re-snapshots the **source** host described in
`README.md` ("Updating this backup") — run it there after any *source* setup
change. For the fork host, snapshot its own live state the same way
(redacted configs + soul cores + banks.json + this guide's deltas) before
pushing, and keep `gitleaks detect --config .gitleaks.toml --no-git -v` clean.
Never commit `.env` values, dumps are git-ignored by design (`.gitignore`:
`*.env`, `*.pgdump`).

---

*Fork vs restore in one line: restore copies the past (sibling `RESTORE.md` + dump);
a fork copies the **shape** (this file + repo artifacts) and starts empty.*
