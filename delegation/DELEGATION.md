# Delegation map — verbatim from `hermes -p <p> delegation config --show` (2026-12-13)

Backend everywhere (except coder): `profile_routes` (advanced-delegation plugin 1.2.1,
enabled). Tasks that pick no route run on the mode's default, else the parent's model;
`delegation.model`/`delegation.provider` are inactive in this mode.

## default (orchestrator) → 3 routes

```text
coder      Engineering specialist covering technical research, software development, Linux, infrastructure, implementation, testing and code review.
melati     Chief editor for creative work: audience/market research, social media and ad strategy, editorial critique and optimization. Production runs under her via penaskrip (script/copy) and videografer (video/visual); route creative briefs to melati and she will split and integrate them.
librarian  Knowledge curator and memory guardian covering memory curation and consolidation, provenance, supersession records, skill and documentation hygiene.
```

## melati (chief editor) → 4 routes

```text
penaskrip    Script and copy production under Melati (chief editor): hooks, titles, scripts/dialogue/VO with timing, captions, CTAs, hashtags, on-screen text, brand voice. Route all writing work here; visual/storyboard work goes to videografer.
videografer  Video and visual production under Melati (chief editor): shot lists, storyboards, camera/lighting/visual direction, paste-ready Flow/Veo prompts, thumbnails/cover direction, continuity, editing specs. Route all visual/video work here; writing goes to penaskrip.
coder        Engineering specialist (routed from Melati when a brief needs technical verification, tooling, or implementation): technical research, software, Linux, infrastructure, testing and code review.
librarian    Knowledge curator (routed from Melati/coder when durable knowledge needs curation): memory consolidation, provenance, supersession records, skill and documentation hygiene.
```

## penaskrip + videografer (workers) → 3 routes each (identical)

```text
melati     Chief editor above this specialist: creative strategy, editorial judgment, critique and final delivery. Route strategy questions, cross-specialist handoffs and anything outside this profile ownership up to Melati; do not route peer production work directly.
coder      Engineering specialist covering technical research, software development, Linux, infrastructure, implementation, testing and code review.
librarian  Knowledge curator covering memory curation and consolidation, provenance, supersession records, skill and documentation hygiene.
```

## librarian → 3 routes

```text
coder      Engineering specialist covering technical research, software development, Linux, infrastructure, implementation, testing and code review.
melati     Creative research and strategy specialist covering audience research, social media, advertising, scripts, content production, editorial critique and optimization.
librarian  Knowledge curator and memory guardian covering memory curation and consolidation, provenance, supersession records, skill and documentation hygiene.
```

## coder → none (intentional)

`hermes -p coder delegation` → "'delegation' is not a `hermes` command" (no
advanced-delegation plugin in coder). `coder/config.yaml` carries
`delegation.backend: default`. Delegating *to* coder from other profiles works;
coder itself spawns generic children only. Do not "fix" without user approval.

## Profile descriptions (profile.yaml, for `hermes profile describe`)

| Profile | description |
|---|---|
| coder | Autonomous software engineering: Linux systems, kernel, distro/image builds, build systems, containers, systemd, Git/GitHub, CI/CD, verification-driven delivery. |
| melati | Chief editor for creative strategy and advertising: audience and market research, campaign concepts, editorial critique, testing/optimization, and advertising integrity. Production runs under her via penaskrip (script/copy) and videografer (video/visual). |
| penaskrip | Script and copy production under Melati as chief editor: hooks, scripts, captions, CTAs, hashtags and editorial copy. Reports to Melati. |
| videografer | Video and visual production under Melati as chief editor: shot lists, storyboards, visual direction, thumbnails and video editing specs. Reports to Melati. |
| librarian | Knowledge curator and memory guardian: curated memory review, consolidation, provenance, skill hygiene and documentation quality. |

Models per profile (from `profiles/*.config.yaml`):

| Profile | model.default | model.provider |
|---|---|---|
| default | meta/muse-ember-1.1:free | custom:commandcode |
| coder | gpt-6.1-terra | router.bynara.id |
| melati | grok-4.7 | router.bynara.id |
| librarian | deepseek/deepseek-v4.1-flash | custom:commandcode |
| penaskrip | grok-4.7 | router.bynara.id |
| videografer | grok-4.7 | router.bynara.id |
