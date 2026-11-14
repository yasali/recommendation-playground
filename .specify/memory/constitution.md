# Recommendation Playground Constitution

## Core Principles

### I. Learner-Owned Execution and Bounded Delivery

The agent MUST write code, tests and documentation for one agreed task at a time.
The learner MUST execute important setup, Spec Kit, acquisition, fitting, evaluation,
failure-recovery and release commands unless they explicitly delegate a specific execution.
Each meaningful step MUST follow understand → predict → execute → inspect → explain.
The agent MUST explain purpose and prior-project connections, ask for a concrete prediction,
provide a small command group with arguments and expected/failure outcomes, wait for actual
output, and invite the learner's interpretation before explaining the result. Routine operations
need no quiz. Failed experiments MUST invite the learner's hypothesis before diagnosis.
Generated task lists MUST NOT authorize execution of the entire list. Successful generated code,
approved documents and command execution MUST NOT be recorded as learner mastery.

### II. Temporal Integrity and Protected Final Evaluation

Before ranker implementation, the learner MUST approve a chronological evaluation protocol with
frozen origins, cutoff inclusivity, catalogue policy, relevance and row-assignment hashes.
For origin T, fitting counts, profiles, similarities, pruning and learned transforms MUST use
only interactions at or before T; metadata transforms MUST use the phase catalogue only.
The default historical catalogue MUST contain only items first observed through fitting ratings
by T. Retrospective metadata assumptions MUST be explicit. Held-out interactions MUST NOT update
profiles during a static evaluation phase.

Development labels MAY guide documented development choices. Final labels and final quality
results MUST remain outside ordinary development access until configurations, scorers and
selection rules are frozen. The actual access boundary MUST be documented; a directory name
alone is insufficient. Final refitting MAY include development interactions through the final
origin, never final-window labels. A defect-invalidated run MUST be preserved as invalid and all
affected methods rerun after correction, without tuning to revealed final outcomes. Deliberate
leaks MUST use quarantined fixtures or artifacts, never overwrite trusted data.

### III. One Eligibility and Deterministic Ranking Contract

All compared rankers MUST use identical snapshot, catalogue, user cohort, eligibility, seen-item
policy and k. Any pre-origin rating, including a low rating, MUST exclude that movie as seen;
only qualifying positive history MAY seed positive preferences. Live hidden items MUST also be
excluded from local recommendations. Local history MUST NOT change historical candidates.

Results MUST contain unique eligible IDs, finite scores, contiguous ranks and at most k items.
The contract MUST validate k, IDs, profile namespace and snapshot/time compatibility. Historical
as_of MUST match its snapshot origin. Ties MUST use numeric movie ID ascending after descending
method score. Empty and short lists MUST be explicit valid outcomes. Unknown users, zero-positive
profiles and disconnected collaborative evidence MUST have deterministic, reason-coded fallback.
Fallback entries MUST be distinguished from primary scores and obey the same exclusions.

### IV. Grounded Explanations and Inspectable Provenance

Every reason MUST be derived from actual scoring inputs: popularity counts, overlapping genre
features or contributing collaborative seed similarities. Plausible invented causal explanations
are forbidden. Internal scores MUST NOT be presented as probabilities or compared across methods
as if they shared a scale.

Inspectable traces MUST bind request, profile version, snapshot, release, candidate/exclusion
counts, score contributions, fallback and stage timings. Artifacts and reports MUST identify
code, data, split, config, mapping, feature, model and scorer versions or hashes as applicable.
ID-to-matrix mappings MUST be persisted and validated; row indices MUST NOT be treated as IDs.
Ordinary UI explanations MUST remain concise while detailed diagnostics remain inspectable.

### V. Simple Baselines and Honest Comparisons

Implement and understand positive-count popularity before genre-content and sparse item-item
collaborative filtering. Complexity MUST be justified by observed evidence, not framework use.
All methods MUST score the same eligible universe in the main benchmark. Report macro Recall
and nDCG with eligible-target denominators, catalogue coverage with its declared population,
history slices defined at the origin, zero-target counts, target availability, fallback and
contract violations. Empty slices MUST be labelled not measurable.

Tuning settings and release rules MUST be declared on development before final exposure.
Compare per-user results and disagreements as well as averages; uncertainty and small cohorts
MUST remain visible. A diversity experiment MUST hold candidates and exclusions fixed, declare
a relevance floor and pool limit, and end in a recorded keep/remove decision. Popularity MUST
remain a valid release choice when personalization lacks sufficient evidence. Offline scores,
coverage and synthetic events MUST NOT establish satisfaction, causal uplift or business gains.

### VI. Exposure-Linked Feedback and Profile Isolation

Historical demonstration profiles and local profiles MUST have separate namespaces and data
paths. Local access MUST use server-issued ownership/session context; knowing another profile
ID MUST NOT grant access. Profile deletion, hide invalidation and cache behavior MUST have
explicit policies and checks.

A recommendation result MUST be immutable. A rendered impression acknowledgment MUST identify
its actual ordered result and owner; generation alone MUST NOT count as exposure. Feedback MUST
reference that impression and an item it contains. Rank and model identity MUST be reconstructed
from trusted records. Stable event IDs and canonical payloads MUST be deduplicated transactionally
with database uniqueness: identical retries succeed once, conflicting payloads fail. Concurrent
replay and missing-reference behavior MUST be tested. Event and receipt times MUST be retained.
Historical ratings, synthetic fixtures and real local demo events MUST remain distinguishable.
A click MUST NOT silently become a positive rating, and absence of a click MUST NOT mean dislike.

