# Feature Specification: Establish Trustworthy Popularity Recommendations

**Feature Branch**: `main` (no feature branch created; feature state selects this specification)

**Created**: 2026-11-14

**Status**: Learner-approved scope — clarification review complete; ready for planning

**Input**: Establish a local historical movie recommendation service with a reproducible
chronological protocol, shared eligibility, positive-count popularity, deterministic explanations,
unknown-user fallback and tiny learner-inspectable fixtures. Follow the implementation guide
and ratified constitution. This feature specification does not authorize implementation.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Inspect a Trustworthy Historical Snapshot (Priority: P1)

As the learner, I want to inspect a pinned dataset and know which information was available at
a chosen origin, so that later results cannot benefit from future interactions.

**Why this priority**: Even a perfectly implemented ranking formula is misleading on leaked data.

**Independent Test**: Use a small synthetic dataset to inspect fitting rows, catalogue membership,
seen items and label assignments without needing a recommender.

**Acceptance Scenarios**:

1. **Given** ratings before, exactly at and after origin T, **When** a snapshot is constructed,
   **Then** only rows at or before T affect fitting, catalogue and user history.
2. **Given** a movie first rated after T, **When** candidates are inspected, **Then** it is absent
   even when its title and genres exist in the metadata.
3. **Given** a frozen split, **When** later positive ratings are added in a quarantined fixture,
   **Then** pre-origin fitting values, candidate IDs and history remain unchanged; label counts
   may change and the new dataset identity is recorded.
4. **Given** duplicate source keys or missing referenced movies, **When** data is audited,
   **Then** the audit fails with offending keys; no silent correction creates a trusted snapshot.
5. **Given** final-window data, **When** ordinary development inspection runs, **Then** only the
   authorized structural summary is available, not user-level final targets or quality scores.

### User Story 2 - Receive and Explain a Popularity List (Priority: P1)

As a historical demonstration user, I want up to ten eligible unseen movies with an inspectable
reason, so I can understand the baseline and later judge whether personalization adds value.

**Why this priority**: A deterministic, traceable baseline is the reference for every later method.

**Independent Test**: Given a fixed synthetic snapshot, predict exact ordered IDs and positive
counts, request the list, and reconstruct every reason from fitting rows.

**Acceptance Scenarios**:

1. **Given** eligible movies with positive counts 3, 2 and 2, **When** ranked, **Then** the count-3
   movie precedes the count-2 movies, whose numeric IDs determine their order.
2. **Given** a user who rated one of these movies below 4.0 before T, **When** requesting a list,
   **Then** that movie is excluded as seen, without increasing its positive count.
3. **Given** an unknown historical user, **When** requesting recommendations, **Then** the system
   returns the same non-personalized popularity order for the catalogue with an explicit
   unknown-user fallback reason; it does not invent preferences.
4. **Given** only two eligible movies and k=10, **When** requesting a list, **Then** exactly two
   unique movies and an insufficient-candidates reason are returned. No candidates yields an
   empty list with an explicit reason.
5. **Given** invalid k, an unsupported method, mismatched as_of or incompatible snapshot,
   **When** requesting a list, **Then** the request is rejected with a distinct actionable reason.
6. **Given** a local-profile identifier in historical mode, **When** requesting a list,
   **Then** the namespace is rejected rather than interpreted as a MovieLens user.

### User Story 3 - Inspect the First Development Evaluation (Priority: P2)

As the learner, I want per-user baseline results and slice counts before relying on an average,
so that I can identify what the offline comparison measures and misses.

**Why this priority**: Evaluation follows a trustworthy snapshot and ranking contract.

**Independent Test**: Feed hand-authored ordered lists and targets into the evaluator, calculate
Recall/nDCG independently, and inspect populations and exclusions without fitting a model.

**Acceptance Scenarios**:

1. **Given** three relevant eligible targets and hits at ranks 1 and 3 in a five-item list,
   **When** scoring, **Then** Recall@5 is 2/3 and nDCG@5 is approximately 0.704.
2. **Given** a user with no eligible positive target, **When** aggregating quality,
   **Then** that user is excluded from macro Recall/nDCG and counted separately, while remaining
   in coverage reporting if active in the label window.
3. **Given** a held-out positive for an unseen-at-origin movie, **When** reporting targets,
   **Then** it appears in the unavailable-target count, not eligible relevance.
4. **Given** no evaluable users in a slice, **When** summarizing, **Then** quality is not measurable
   with its zero count, never a fabricated zero-quality score.
