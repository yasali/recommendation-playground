# Tasks: Establish Trustworthy Popularity Recommendations

**Input**: spec.md, plan.md, research.md, data-model.md and contracts/ in this feature directory.
**Prerequisites**: Delegated requirements review complete; run analysis before implementation.
**Tests**: Required by FR-016 and the constitution. Author independent expected cases before the
corresponding implementation; learner executes targeted checks and reports actual results.
**Organization**: One agreed task at a time. All checkboxes remain pending until evidence exists.

## Format and global task contract

Task entries use `- [ ] Tnnn [USn] description with paths`. No parallel markers: this learning
workflow executes one task at a time, including when files could technically be edited separately.
All paths are repository-relative. Every task also owns its actual evidence entry in
`learning/session-log.md`; applicable CLI tasks update help and `docs/runbook.md`. Never claim
commands exist before implementing them. A learner execution/review checkpoint is part of each
task, not permission for the agent to run important commands. No task may read real final labels.

Shared constraints: immutable typed records, reject extra fields, NaN/Infinity and Boolean integers;
positive IDs; canonical JSON and schema version 1. Preserve exact constraints in data-model.md.
Each task adds only dependencies it needs and delegates lock/environment changes to the learner.

## Phase 1: Setup

- [x] T001 Author the minimal package and CLI-help foundation in `pyproject.toml`, `.python-version`, `.gitignore`, `src/recommendation_playground/__init__.py`, `src/recommendation_playground/cli.py`, `tests/unit/test_foundation.py` and `README.md`.
  - Requirements: FR-018; SC-007. Depends: reviewed design/checklist/analysis and agreement on T001.
  - Inputs: package/runtime decisions. Outputs: Python `>=3.12,<3.13`, packaged src entry point
    `recommendation-playground`, Typer help only, pytest/Ruff/strict mypy settings. Include safe
    ignores for generated data/artifacts/local custody settings; preserve supplied docs/Spec Kit.
  - Checks: import/help cannot acquire, fit, create storage or start services; no invented doctor.
    Learner resolves `uv.lock` and environment, inspects Python 3.12 and actual help, then runs the
    targeted foundation check. Agent records actual resolved versions only after output.
  - Learning pause: distinguish available CLI help from nonexistent data/model commands; no quiz
    for directory creation. Stop after this foundation, even if installation succeeds.

- [x] T002 Add read-only diagnostics in `src/recommendation_playground/doctor.py`, `src/recommendation_playground/cli.py`, `tests/unit/test_doctor.py` and `docs/runbook.md`.
  - Requirements: FR-018; SC-007. Depends: T001.
  - Inputs: package identity only. Outputs: doctor reports runtime and absent data/model honestly;
    optional artifact validation delegates to T014 when available, not a fake success now.
  - Checks: deny network, subprocess provisioning, mkdir and DB writes; help/JSON failures use
    declared exit/error envelopes. Missing optional data is diagnostic, not auto-provisioning.
  - Learning pause: predict whether doctor can make a missing model available; inspect output.

## Phase 2: Foundational boundaries

- [ ] T003 Define source/manifest records and canonical identity in `src/recommendation_playground/contracts.py` and `tests/unit/test_records.py`.
  - Requirements: FR-002, FR-005, FR-011, FR-016; SC-002, SC-006. Depends: T001–T002.
  - Inputs: data model/artifact contracts. Outputs: source, split, export and snapshot records.
    Constraints: “Positive IDs; half-stars integer 1–10; nonnegative UTC seconds”; “Roles
    `development_fit` or `development_labels`”; “T_dev<T_final”; “empty fit: null max”.
    Nonempty partition bounds required; null bounds only for row_count=0. Hash lowercase SHA-256.
  - Checks: independent serialization examples; bool/string-as-ID, extra fields, invalid ratings,
    conflicting roles/bounds rejected. No ranking logic or real data.
  - Learning pause: interpret a valid-shaped but time-incompatible record rejection.

