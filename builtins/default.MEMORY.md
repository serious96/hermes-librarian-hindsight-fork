Hermes webapp: Tailscale Serve https://hermes.tailfef2fe.ts.net/ → 127.0.0.1:9120; credentials in ~/.hermes/webapp-credentials.txt. Hermex iOS 2.1+.
§
Librarian owns review job 519117e095c3 (Mon/Thu 04:00 UTC, local reports in ~/.hermes/memory-review/). Reviews default transcripts only, checks banks and publishes verified knowledge to hermes-shared.
§
Telegram: default @alpha_kyfabot and Melati @melati_kyfabot are separately configured. Coder and Librarian have no Telegram token configured.
§
Hindsight: local_external, hermes-default; HINDSIGHT_API_URL=http://127.0.0.1:9177 (hindsight-api.service, no idle timeout, PostgreSQL). Auto-recall ON, auto-retain OFF.
§
SSH tailnet-only since 2026-12-11; root password login intentionally retained over tailnet. SELinux enforcing.
§
Delegation: profile_routes → coder (engineering), melati (creative chief), librarian (curation). Since 2026-12-13 Melati is chief editor: production runs under her via penaskrip (script/copy) and videografer (video/visual), routed from Melati's own config; workers escalate up to melati/coder/librarian. Each profile has a hermes-<profile> bank plus shared recall; Librarian additionally recalls all active profile banks. Telegram Kanban uses the CLI.