5. **Given** identical data, split, settings and ordered lists, **When** rerunning evaluation,
   **Then** metric values, populations and recommendation order reproduce exactly, even when
   run IDs and resource timings differ.

### Edge Cases

- All eligible movies have zero positive counts: retain numeric-ID ordering.
- Every catalogue movie was seen: return an empty list, never relax exclusions.
- Tied timestamps cross a proposed percentile: keep the whole timestamp together.
- No positive history despite many low ratings: label no-positive-history; popularity still works.
- User known only through future rows: unknown at the origin, regardless of future activity.
- Missing or conflicting source keys, malformed timestamps or invalid ratings: reject during audit.
- Empty catalogue: no recommendations; coverage is not measurable because its denominator is zero.
- Scores from another method, arbitrary historic time reconstruction and local feedback are outside
  this feature; reject unsupported requests rather than silently adapting them.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: Acquire and identify the official small MovieLens snapshot with actual byte hashes,
  source URL, acquisition time, source notices, usage conditions and parsing identity. Reacquisition
  MUST verify pinned bytes and fail on mismatch. Keep raw data outside version control.
- **FR-002**: Audit filenames, headers, row counts, nulls, duplicate/conflicting keys, rating scale,
  integer IDs, UTC timestamps and movie references. Report activity distributions and sparsity.
  Duplicate user/movie observations require a reviewed policy before fitting; do not count silently.
- **FR-003**: Provide a clearly labelled synthetic fixture with approximately six users, eight movies
  and 20–30 interactions, including exact-cutoff, future, low-rating, unknown-user, zero-score,
  tied-score, metadata-only and empty-result cases. Synthetic rows MUST NOT enter real metrics.
- **FR-004**: Propose global origins near the 70th and 85th timestamp percentiles using structural
  audit only. Record actual UTC values, row assignments and hashes. Obtain learner approval of
  the evaluation protocol before implementing rankers. Freeze boundaries without splitting ties.
- **FR-005**: Development fitting uses timestamp <= T_dev; development labels use
  T_dev < timestamp <= T_final. Final fitting may later use timestamp <= T_final; final labels
  use timestamp > T_final through the pinned snapshot end. Profiles remain static within a phase.
- **FR-006**: Derive catalogue C_T from movies rated at or before T, and seen set S_u(T) from every
  such rating by the user. Candidates are C_T minus S_u(T). Metadata-only future movies stay out.
- **FR-007**: Count fitting ratings >=4.0 per movie. Score every eligible movie, including zero-count
  movies. Sort positive counts descending then numeric movie ID ascending. Repeated identical
  requests MUST return identical IDs, counts and reasons.
- **FR-008**: Validate integer k in 1–50 (default 10), profile namespace/ID, supported method,
  snapshot identity and as_of equal to that snapshot's origin. Unknown valid historical IDs use
  popularity fallback; malformed IDs and local namespaces are rejected. No local profile store is
  introduced by this feature.
- **FR-009**: Return unique eligible items, contiguous ranks, finite counts, at most k entries,
  explicit short/empty reasons and unknown/no-positive-history diagnostics as applicable.
- **FR-010**: Each item MUST identify movie/title, rank, count and the reason “Popular in this
  training snapshot: N positive ratings.” Results MUST identify request, mode, snapshot/model/
  config versions, fit origin, candidate/exclusion counts and fallback. No probability or enjoyment
  claim is permitted. Normal known-user popularity is explicitly non-personalized, not a failure.
- **FR-011**: Persist stable movie-ID mappings and provenance binding code/data/split/config/model/
  explanation identities. Reject incompatible mappings, cutoffs or missing/corrupt artifacts.
  Inspectable contributions MUST permit reconstruction of counts from fitting rows.
- **FR-012**: Evaluate distinct held-out targets rated >=4.0 intersected with the user's eligible
  set. Macro Recall/nDCG include only users with at least one such target; report excluded users
  and unavailable/already-seen positive targets separately. Missing ratings are unobserved, not dislikes.
- **FR-013**: Recall@k equals hits divided by eligible target count. nDCG@k discounts binary hits by
  1/log2(rank+1) and normalizes by the ideal sum for min(k, target count). Use actual served ordering,
  including deterministic ties. Main evaluation uses k=10.
- **FR-014**: Coverage equals distinct recommended movies divided by catalogue size, over all users
  with label-window activity, including zero-target users. Also report evaluable-cohort coverage.
  Report no-history, 1–4-rating, >=5-rating and no-positive-seed slices from fitting history only;
  include counts, fallback frequency, list lengths and violations. Empty denominators are not measurable.