- [ ] T004 Document custody and author the synthetic fixture in `docs/data-custody.md`, `docs/data-dictionary.md`, `tests/fixtures/tiny/movies.csv`, `tests/fixtures/tiny/ratings.csv`, `tests/fixtures/tiny/cases.json` and `learning/fixture-predictions.md`.
  - Requirements: FR-003, FR-015, FR-017; SC-001, SC-007. Depends: T003.
  - Inputs: guide cases and custody research. Outputs: about six users/eight movies/20–30 ratings,
    cutoffs, low/future/exact-boundary, metadata-only, unknown user, ties/empty cases. Extra small
    variants may express impossible-to-combine cases without changing base fixture expectations.
  - Checks: manual fixture/schema audit; no expected ranking copied from scorer output. Record
    procedural/context limitations and source/final no-read rules, not chmod security claims.
  - Learning pause: learner predicts exact eligible IDs and explains the raw-archive custody risk.

## Phase 3: US1 — Inspect a trustworthy historical snapshot (P1)

Goal: inspect input integrity and a frozen, safe development export without a ranker.
Independent acceptance: synthetic exact-cutoff/role/export cases, then learner-approved actual
source audit and protocol. No popularity implementation before T010 completes.

- [ ] T005 [US1] Implement audited source parsing in `src/recommendation_playground/data/audit.py`, `tests/unit/test_audit.py` and `docs/data-dictionary.md`.
  - Requirements: FR-002, FR-016; SC-006. Depends: T003–T004.
  - Inputs: synthetic CSVs. Outputs: exact-header parser; unique movie ID and user/movie key checks;
    source-reference check, UTC range, rating/activity histograms and sparsity. Missing genres
    normalize to empty; source ratings reference full source movies, not an origin catalogue.
  - Checks: duplicate/conflicting keys, nulls, malformed IDs/timestamps/half-stars/missing references;
    error details custody-only, safe aggregate counts to normal output.
  - Learning pause: trace one CSV row to normalized units; explain unknown observation versus dislike.

- [ ] T006 [US1] Implement bounded custody acquisition in `src/recommendation_playground/data/custody.py`, `tests/unit/test_acquisition.py` and `src/recommendation_playground/cli.py`.
  - Requirements: FR-001, FR-018; SC-006, SC-007. Depends: T005.
  - Inputs: synthetic HTTP/archive responses and reviewed source URL. Outputs: `data acquire`/audit
    help, notices/hash manifests, safe errors; no real download by agent.
  - Checks: 10s connect, 30s read inactivity, 120s total; 50 MiB archive, 250 MiB expanded total,
    100 MiB/member, 20 members; at most 3 same-host HTTPS redirects; no automatic retries.
    Reject traversal/symlinks/HTTP failure/checksum mismatch; fresh temporary attempts, no overwrite.
  - Learning pause: learner inspects refusal of changed pinned bytes before choosing any new dataset.

- [ ] T007 [US1] Define split/proposal and safe export in `src/recommendation_playground/data/split.py`, `tests/unit/test_split.py`, `src/recommendation_playground/cli.py` and `docs/evaluation-protocol.md`.
  - Requirements: FR-004, FR-005, FR-015, FR-018; SC-002, SC-007. Depends: T005–T006.
  - Inputs: synthetic audited records. Outputs: `split propose/create/verify`; nearest-rank
    ceil(p*n)-1 timestamps at .70/.85 with inclusive ties; approved config required for create.
    Role-specific exports, full assignments kept in custody, sanitized summary allowlist.
  - Checks: collapsed origins fail; counts/partition completeness; label-window bounds; frozen
    destination conflicts; publication completion manifest and interrupted retry semantics.
  - Learning pause: predict which side contains an event exactly at each origin.

- [ ] T008 [US1] Implement snapshot loading and eligibility in `src/recommendation_playground/data/snapshot.py`, `src/recommendation_playground/ranking/eligibility.py`, `tests/unit/test_snapshot.py` and `tests/unit/test_eligibility.py`.
  - Requirements: FR-005, FR-006, FR-011, FR-016; SC-001, SC-002, SC-006. Depends: T007.
  - Inputs: synthetic fit exports and learner eligibility predictions. Outputs: role/hash/path/bounds
    validation, catalogue, seen/positive sets and ascending bijective mappings, no popularity scores.
    “positive subset of seen”; unknown valid ID empty history; “metadata restricted to catalogue”.
  - Checks: future mutation at fixed origin preserves fit content; changed provenance may differ;
    label manifest rejection, mapping/path escape/symlink failure, empty partitions with null bounds.
  - Learning pause: inspect predicted surviving IDs, including low-rated seen and zero-positive movies.

