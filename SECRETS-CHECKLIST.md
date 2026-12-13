# SECRETS-CHECKLIST — supply these on the new host (NO values in this repo)

Every secret this setup needs, where it lives, and how to re-supply it.
**Never commit values.** `.env` files are git-ignored here by design.

Golden rules: secrets in `.env` files only, settings in `config.yaml`; files
mode 600; never print a value (verify by key name / length / hash only).

## A. Per-profile `.env` (`~/.hermes/.env`, `~/.hermes/profiles/<p>/.env`)

| Key | Profiles | Notes |
|---|---|---|
| `COMMAND_CODE_API_KEY` | all 6 | default + librarian run on `custom:commandcode` (93 chars) |
| `HERMES_CUSTOM_ROUTER_BYNARA_ID_3E54B050_API_KEY` | all 6 | coder/melati/workers run on `router.bynara.id` (50 chars); referenced by name in `config.yaml` (`key_env:`) |
| `HINDSIGHT_LLM_API_KEY` | all 6 | plugin-side key; same value as the daemon's LLM key (50 chars) |
| `HINDSIGHT_TIMEOUT`, `HINDSIGHT_IDLE_TIMEOUT` | all 6 | non-secret tuning values, present in every profile `.env` |
| `TELEGRAM_BOT_TOKEN`, `TELEGRAM_ALLOWED_USERS`, `TELEGRAM_HOME_CHANNEL` | **default + melati only** | `@alpha_kyfabot` / `@melati_kyfabot`; workers + librarian + coder must stay token-less |
| `GITHUB_PAT` | default only | fine-grained PAT (93 chars) for `gh` (account `serious96`) |
| `CLOAKBROWSER_LICENSE_KEY`, `HERMEX_PUSH_RELAY_URL` | as needed | browser/Hermex extras; not required for Librarian/Hindsight |
| `TERMINAL_MODAL_IMAGE`, `TERMINAL_TIMEOUT`, … debug flags | all 6 | non-secret; copy shapes from `profiles/*.config.yaml` if wanted |

Present-but-empty/commented in this repo's snapshots: dashboard
`basic_auth.password_hash` + `secret` (see C).

## B. Hindsight daemon env (`~/.hindsight/profiles/hermes.env`, mode 600)

| Key | Value shape |
|---|---|
| `HINDSIGHT_API_LLM_PROVIDER` | `openai` (daemon) — note the *plugin* configs say `openai_compatible`; the daemon env is authoritative |
| `HINDSIGHT_API_LLM_MODEL` | `deepseek/deepseek-v4.1-flash` |
| `HINDSIGHT_API_LLM_BASE_URL` | `https://api.commandcode.ai/provider/v1` |
| `HINDSIGHT_API_LLM_API_KEY` | same 93-char key as `COMMAND_CODE_API_KEY` |
| `HINDSIGHT_API_LLM_REASONING_EFFORT` | `high` (verify spent: retain/reflect `thoughts_tokens > 0`) |
| `HINDSIGHT_API_DATABASE_URL` | `postgresql://hindsight:<PW>@127.0.0.1:5432/hindsight` — generate PW in RESTORE step 2; **never reuse/commit** |
| `HINDSIGHT_API_PORT` / `HINDSIGHT_API_LOG_LEVEL` | `9177` / `info` |
| `HINDSIGHT_EMBED_DAEMON_IDLE_TIMEOUT` | `300` (plugin-side; the service itself runs `--idle-timeout 0`) |

Daemon LLM pinning is done here, **not** in per-profile `hindsight/config.json`
(its `llm_*` fields are cosmetic — keep them in sync for docs only). Use the
exact catalog ID from the provider's `GET /models` — prefixes differ per router.

## C. Dashboard / webapp auth (in each `config.yaml`, redacted in snapshots)

- `dashboard.basic_auth.username` — present (not secret-shaped; value is in the snapshot).
- `dashboard.basic_auth.password_hash` — **redacted** (`<redacted: …>`). Re-hash
  on the new host; do not copy hashes between hosts.
- `dashboard.basic_auth.secret` — **redacted**. Generate fresh per profile.
- Webapp credentials file on this host: `~/.hermes/webapp-credentials.txt`
  (not in this repo). Serve is Tailscale: `https://hermes.tailfef2fe.ts.net/`
  → `127.0.0.1:9120`. Rebuild per Hermes webapp docs on the new host.

## D. What is NOT needed / not stored

- No `HINDSIGHT_API_KEY` (cloud mode is not used — `local_external`).
- No Nous Portal / OpenAI Codex / xAI OAuth logins (all absent on this host;
  `hermes doctor` warns, harmlessly).
- Postgres password: generated fresh (RESTORE step 2), only in `hermes.env`.
- Telegram tokens for coder/librarian/penaskrip/videografer — deliberately absent.

## Verification (values stay hidden)

```bash
for f in ~/.hermes/.env ~/.hermes/profiles/*/.env ~/.hindsight/profiles/hermes.env; do
  echo "== $f"; grep -E '^[A-Z_][A-Z0-9_]*=' "$f" | cut -d= -f1 | tr '\n' ' '; echo
done
grep -E '^[A-Z_]+=' ~/.hindsight/profiles/hermes.env | cut -d= -f1
```

Then smoke-test: `hermes memory status` per profile (available ✓) + daemon
`/health` 200 + a recall round-trip. Never paste values into chat, issues, or commits.