### VII. Reproducible Artifacts and Recoverable Releases

Acquire source bytes deliberately, retain source notices and usage conditions, and pin actual
checksums. Immutable release bundles MUST bind model, features, mappings, catalogue, fit cutoff,
configuration and explanation version. Validate a complete candidate before atomically changing
the active release pointer; in-flight requests MUST retain their resolved release identity.
Compatibility failure MUST cause an explicit failure or a declared compatible fallback, never
arbitrary mixed artifacts. Cache identity MUST include release and relevant profile state.

The learner MUST review concrete results before promotion and execute a demonstrated rollback
of the compatible bundle. Rollback MUST NOT erase feedback. Acquisition, migration, retraining
and promotion MUST be explicit operations, never unexpected import or startup effects. Clean
reproduction, interrupted promotion and corruption/mapping failures MUST have recorded evidence.
Measured resource limits MUST be distinguished from proposed budgets and production claims.

### VIII. Independent Checks and Observable Learning

Small hand-inspectable synthetic fixtures MUST precede full-data fitting. Meaningful checks MUST
cover exact time boundaries, post-origin invariance, independent numerical expectations,
shared ranking contracts, metric ordering/ties, API/impression/event joins, ownership,
concurrent deduplication and artifact compatibility/recovery as each feature is implemented.
Tests MUST NOT merely repeat the implementation formula or alter expectations to conceal defects.
Final evaluation MUST NOT run as a routine development or pull-request check.

Learning evidence MUST include predicted rankings, inspected score contributions, a hand-calculated
metric, a diagnosed leak, duplicate-event replay and executed rollback. Session records MUST
separate guided execution, independent explanation and remaining practice. At session end record
last reviewed commit (or unknown), completed task, learner-run commands, actual findings,
explanation, gaps and next exact step. Interview and teaching notes MUST cite actual outcomes
and limitations. The learner verifies and publishes drafted teaching material.

## Product and Technical Boundaries

Recommendation Playground is a local movie-discovery learning application returning up to ten
recommendations by default, with a validated maximum of 50. It MUST use the pinned small MovieLens
dataset and respect its bundled conditions. It MUST NOT imply current streaming availability.
The first release uses a local CPU, Python 3.12, uv with a separate locked environment, typed
Python/API contracts, SQLite and a small template UI. Dependencies MUST be introduced only for
accepted tasks. No paid API, GPU, external posters/plot scraping, public accounts, payments,
distributed infrastructure or deep-learning recommender is required for this release.

Reuse MUST be based on inspected implementations from Documentation Assistant, Document Extraction
Workbench and Research Discovery Assistant, with available/adapt/missing findings. Earlier guide
claims alone MUST NOT establish that a component exists or a concept was learned.

The core ranking runtime MUST remain ordinary deterministic numerical code. LangChain preference
parsing requires an explicit later decision after the core works, authoritative typed metadata
constraints, and evaluation separate from recommendation quality. Runtime multi-agent orchestration
MUST NOT be added merely to repeat earlier frameworks.

## Development and Learning Workflow

Use the installed Spec Kit 1.1.3 Codex skills with their actual `$speckit-*` invocation spelling.
Upgrades require a recorded choice. Verify the active feature using supported feature state,
not Git branch alone. Execute constitution → specify → clarify → plan → checklist → tasks →
analyze → one agreed implementation task → convergence as separately inspected steps. Missing
version capabilities require an explicit manual mapping rather than a silent upgrade.

Specifications MUST request the checks required by this constitution; generic optional-test
examples do not waive them. Plans MUST evaluate the constitution gates before implementation.
Every implementation task MUST identify requirements, owned files, inputs/outputs, checks and
one learning checkpoint. Blocking cross-artifact inconsistencies MUST be resolved before coding.
Use scoped implementation only when the integration honors it; otherwise use an ordinary bounded
instruction. The bundled end-to-end workflow MUST NOT bypass these pauses or run the entire list.
Convergence identifies remaining work; it does not authorize automatic implementation.

Commands MUST be labelled terminal or agent chat, and proposed interfaces MUST be distinguished
from existing commands. Newly implemented CLI commands MUST include help, a smoke invocation and
expected output. Important checks remain learner-run unless explicitly delegated. Agent source
inspection and editorial validation MUST be reported separately from learner verification.
Create small coherent commits with descriptive messages; distinguish pending checks from passed
checks. A commit does not imply learner review, acceptance, push or release authorization.

## Governance

This is proposed version 1.0.0, the first project-specific constitution. The learner approved
its drafting scope; ratification of this text remains pending review. Explicit user instructions
govern work scope. Once adopted, this constitution governs generated specifications, plans and
tasks; generic templates and automated workflows MUST NOT relax it.

Amendments MUST state the rationale, changed principles, affected artifacts/checks and migration
or re-evaluation impact, and receive learner approval. Use a major version for incompatible
principle changes/removals, minor for new or materially expanded rules, and patch for clarifications
without changed obligations. Protocol or acceptance-rule changes MUST have a versioned decision
before affected evaluation, never be adjusted quietly to improve scores. Review compliance at
planning, analysis, each bounded task and milestone convergence. Review of documents MUST remain
separate from software verification and learning assessment.

**Version**: 1.0.0 (proposed) | **Ratified**: TODO(RATIFICATION_DATE): pending learner review | **Last Amended**: 2026-11-14