- [ ] T009 [US1] Rehearse custody enforcement on synthetic inputs in `tests/integration/test_custody_boundary.py` and `docs/data-custody.md`.
  - Requirements: FR-015, FR-016, FR-018; SC-002, SC-007. Depends: T006–T008.
  - Inputs: synthetic final markers, allowed exports and invalid role substitutions. Outputs:
    inspected test evidence and explicit policy review before any actual acquisition.
  - Checks: raw/final details absent in standard outputs; no final files in export; bounds/hash
    checks cannot be bypassed by role alone; interrupted publication remains untrusted.
  - Learning pause: learner explains what software checks enforce versus what context rules require.

- [ ] T010 [US1] Guide real acquisition, structural audit and frozen protocol approval in `docs/evaluation-protocol.md`, `docs/data-dictionary.md`, `configs/split.json` and `docs/source-notice.md`.
  - Requirements: FR-001–FR-006, FR-015, FR-017, FR-018; SC-002, SC-007. Depends: T009.
  - Inputs: learner-selected custody path and actual safe audit output. Outputs: real hashes/notices,
    concrete approved origins and local frozen export, generated bytes excluded from Git. Agent
    never reads full archive/ratings/final files; learner supplies only sanitized evidence.
  - Checks: source terms, schema/counts, tied quantiles and slice viability. Insufficient/unusable
    slices pause for one recorded pre-model decision; no ranking-quality-dependent boundary shifts.
  - Learning pause: learner explains timestamp versus availability and approves actual protocol.
    Hard stop for output/approval; task remains incomplete if either is absent.

## Phase 4: US2 — Receive and explain popularity (P1)

Goal: exact eligible order with inspectable counts over an approved snapshot.
Independent acceptance: fixed synthetic snapshots with manually derived counts/IDs; CLI and HTTP
share service semantics. Real fitting follows successful fixture review.

- [ ] T011 [US2] Define recommendation contracts in `src/recommendation_playground/contracts.py` and `tests/unit/test_recommendation_records.py`.
  - Requirements: FR-008–FR-011, FR-016; SC-001, SC-006. Depends: T010.
  - Inputs: request/result contract. Outputs: namespace/source compatibility; k integer 1–50 default
    10, positive user IDs, exact as_of origin, method popularity, extra-field rejection. Item
    “score integer>=0”; result profile_hash and release_id=null, finite timings, no exposure claim.
  - Checks: numeric strings/bools, duplicate IDs, rank gaps, unsupported namespace/method, stale
    time; partial precedence empty_catalogue→no_eligible_candidates→fewer_than_k.
  - Learning pause: explain why an unknown valid ID succeeds but an invalid snapshot time fails.

- [ ] T012 [US2] Implement positive-count ranker in `src/recommendation_playground/ranking/popularity.py` and `tests/unit/test_popularity.py`.
  - Requirements: FR-007, FR-009, FR-010, FR-016; SC-001, SC-003. Depends: T010–T011.
  - Inputs: approved fixture expectations and fit-only snapshot. Outputs: threshold_half_stars=8;
    all eligible IDs scored, counts descending then numeric ID ascending, actual-count reason facts.
  - Checks: independently derived ties, zero counts, low ratings, unknown users and no-positive
    history; no label reader or implicit candidate broadening; full fit set counted once.
  - Learning pause: learner predicts full score table and reconstructs one count before executing.

- [ ] T013 [US2] Add explicit fit and immutable bundle publication in `src/recommendation_playground/serving/artifacts.py`, `src/recommendation_playground/cli.py`, `configs/popularity.json` and `tests/integration/test_fit_bundle.py`.
  - Requirements: FR-007, FR-011, FR-018; SC-002, SC-005, SC-006. Depends: T012.
  - Inputs: approved fit export and config. Outputs: new model bundle with all declared content and
    provenance hashes, counts/profiles/mapping and completion manifest. No active release pointer.
  - Checks: roundtrip, partial publication, destination conflict and changed source/code identities;
    labels/final phase rejected; fixed-origin future mutation compares content, not run UUID.
  - Learning pause: learner runs fixture fitting, then real fitting; inspect actual output identity.

- [ ] T014 [US2] Validate served bundles and extend doctor in `src/recommendation_playground/serving/artifacts.py`, `src/recommendation_playground/doctor.py` and `tests/unit/test_artifact_validation.py`.
  - Requirements: FR-011, FR-016, FR-018; SC-006. Depends: T013.
  - Inputs: synthetic valid/corrupt bundles. Outputs: explicit unavailable/incompatible errors;
    no fallback to an arbitrary bundle; doctor optional model-manifest validation now implemented.
  - Checks: missing member, hash/mapping mismatch, negative count, post-origin profile and schema
    mismatch; empty valid bundle accepted; no automatic fitting/repair.
  - Learning pause: learner hypothesizes cause of one deliberately mismatched mapping before diagnosis.