- **FR-015**: Save development aggregate and per-user results with provenance, resource measurements
  and explicit limitations. Final quality evaluation MUST remain unavailable during this feature.
  Establish and document a separate final-evaluation access boundary before full-data ranker work;
  ordinary development reports may expose structural counts only. Access controls are acceptance
  requirements, not satisfied merely by naming a directory “final.”
- **FR-016**: Meaningful verification MUST cover every requirement using independent tiny expected
  results, exact-cutoff and future-mutation tests, request/response boundary cases, artifact mismatch
  rejection and pinned-development-data integration. Tests MUST NOT repeatedly use final labels.
- **FR-017**: Each implementation task MUST have requirement IDs, owned files, inputs/outputs,
  checks and a learning pause. The learner predicts fixture results before execution, inspects
  at least five profiles spanning history groups, reconstructs one count and calculates a small
  metric example. Record actual explanations and gaps separately from software success.
- **FR-018**: New acquisition/fitting/evaluation operations MUST be explicit and learner-executed,
  with help, expected results and distinct failure reasons. Imports, startup and inspection MUST
  NOT silently acquire data, fit models or change a frozen split. Preserve prior run artifacts.

### Key Entities *(include if feature involves data)*

- **Dataset manifest**: Source conditions, byte identities, acquisition, audit and parser evidence.
- **Split manifest**: Approved origins, inclusivity, immutable row assignments and phase identities.
- **Historical snapshot**: Origin, eligible catalogue, fitting history, mappings and provenance.
- **Historical profile**: Namespaced user identity and pre-origin seen/positive history only.
- **Recommendation request/result**: Requested snapshot/time/k/method and immutable ordered items,
  grounded reasons, exclusions, fallback and trace identity.
- **Popularity artifact**: Snapshot-bound positive counts and mapping/configuration identities.
- **Development evaluation run**: Ordered recommendations, eligible targets, per-user metrics,
  aggregates, population definitions, resource findings and reproducibility identifiers.
- **Learning record**: Prediction, learner command/output, explanation, gap and next bounded step.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Every synthetic case has independently reviewed expected candidates and order;
  all ranking checks report zero seen, duplicate, ineligible or non-finite outputs (FR-003, 006–010, 016).
- **SC-002**: Exact-cutoff and post-origin mutation checks demonstrate that future events cannot
  alter fitting values, candidate IDs or pre-origin history (FR-004–006, 016).
- **SC-003**: A learner can reconstruct one returned popularity count from fitting rows and inspect
  five profiles with explicit exclusions/fallback; evidence records whether explanation was guided
  or independent, and does not claim understanding before a response (FR-007, 010, 011, 017).
- **SC-004**: Tiny metric cases match independently calculated Recall/nDCG within 0.000001;
  all coverage and quality populations are explicit and zero-denominator cases are labelled
  not measurable (FR-012–014, 016).
- **SC-005**: A complete pinned-data development baseline report reproduces IDs, counts and metrics,
  reports every declared slice and target limitation, and reveals no final quality results
  (FR-001, 002, 011–015, 018).
- **SC-006**: Every invalid request, incompatible artifact and corrupt-input case produces an
  actionable failure rather than a misleading list. Repeated valid requests preserve order
  (FR-002, 008–011, 016).
- **SC-007**: Source/audit evidence, frozen protocol, final-access boundary and task learning records
  are reviewable before the relevant fitting steps; no silent acquisition or fit occurs
  (FR-001–005, 015, 017, 018). These are acceptance targets, not achieved results.

## Assumptions

- The guide's >=4.0 relevance, inclusive fitting cutoff and first-observed catalogue policy are
  accepted through specification approval. Actual origins depend on the dataset audit; no dates or
  measured quality thresholds are invented here.
- Titles and genres are retrospective metadata, not a reconstructed historical availability log.
  Tags, streaming rights, posters and plots are excluded.
- This feature establishes a historical demonstration and development baseline. Live onboarding,
  local-profile persistence/UI, impression/event ingestion, content/CF ranking, diversity,
  final model selection and release promotion/rollback belong to later features.
- The historical service must expose results for inspection, but transport, screens and package
  choices are planning decisions. No application commands exist yet.
- Source usage conditions must be checked against the acquired snapshot before use. This document
  does not grant permission to redistribute source data.
- Final data protection design is a mandatory planning decision with inspectable enforcement;
  no strong isolation is claimed before implementation and verification.
- A low offline score does not invalidate a correct baseline. The project measures historical
  observed-target recovery, not causal recommendation impact or present-day satisfaction.
