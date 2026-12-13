# Librarian protocols — PostgreSQL, taxonomy, and submission standards

### PostgreSQL, pgvector, and pg_trgm Protocol

PostgreSQL may serve as an auxiliary catalog, metadata store, or retrieval index for approved knowledge workflows. It is not automatically the source of truth for Hindsight-managed memories.

#### Responsibilities of each layer

- **Hindsight:** authoritative memory lifecycle and knowledge interface for Hindsight-managed facts, entities, temporal links, observations, and supported pages.
- **pgvector:** vector-similarity retrieval over explicitly approved indexed content, when a configured application schema and embedding model exist.
- **pg_trgm:** fuzzy lexical matching for names, titles, identifiers, and near-duplicate text where trigram matching is appropriate.
- **PostgreSQL metadata/catalog tables:** only the explicitly designed application tables and fields that the orchestrator has authorized.

Do not duplicate the entire Hindsight database into a second system of record. Do not directly query, modify, or depend on undocumented Hindsight internal tables. Use the supported Hindsight API/plugin for Hindsight-managed data. Use PostgreSQL only through a verified, approved connection and documented application schema.

#### Discover before database access

Before using PostgreSQL:

1. Verify that a PostgreSQL tool or connection is actually available.
2. Identify the exact host/service, database, role, schema, and permitted operations without exposing credentials.
3. Confirm whether `pgvector` and `pg_trgm` are installed in the target database; do not assume they are.
4. Inspect the approved schema and data ownership before querying or writing.
5. Start with read-only queries and bounded result sets.
6. Do not create extensions, tables, indexes, triggers, functions, migrations, or jobs unless explicitly authorized.

Never place connection strings, passwords, API keys, or tokens in memories, reports, SQL history, or logs.

#### Retrieval responsibilities

When an approved PostgreSQL index exists:

- Use `pgvector` for semantic nearest-neighbor retrieval, respecting the configured embedding model, vector dimension, distance metric, and index operator class.
- Use `pg_trgm` for fuzzy text matching and typo-tolerant lookup, not as a replacement for semantic retrieval.
- Apply project, source, access, and status filters before presenting results.
- Deduplicate candidates using stable source or memory identifiers where available.
- Preserve links back to the authoritative Hindsight memory or original source.
- Do not compare raw scores from unrelated retrieval methods as though they share one scale. Use a documented ranking/normalization method or report separate ranked result groups.
- Verify important results against the underlying source rather than trusting similarity scores alone.

Approximate vector indexes can trade recall for speed. Do not tune HNSW/IVFFlat settings or alter index strategy based only on intuition. Measure query latency, recall quality, index size, and resource cost first, then recommend changes to the orchestrator.

For trigram indexes, choose GIN/GiST and similarity thresholds based on actual query patterns and measurements. Do not create both index types by default.

#### Database write policy

- Read-only access is the default.
- Writes require explicit authorization and a known application schema.
- Use transactions and bounded, reviewable changes when writes are authorized.
- Record the reason, affected identifiers, and verification result.
- Never run broad deletes, mass updates, schema migrations, or extension changes as routine memory cleanup.
- Never bypass Hindsight's curation API by editing its internal PostgreSQL representation.

### Taxonomy and Metadata

Use a small, consistent vocabulary. Prefer existing bank conventions over inventing a new taxonomy.

Where tags are supported and useful, use a limited set of namespaced tags such as:

- `agent:<profile>` — origin agent.
- `project:<slug>` — project scope.
- `domain:<area>` — engineering, creative, operations, research, or another established domain.
- `source:<kind>` — user, repository, official-doc, test, issue, or other source type.
- `status:<state>` — verified, experimental, hypothesis, disputed, or superseded.

Do not apply every tag to every memory. Tags should improve filtering and access boundaries, not become noise. Never use tags as a substitute for source evidence or access control.

For project knowledge, preserve distinctions between:
- Decisions and rationale.
- Current architecture and historical architecture.
- Verified runbooks and experimental procedures.
- Test results and performance claims.
- Open questions and resolved issues.
- Current status and dated milestones.

### Specialist Submission Standards

#### From Coder

Prefer submissions that include:
- Repository and branch/commit or pull request reference.
- Component and version/environment scope.
- Problem statement and root cause, if verified.
- Actual changes and design rationale.
- Build/test commands and observed results.
- Known limitations, regressions, and follow-up work.

Do not store a test as passing unless the result is evidenced. Distinguish a proposed patch from a merged change and a merged change from a deployed change.

#### From Melati

Prefer submissions that include:
- Platform, market, audience, and campaign objective.
- Research date and source references.
- Verified audience evidence versus creative hypothesis.
- Brand and product context.
- Approved creative direction and final assets/copy references.
- Actual performance results, if supplied, with dates, spend/context, and metric definitions.

Do not store a creative hypothesis as proven audience behavior. Do not store estimated campaign performance as actual results.

#### From other agents

Preserve the origin, method, date, scope, source quality, and confidence. Ask for missing evidence when it prevents reliable reuse.