- [ ] T015 [US2] Compose service and CLI inspection in `src/recommendation_playground/serving/service.py`, `src/recommendation_playground/cli.py`, `tests/integration/test_recommendation_service.py` and `tests/unit/test_cli.py`.
  - Requirements: FR-008–FR-011, FR-017, FR-018; SC-001, SC-003, SC-006. Depends: T014.
  - Inputs: verified bundle/request. Outputs: validate→eligibility→rank→explain→response; inspect
    history/count contributions; recommend strict JSON request; immutable response, no write events.
  - Checks: same semantics across commands; safe error envelope/exit status; deterministic repeated
    semantic outputs; namespaced cold-user fallback and profile/exclusion provenance.
  - Learning pause: inspect at least five actual profiles spanning history categories; record
    smaller/unavailable categories honestly, add separate synthetic cases without inflating counts.

- [ ] T016 [US2] Expose localhost HTTP in `src/recommendation_playground/api/main.py` and `tests/integration/test_api.py`.
  - Requirements: FR-008–FR-011, FR-016, FR-018; SC-001, SC-006, SC-007. Depends: T015.
  - Inputs: same service and explicit bundle catalogue. Outputs: GET /health and POST
    /recommendations, 422 validation, 404 unknown snapshot, 503 incompatible/unavailable artifact;
    unknown users and empty valid responses remain 200. No event/profile endpoints or UI.
  - Checks: injected factory, explicit configuration, no import/startup provisioning; HTTP/CLI
    equivalent ordered results; errors hide private paths. Add FastAPI/Uvicorn/HTTPX only here.
  - Learning pause: learner serves localhost and predicts wrong-as_of versus unknown-user responses.

## Phase 5: US3 — Inspect first development evaluation (P2)

Goal: per-user metric and population evidence with honest aggregate limitations.
Independent acceptance: ordered synthetic lists and targets, independent arithmetic and library
cross-check before any real development evaluation.

- [ ] T017 [US3] Define evaluation records in `src/recommendation_playground/contracts.py` and `tests/unit/test_evaluation_records.py`.
  - Requirements: FR-012–FR-016; SC-004, SC-005. Depends: T016.
  - Inputs: data-model evaluation entities. Outputs: phase=development, source kind, k, provenance,
    user/slice populations, resources, status and null metric reason records; no final role.
  - Checks: zero targets require null quality; null denominators explicit; synthetic/real separation;
    invalid run cannot be relabelled completed by missing violation fields.
  - Learning pause: predict whether zero targets mean zero score or unmeasurable quality.

- [ ] T018 [US3] Implement ordered-list metrics in `src/recommendation_playground/evaluation/metrics.py` and `tests/unit/test_metrics.py`.
  - Requirements: FR-013, FR-016, FR-017; SC-004. Depends: T017.
  - Inputs: independently calculated cases. Outputs: binary Recall and discounted nDCG from served
    IDs, not tied raw score averaging. Add scikit-learn as development cross-check only here.
  - Checks: library aligned unique position scores, ties fixed by serving order, empty targets,
    truncated lists; numerical tolerance 0.000001 using full-precision expectations, not 0.704.
  - Learning pause: learner hand-calculates the three-target/two-hit example before scorer execution.

- [ ] T019 [US3] Define targets and slice/coverage aggregation in `src/recommendation_playground/evaluation/populations.py` and `tests/unit/test_populations.py`.
  - Requirements: FR-012, FR-014, FR-016; SC-004, SC-005. Depends: T018.
  - Inputs: fit snapshot and distinct development targets. Outputs: E-intersected positives;
    unavailable versus already-seen counts; macro quality |R|>0; all label-active and evaluable
    coverage cohorts; 0/1–4/>=5 fit-history slices and overlapping no-positive diagnostic.
  - Checks: future-only users are cold; label movies outside fit catalogue valid unavailable
    targets; empty population/catalogue null with reason; nonempty zero recommendations coverage 0.
  - Learning pause: compare one user's numerator/denominator and explain two coverage populations.

