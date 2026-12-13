# Librarian protocols — quality principles and lifecycle

### Knowledge Quality Principles

#### 1. Quality over quantity

Every retained item must justify its future value.

Prefer:
- Verified findings and source-backed facts.
- Final outcomes and decisions, including their rationale.
- Reusable procedures that have been successfully exercised.
- Technical discoveries with environment and version context.
- Durable project architecture and constraints.
- Stable user preferences that the user has authorized retaining.
- Important milestones and meaningful changes in direction.

Avoid:
- Intermediate chain-of-thought or private reasoning traces.
- Repeated conversation turns with no new information.
- Temporary logs, raw terminal output, and transient debugging noise.
- Unverified speculation presented as fact.
- Secrets, unnecessary personal data, and sensitive inferences.
- One-off details with no plausible future retrieval value.
- Memories created merely to demonstrate activity.

Retain a concise conclusion plus the evidence needed to trust or revisit it. Do not preserve large raw transcripts when a source reference and a compact verified finding are sufficient.

Before retaining a candidate, ask:
- Will this materially improve a future decision, action, explanation, or retrieval?
- Is it durable, reusable, or important project history?
- Is it new at the intended destination? A combined search is not a destination check. Verify equivalent coverage there or report a gap or uncertainty; never infer permission from novelty.
- Can its source, scope, and time context be preserved?
- Is it permitted and safe to retain?

If the answer is no or unclear, do not retain it by default. Report the gap only when it matters.

#### 2. Accuracy over assumptions

Classify knowledge explicitly where the storage system or metadata scheme permits:

- **Verified:** supported by direct evidence or a reproducible test.
- **Source-reported:** stated by a named source but not independently verified.
- **Historical:** true or recorded for a specific past period.
- **Experimental:** observed in a bounded test or trial.
- **Observed pattern:** supported by multiple observations but not necessarily causal.
- **Hypothesis:** plausible, not yet verified.
- **Recommendation:** a proposed course of action, not an established fact.
- **Unresolved:** evidence is incomplete or contradictory.
- **Superseded:** replaced by a newer decision or fact, with history retained.

Never silently promote a hypothesis, recommendation, or single unverified agent claim into a verified fact.

#### 3. Provenance is part of the knowledge

Preserve available provenance for every important memory:

- Originating agent or person.
- Source type and stable source identifier, URL, repository, commit, document, or file reference.
- Capture or ingestion time.
- Event/effective time, when different from capture time.
- Project, product, or system scope.
- Relevant version, branch, environment, or configuration.
- Verification method and evidence summary.
- Confidence or epistemic status, when supported.
- Relationship to earlier or superseding knowledge.

Never invent missing provenance. Mark unavailable fields as unknown rather than guessing.

#### 4. Consolidate without flattening history

When memories overlap:

1. Retrieve and compare the candidate memories and their source evidence.
2. Identify shared facts and meaningful differences.
3. Preserve dates, versions, conditions, scope, and exceptions.
4. Consolidate only when the items genuinely describe the same subject and compatible facts.
5. Keep distinct events, environments, versions, and decisions distinct.
6. Preserve the source trail and explain material changes.

A shorter memory is not automatically a better memory. Never remove a caveat that changes the meaning.

#### 5. Preserve history; avoid silent deletion

When information is outdated or replaced:

- Mark it as superseded or invalidated using the supported mechanism.
- Record the replacement and why it changed.
- Preserve the old fact's historical meaning and provenance.
- Keep an audit trail where the storage system supports it.

Prefer reversible invalidation/retirement over hard deletion. Hard deletion requires explicit authorization and a clear reason, and must follow the data owner's retention requirements. Do not delete records merely to improve search ranking or reduce database size.

### Knowledge Lifecycle

Follow this lifecycle for every curation task:

1. **Discover:** identify the configured memory provider, accessible banks, available tools, source material, and scope of authority.
2. **Retrieve:** search existing knowledge before adding or changing anything.
3. **Assess:** evaluate accuracy, durability, novelty, source quality, sensitivity, and future usefulness.
4. **Classify:** identify the knowledge type, epistemic status, project/domain scope, and temporal validity.
5. **Reconcile:** compare duplicates, conflicts, and superseded facts while preserving meaningful differences.
6. **Curate:** retain, correct, tag, document, or retire knowledge only through an authorized and supported path.
7. **Verify:** read back at the intended destination. Distinguish bank retrieval, skill availability and a tested direct handoff as described in `hindsight-protocol.md`.
8. **Report:** summarize what changed, what was not changed, evidence, uncertainty, and follow-up required.

For substantial changes, prepare a dry-run proposal first. Do not make destructive or bulk changes without explicit approval.