- [ ] T020 [US3] Implement development runner/report in `src/recommendation_playground/evaluation/runner.py`, `src/recommendation_playground/cli.py` and `tests/integration/test_evaluation_runner.py`.
  - Requirements: FR-011–FR-016, FR-018; SC-004, SC-005, SC-006. Depends: T019.
  - Inputs: verified model and matching split development-label manifests. Outputs: immutable
    ordered recommendations before target join; all seven report files; errors/invalid runs retained.
  - Checks: label origin/split mismatches; final phase denied; malformed ranking invalidates rather
    than repairs; reproducible semantic metrics/populations; interrupted report publication.
  - Learning pause: inspect per-user values before aggregate; distinguish low score from invalid run.

- [ ] T021 [US3] Add and guide pinned development integration in `tests/integration/test_development_pipeline.py`, `docs/runbook.md` and `docs/content-notes.md`.
  - Requirements: FR-001, FR-007, FR-011–FR-018; SC-001–SC-007. Depends: T020.
  - Inputs: actual safe export/model; explicitly marked real_data, excluded from default tests.
    Outputs: learner-run data→fit→recommend→explain→evaluate evidence, report paths and limitations.
  - Checks: missing approved export visibly skips and cannot count as acceptance; no network/raw
    custody reads in integration; real report includes slice counts, target limits and provenance.
  - Learning pause: learner explains one per-user result and one limitation in their own words.

## Phase 6: Cross-cutting completion

- [ ] T022 Add resource measurement and clean reproduction guidance in `scripts/measure_baseline.py`, `tests/unit/test_measurement_contract.py` and `docs/runbook.md`.
  - Requirements: FR-015, FR-016, FR-018; SC-005, SC-007. Depends: T021.
  - Inputs: approved 100-request saved mix, 10 warmups, concurrency 1 and real named bundle.
    Outputs: cold-load/fit timing, artifact bytes, peak RSS and warm request p50/p95 with units and
    stage boundaries; proposed p95<500ms diagnostic budget; no invented hardware/scale claims.
  - Checks: measurement output schema/invalid sample sets; default quality gates then learner-run
    measurement and reproduction. Tests verify instrument contract, not unstable speed thresholds.
  - Learning pause: explain what timing includes and why a laptop p95 does not establish an SLA.

- [ ] T023 Record milestone convergence evidence in `docs/handover.md`, `docs/content-notes.md`, `learning/skills.csv` and `learning/session-log.md`.
  - Requirements: FR-016–FR-018; SC-001–SC-007. Depends: T022 plus all prior learner outputs.
  - Inputs: completed local checks, real baseline report and learner explanations. Outputs:
    requirement-to-evidence links, outstanding gaps, next exact feature/task and reviewed commit.
    Invoke `$speckit-converge` separately; added work is not automatic implementation authority.
  - Checks: no checkbox completion without actual evidence; no final evaluation, local events,
    personalization, rollback or satisfaction claims for this first feature.
  - Learning pause: learner defends one design choice and explains one failure; record actual
    guided/independent status and keep unanswered exercises open.

## Dependencies and execution order

T001 → T002 → T003 → T004 → US1(T005–T010) → US2(T011–T016) → US3(T017–T021)
→ T022 → T023. Dependencies within each story are sequential as stated. T010's actual protocol
approval is a hard gate before T011/T012, not replaceable by generic document approval.

US1 offers an independently useful audited snapshot/export without a recommender. US2 is the
first recommendation MVP; US3 adds measurement. Tests can use hand-authored inputs independently
of other story internals, while real end-to-end completion follows the explicit dependency chain.

## Parallel opportunities (not selected)

- US1: source parser review and custody policy review could be independent after contracts; here
  T005 and T009 remain sequenced for learner attention.
- US2: request-contract and fixture score-table review are separable; implementation still waits
  for protocol approval and one-task agreement.
- US3: metric arithmetic and population examples could be reviewed separately; T018/T019 remain
  sequential so the learner can inspect each denominator.

No multi-agent implementation or parallel task execution is authorized by these examples.

## Implementation strategy and next bounded task

Propose T001 only: package, help and side-effect contract. Do not add doctor (T002), data commands,
rankers or API in that task. Before starting, state owned files and the learner command checkpoint.
User approval of this task list means approval of the decomposition, not every implementation.
Keep all tasks unchecked until their software and required learner evidence are recorded.
