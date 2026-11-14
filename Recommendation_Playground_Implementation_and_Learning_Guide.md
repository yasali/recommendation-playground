# Recommendation Playground
## Implementation, cumulative learning, interview and publishing guide

**Prepared: 14 November 2026. Status: implementation and learning plan; the application has not been built or benchmarked by preparing this document.**

This is the next project after the Software Documentation Assistant, Document Extraction Workbench and Research Discovery Assistant. Use project names throughout your repository, learning log and agent conversations.

**Your working method: understand → predict → execute → inspect → explain.** The coding agent writes implementation, tests and documentation. You personally execute important setup, Spec Kit, data, training, evaluation, failure-recovery and release commands. You decide requirements and trade-offs. You inspect actual outputs and explain what happened. You do not need to handwrite code or memorize framework APIs.

Give the agent this guide together with the mentor prompt in section 23. It must guide one meaningful step at a time and wait for your output. Possession of this document is not permission to build the whole application autonomously.

All proposed thresholds, workloads, dates selected from data, session estimates and command interfaces are learning choices to validate during implementation. No measured improvement, completed component or production operating history is assumed.

## 1. What we are building, and why

Build a local movie recommendation application that answers:

> “Given what this person liked before, which ten eligible movies should we show next, why these movies, and how do we know this ranking is useful?”

Searching retrieves items matching an explicit query. Recommendation ranks items using a person's available history and a product objective, often without a query. A relevant-looking list can still be poor: it may repeat watched items, recommend the same popular movies to everybody, fail for new users or be evaluated using future information.

The product problem is helping a person discover something worth considering in a large catalogue. The engineering problem is making that decision explainable, reproducible and measurable despite incomplete preferences and biased feedback.

A user can:

- Open a clearly labelled historical MovieLens demonstration or a separate local profile.
- Obtain up to ten recommendations, excluding already-rated/seen and explicitly hidden items according to the contract.
- Inspect a concise reason grounded in the actual method: popularity, shared genres or collaborative evidence.
- Start with no history, optionally select genres or seed movies, and see an explicit fallback.
- Compare methods for the same profile and snapshot without interpreting scores as probabilities.
- Click, hide or explicitly rate a movie through linked, deduplicated feedback events.
- Inspect what was displayed, the model version, fallback reason and ranking trace.

The learning dashboard compares popularity, genre-content and item-item collaborative filtering. It also offers one controlled diversity experiment. The application recommends titles; it does not stream movies or promise current availability on Netflix or another service.

Example learning scenario: choose a demonstration user with several positive science-fiction ratings before the cutoff. Predict three plausible recommendations and one item that must be excluded. Run all three methods. Inspect whether the differences come from the candidate set, features, scores or fallback. Change only one setting and repeat.

### First release boundaries

Use the small MovieLens dataset, a local CPU, SQLite and the existing Python/API/UI/testing conventions. Start with a tiny hand-inspectable fixture; then evaluate the complete pinned small dataset. There is no paid API prerequisite. Do not add external posters, plot scraping, accounts, payments, streaming integrations, distributed infrastructure or a deep-learning recommender to the first release.

LangChain and LangGraph were hands-on requirements in the Research Discovery Assistant. Here, the main runtime is ordinary Python and numerical ranking. Reuse their lessons about typed boundaries, tracing, limits and state; do not put a language model inside scoring merely to repeat a framework. The coding agent still uses your development harness and Spec Kit. An optional conversational preference feature is described separately in section 21.

### Milestones

| Milestone | Product outcome | New learning |
| --- | --- | --- |
| Establish | Dataset, temporal protocol, recommendation contract and popularity baseline | Information availability, eligibility and trustworthy baselines |
| Personalize | Genre-content and collaborative methods under one interface | Representation, sparse interactions, similarity and cold start |
| Measure | Reproducible method comparison and diversity experiment | Ranking metrics, slices, uncertainty and objective trade-offs |
| Observe and Release | Linked feedback, failure drills, versioned serving and rollback | Exposure bias, idempotency, freshness and release judgment |

Success is a trustworthy comparison and an operable service. A complex method need not beat popularity for you to complete the learning.

## 2. How this builds on the earlier projects

| Earlier concept | Reuse here | New difficulty | Your proof of understanding |
| --- | --- | --- | --- |
| Retrieved documentation and ranked papers | Candidate sets and scoring traces | Personalization without an explicit query | Explain why two users get different lists |
| Citations and field provenance | Reason codes tied to actual scoring inputs | A plausible explanation may not describe the real ranker | Reject an unsupported “because you liked” reason |
| Typed extraction/tool contracts | Recommendation, profile, impression and event contracts | Valid JSON can still contain invalid rankings | Catch duplicate, seen or ineligible items |
| Checkpoints and replay-safe review | Idempotent event ingestion and versioned releases | A repeated click must not become two observations | Replay events and inspect database counts |
| Shared budgets and worker traces | Request limits and stage/resource traces | A numerical pipeline can fail without any LLM call | Locate a mapping or scoring failure |
| Corpus snapshots and held-out tasks | Dataset, temporal split and protected final evaluation | Future ratings can leak through counts and features | Detect a contaminated popularity artifact |
| Agent-assisted delivery | Scoped tasks, review and explicit learning pauses | The coding agent may inadvertently reshape the benchmark | Review split and scorer changes independently |
| Keep/remove architecture decision | Choose a ranker from measured evidence | Overall gains may hide cold-start harm | Defend a slice-aware release decision |

Do not assume that completing an earlier guide means every planned asset exists. Inspect the actual repositories first. Preserve your earlier strengths while transferring the method to non-LLM machine learning.

## 3. First session: inspect, recall and agree

The implementation agent begins with read-only inspection of repository locations you supply. It records `available`, `adapt` or `missing` for:

| Asset | What to inspect | Reuse decision |
| --- | --- | --- |
| Spec Kit | Version, integration, invocation spelling and active-feature behavior | Preserve the working pinned toolchain |
| Python/uv | Runtime, lockfile, package layout and command entry points | Reuse conventions, with a separate project environment |
| API/UI | FastAPI request validation, templates and error presentation | Adapt the existing small local application shell |
| SQL/persistence | Migration tooling, transactions and deduplication | Adapt events and release records |
| Evaluation harness | Run manifests, JSON output and protected test handling | Add ranking-specific scorers and slice summaries |
| Logging | Request IDs, versions, stage duration and error codes | Add candidate/exclusion/score traces |
| CI/container | Locked setup, test conventions and artifact promotion | Add data boundary and ranking contract gates |
| Learning records | Skills/gaps, session log, decisions and evidence links | Continue the existing format |

Write the findings in `docs/handover.md`. Then you answer two questions before the agent explains them: “What made a citation trustworthy in the earlier projects?” and “Why did more agents not automatically mean a better result?” Transfer those answers to ranking evidence and model complexity.

Next, write `docs/setup-decisions.md`: Python/runtime compatibility; dependency choices; dataset source and usage conditions; CPU/memory expectations; UI/API choice; Spec Kit version/integration; local-only deployment boundary. Include only environment evidence that changes a decision, such as the actual Python version or training memory limit. Avoid a general machine inventory or secrets.

**First-session gate:** you can explain the product objective, distinguish offline ranking from actual satisfaction, identify two reused components and state the first bounded task. Stop for your input before implementation.

## 4. Stack, repository and setup commands

### Default stack

| Concern | Choice | Why it is here |
| --- | --- | --- |
| Language/package manager | Python 3.12 and uv, compatible locked versions | Consistency with earlier projects |
| Specification | Existing GitHub Spec Kit integration | Requirements, design, bounded tasks and convergence |
| Data processing | pandas, NumPy and SciPy sparse matrices | Inspectable tables and sparse interactions |
| Ranking | scikit-learn representations/cosine utilities plus small typed rankers | Understand the score rather than hide it in a large framework |
| API/contracts | FastAPI and Pydantic | Reuse request/result validation |
| UI | Jinja2 templates with minimal JavaScript | Show lists, explanations and feedback without a second large stack |
| Persistence | SQLite with existing SQLAlchemy/Alembic pattern | Profiles, impressions, feedback and release metadata |
| CLI | Typer entry point `recommendation-playground` | Explicit data/train/eval/recovery steps |
| Evaluation | Per-user JSONL, aggregate JSON/Markdown, existing tracking adapter | Comparable, traceable experiments |
| Quality | pytest, Ruff and existing type-check convention | Numerical, boundary and integration checks |
| Packaging | Existing Docker/CI conventions | Reproduction and rollback |

A GPU, vector database, feature-store service and paid experiment platform are unnecessary at this scale. Keep only dependencies used by an accepted task.

### Terminal: inspect first

Run these yourself, in small groups supplied by the agent:

```bash
git --version
python3 --version
uv --version
specify version
specify init --help
```

If your earlier Spec Kit has a different version command, use its documented help rather than upgrading automatically. Record the invocation that actually works. For a missing installation, select a concrete official release with the agent and pin it; do not copy a placeholder version into a terminal. Official installation and integration references are in section 24. [S2, S3]

### Terminal: create the new application directory

Only after checking that the directory does not already contain your work:

```bash
uv init --package --python 3.12 recommendation-playground
cd recommendation-playground
uv add fastapi 'uvicorn[standard]' pydantic jinja2 typer pandas numpy scipy scikit-learn sqlalchemy alembic
uv add --dev pytest httpx ruff mypy
uv sync --locked
```

The agent checks the generated module name `recommendation_playground`, build settings and CLI entry point. Adapt the sequence if an existing repository already supplies the shell; do not initialize over it. Inspect the dependency diff and commit the resolved lockfile. Use the inherited type-check approach if it already differs from mypy. Check `uv init --help` against your installed version; application packaging defaults have evolved, and the explicit packaged layout here supports the CLI entry point. [S7]

Initialize Spec Kit in the project using the installed version's supported command and your actual integration key. Current documentation supports `specify init <project> --integration <key>`; for an existing directory inspect `specify init --help` and the official adoption path before running initialization. Avoid overwrite flags as a routine shortcut. [S2, S3]

### Proposed repository layout

```text
AGENTS.md
pyproject.toml
uv.lock
.specify/
specs/<feature>/
src/recommendation_playground/
  contracts.py
  data/
  ranking/
  evaluation/
  events/
  serving/
  api/
  cli.py
tests/unit/
tests/integration/
tests/fixtures/
configs/
data/raw/                 # ignored dataset bytes; retain acquisition manifest
data/processed/           # ignored generated data
artifacts/                # versioned by manifests, not ad-hoc overwrites
evals/development/
evals/final_manifest.json
experiments/<run-id>/
docs/
decisions/
learning/
```

Keep raw dataset bytes, local profiles and generated matrices out of Git by default. Track source notices, checksums, acquisition steps, configs and small hand-authored fixtures. Do not copy large artifacts just to make a repository look complete.

## 5. Your learning contract and records

For each significant feature the agent must:

1. Explain the user outcome, concept and connection to earlier work.
2. Ask one concrete prediction, with enough context for you to reason.
3. Write only the agreed implementation or inspection aid.
4. Give one command or a small related group, clearly labelled terminal or agent chat.
5. Explain key arguments, expected output and failure signs before you run it.
6. Wait for your actual result; do not infer that a command succeeded.
7. Help inspect rows, scores, metrics, events or traces; ask you to interpret first.
8. Change one variable when useful, then repeat the experiment.
9. Record your explanation, evidence, remaining gap and next task.

No prediction quiz is needed for every directory command. Concentrate on eligibility, time boundaries, ranking, metrics, fallback, events and release behavior. If you cannot explain a result, reduce the example and repeat before moving on.

Maintain these records using existing files where possible:

| Record | Minimum contents |
| --- | --- |
| `learning/session-log.md` | Last reviewed commit, prediction, command, actual result, explanation and next task |
| `learning/skills.csv` | Concept, guided/independent status, evidence, gap and revisit exercise |
| `decisions/*.md` | Choice, alternatives, actual evidence, limitation and revisit condition |
| `docs/data-dictionary.md` | Fields, units, timestamps, source and availability assumptions |
| `docs/evaluation-protocol.md` | Frozen splits, candidates, relevance, metric math, slices and selection rule |
| `docs/runbook.md` | Setup, train, serve, diagnose, promote, restore and delete-profile procedures |
| `docs/content-notes.md` | A real observation, supporting artifact and limitation for later teaching |

Do not mark a skill learned because code runs. Progress from explaining with help to predicting, diagnosing and adapting independently.

## 6. Spec Kit workflow: exact responsibilities and prompts

Spec Kit steps run in your coding agent's chat, not the terminal. The examples below use Codex skills spelling, such as `$speckit-specify`. Current Copilot skills use `/speckit-specify`; other installed modes may use `/speckit.specify`. Use the spelling your pinned integration actually exposes. Invoke one step, inspect its output, and only then continue. [S3]

The intended sequence is constitution → specify → clarify → plan → checklist → tasks → analyze → one bounded implementation task → convergence. A requirements checklist checks specification quality; it does not certify working software. Verify the active feature before each milestone. In current Spec Kit, changing the Git branch alone does not select the active feature; inspect `.specify/feature.json` or the supported override for your version. [S2]

### Agent chat: constitution

```text
$speckit-constitution
We are building Recommendation Playground as a cumulative learning project.
The agent writes code and documentation; I execute important commands and make
decisions. Follow understand → predict → execute → inspect → explain and wait
for my output. Use project names. Work on one approved task at a time.
Protect temporal splits and final labels. Never fit using future interactions.
All rankers share eligibility, exclusion and deterministic tie rules. Trace real
scoring inputs and fallback. No fabricated causal explanations or business gains.
Feedback is linked to actual exposure and deduplicated transactionally. Synthetic
events remain separate. Keep source notices, versions and reproducible run records.
Use deterministic baselines before complexity and release by measured slices.
```

### Agent chat: first feature specification

```text
$speckit-specify
Establish a local movie recommendation service and reproducible offline protocol.
Recommend up to ten eligible unseen movies for a historical demo profile at a
fixed cutoff. Start with popularity and deterministic explanations. Unknown users
receive an explicit non-personalized fallback. Keep local interactive profiles
separate from historical evaluation. Return snapshot/model/version information,
reason codes and exclusions. Validate k, IDs and time/snapshot compatibility.
Use MovieLens only under its source conditions. Define global chronological
train/development/final windows, candidate availability assumptions and leakage
invariants before training. Include empty catalogues and fewer than k candidates.
The learner runs a tiny fixture and predicts rankings before the full dataset.
Do not implement content, collaborative ranking or event ingestion in this task.
```

### Agent chat: clarify and plan

```text
$speckit-clarify
Resolve cutoff inclusivity, seen-item meaning, candidate catalogue construction,
unknown-user behavior, tie-breaking, fallback reasons, invalid as_of requests,
local profile isolation, relevance denominators and final-label access.
```

```text
$speckit-plan
Use the inspected Python/uv, FastAPI/Pydantic, SQLite and small template UI stack.
Separate immutable raw data, train-only fitting, candidate policy, rankers,
explanation generation, evaluation and events. All rankers obey one contract.
Implement popularity first, then genre-content and sparse item-item CF.
Use global frozen cutoffs and a separate final evaluation runner. Produce typed
interfaces, schema, failure behavior, artifact manifests and meaningful checks.
Use the guide's temporal protocol unless I approve a recorded revision.
```

Then invoke `$speckit-checklist`, `$speckit-tasks` and `$speckit-analyze` separately. Review ambiguities and resolve blocking inconsistencies. Require each task to name requirement IDs, owned files, inputs/outputs, checks and one learning pause.

### One implementation task contract

```text
Task: EST-eligibility-boundary
Outcome: each request ranks only the allowed catalogue minus pre-cutoff seen items.
Read: approved spec, contracts, split manifest, data dictionary, tiny fixture.
Own: candidate policy module and its boundary tests; no scoring or final labels.
Rules: do not alter cutoffs, relevance threshold, final labels or release gates.
Checks: exact-cutoff event, post-cutoff event, unknown user, empty set, duplicate ID.
Learning pause: ask me which fixture IDs survive before I execute the check.
Deliver: small diff, explanation of behavior and one command for me to run.
Stop: after this task; wait for my result and review.
```

Use `$speckit-implement` scoped to this task if your integration honors that scope. Otherwise use an ordinary bounded coding instruction; do not authorize the entire tasks file. End each milestone with `$speckit-converge`, actual verification and your explanation. If the pinned version lacks a step, explicitly map its purpose to a documented/manual review without silently upgrading.

Repeat the cycle for Personalize, Measure, and Observe and Release. Specify the later feature when its interfaces and open questions are concrete; do not generate every downstream task on the first day.

## 7. Dataset acquisition, inspection and source boundaries

Use the official `ml-latest-small` download and its bundled README. It supplies movie metadata and timestamped ratings; the currently documented snapshot contains about 100,000 ratings. It is a development dataset that can change, so preserve the exact archive and SHA-256 for your local comparison. Its terms require attribution and restrict commercial/revenue-bearing use without permission. Retain the source conditions and cite the dataset as requested when publishing. [S1]

The implementation agent prepares an acquisition command/script for you to run. It must download the official HTTPS archive, fail on HTTP errors, save bytes before extraction, compute a checksum, retain the README and check expected CSV headers. Do not make an invented hash an acceptance requirement: the first verified acquisition establishes the pinned hash. Future runs verify that hash and report a mismatch rather than silently updating.

Inspect in this order:

1. File names, headers, row counts, duplicate keys and nulls.
2. `ratings.csv`: anonymized user ID, movie ID, rating, timestamp.
3. `movies.csv`: movie ID, title and genres; split genre strings deliberately.
4. UTC timestamp conversion, minimum/maximum and tied timestamps.
5. Rating distribution, user/item activity distribution and matrix sparsity.
6. Referential integrity between interactions and movie records.
7. Difference between a rating time, film release year and catalogue availability.

Use ratings and genre metadata for the core project. Keep tags and external IDs out of features initially; this avoids a second content-acquisition task and time-varying tag leakage. Do not fetch posters or plots from external services. Retrospective genre metadata is an explicit approximation, not evidence that you reconstructed the historic catalogue perfectly.

`data/manifest.json` must record source URL, acquisition time, archive/CSV hashes, README location, actual row counts, parsing version, schema, UTC policy, permitted-use notes and split-manifest hash. An item-ID row index is not the item ID: persist both mapping directions with every fitted artifact. Reject duplicate or conflicting source keys during the audit until a recorded deduplication policy is approved; do not let duplicate ratings silently increase support counts.

### Tiny fixture before the real dataset

Have the agent author an independently understandable fixture of about six users, eight movies and 20–30 interactions. Include a timestamp exactly at a cutoff, a future interaction, a low rating, a cold user, tied scores, an unrated metadata-only movie and an empty-result case. These are synthetic correctness fixtures and must never inflate real evaluation counts.

You identify the expected eligible set, seen exclusions and popularity order before running it. Keep expected results written from your reasoning; do not copy them from the implementation output.

**Gate:** you can trace one source row to a normalized record, explain sparsity and say why an unobserved rating does not mean dislike.

## 8. Temporal protocol: prevent a misleading experiment

Write and approve `docs/evaluation-protocol.md` before implementing rankers. A random interaction split may let training observe information recorded after a supposed historical recommendation. We use a global chronological simulation with frozen origins.

### Choose and freeze the boundaries

1. Sort the complete rating timestamp values in UTC for a structural audit only. Choose approximately the 70th and 85th percentile timestamps as proposed origins `T_dev` and `T_final`. Record actual integer seconds and UTC strings. Split tied timestamps together using the rules below; do not force exact percentages by breaking ties.
2. The development fit uses ratings with `timestamp <= T_dev`. Development labels are ratings with `T_dev < timestamp <= T_final`.
3. After choosing all algorithms, settings and gates on development, refit those frozen configurations using ratings with `timestamp <= T_final`. Final labels are ratings with `timestamp > T_final` through the snapshot's recorded end.
4. There is one static recommendation origin per phase. No held-out interaction updates a profile or model during that phase. This simulates one batch list, not an adaptive session or next-click predictor.
5. Store row assignments, cutoff policy and hashes in a split manifest. The final window is unavailable to ranker development. A restricted structural report may show counts and integrity results, but not final titles per user, scores or quality metrics before freeze.

If an early structural audit shows unusably small warm/cold slices, revise cutoffs once before modelling, record why and freeze again. Never move boundaries because a model's measured score is disappointing. Do not assume all users are warm simply because their complete dataset history is large.

### Information available at an origin

For phase origin `T`, every fitted count, popularity feature, profile, co-like matrix, similarity/pruning decision and learned transform uses only interactions at or before `T`. Metadata features are fit on the phase catalogue only. A final refit is allowed to use the earlier development window, because it precedes `T_final`; it cannot use the final labels.

The default historical catalogue `C_T` contains movies with at least one rating at or before `T`. This is a conservative first-observed proxy, not a complete historical availability log. Compute it from the fitting rows. A first rating in the held-out window must not retroactively admit an item at the origin.

Use the movie genre/title metadata for `C_T`, with the stated retrospective-metadata assumption. Ignore tags. Do not infer streaming rights or availability from release year. A future metadata-only movie remains outside the main historic candidate set even if it appears in `movies.csv`.

### Eligibility and labels per user

- `S_u(T)` is every item the user rated at/before `T`, including low ratings. These are treated as already seen.
- Main candidate set `E_u(T) = C_T minus S_u(T)`. Use the same set for all three rankers. No future dislikes, ratings or identities may change this set.
- Relevant held-out targets `R_u` are distinct items rated at least 4.0 in the phase label window, intersected with `E_u(T)`. The relevance threshold is fixed before tuning.
- A missing future rating is unobserved; the offline evaluator uses it as zero observed relevance for metric calculation, without claiming it is a true dislike.
- Users with `|R_u| > 0` enter macro Recall/nDCG. Users with zero eligible positive targets are reported separately, not silently dropped from all product/coverage reporting.
- Report all held-out positive targets, eligible targets and the proportion excluded because the item was not yet in `C_T` or was already seen. This exposes what the benchmark cannot measure.

### Cold-start slices and honest comparisons

Define slices from pre-origin history only: unknown/no ratings; low history of one to four ratings; established history of at least five ratings. Also report the number of positive history items, because content/CF may have zero seeds even for a rated user.

Cold-item targets absent from `C_T` are a separate limitation count and dedicated correctness/serving exercise, not secretly removed to make the overall system look stronger. Add explicit metadata-only item fixtures later; the genre method can score them in a separately labelled serving catalogue while CF needs fallback. Do not mix that scenario into the main all-method candidate universe.

For a no-history user, the standard offline comparison uses no seed choices or future genres. All methods fall back to popularity. A live onboarding exercise can use explicitly selected genres/seed movies, but is a separate scenario and cannot borrow held-out likes as onboarding answers.

**Learning experiment:** predict the effect of one post-origin positive rating on training popularity, the candidate set and the user's history. Append it to a quarantined fixture and rerun fitting. None of those pre-origin artifacts should change. The label/structural report may change. Explain that distinction before proceeding.

## 9. Recommendation contract, API and user flow

### Required typed contracts

| Contract | Required fields and rules |
| --- | --- |
| `DatasetManifest` | Source/version/hash, schema, UTC policy, parsing/split versions and actual sizes |
| `Snapshot` | ID, cutoff, catalogue/feature/mapping hashes, fit maximum timestamp and profile source |
| `RecommendationRequest` | Profile namespace/ID, snapshot/release ID, `as_of`, `k`, permitted method and filters |
| `RecommendationItem` | Movie ID/title, rank, method-specific score, explanation code/facts and fallback status |
| `RecommendationResult` | Request ID, snapshot/release/model/config versions, eligible/excluded counts, ordered items, partial/fallback reasons and timing |
| `Impression` | Request/profile/session identity, exact ordered items/ranks/reasons, model/snapshot/config and generation/render times |
| `FeedbackEvent` | Stable event ID, impression/item, type, event/receipt time, source, optional explicit rating and deduplication outcome |
| `EvaluationRun` | Code/data/split/model/config/scorer IDs, candidate policy, origin, seeds, runtime, per-user results, slices and failures |

Proposed core service: `recommend(profile_id, snapshot_id, as_of, k=10, method=...)`. In historical mode, `as_of` must equal the selected snapshot cutoff. Reject arbitrary times with a clear error; do not accept a past timestamp while serving a model trained later. Arbitrary point-in-time reconstruction is outside this first release.

Interactive local profiles use a separately versioned demo catalogue/model bundle and current local history. Responses identify that mode. Their experimental feedback must never enter the historical benchmark silently. Namespaces prevent a local profile called `42` from becoming MovieLens user `42`.

### Ranking rules

- Validate integer `k` in 1–50; default 10. Reject invalid values rather than silently treating them as unlimited.
- Generate eligible IDs before ranking. Each method scores all eligible IDs at this scale; an approximate retrieval system is unnecessary.
- Exclude every already-seen item and live explicitly hidden item. Historical evaluation applies only the pre-origin seen set; live hides do not contaminate it.
- Apply any optional genre filter before scoring, with its behavior documented. The main benchmark uses no per-method filters.
- Return unique IDs, contiguous ranks, finite scores and at most `k` items. If fewer candidates exist, return fewer with an explicit reason. An empty catalogue is a valid empty response, not an exception loop.
- Sort scores descending, then numeric movie ID ascending. Fallback items follow explicitly scored items and use the same deterministic tie policy.
- Scores from different methods are not on a common probability scale. Label them as internal ranking scores; do not average them without a separate justified experiment.
- Unknown users and users with no positive profile use the documented fallback. Do not silently fabricate preferences.

### API/UI to implement later

| Route | Behavior |
| --- | --- |
| `GET /health` | Process status, active release and compatible artifact state |
| `POST /recommendations` | Validate profile/mode/snapshot and return list with request identity |
| `GET /recommendations/{request_id}` | Retrieve the same immutable result for the owning local session |
| `POST /impressions` | Acknowledge the actual rendered list with a stable impression ID |
| `POST /feedback` | Validate, link and deduplicate a click/hide/rating |
| `GET /profiles/me/history` | Inspect only the current local profile's data |
| `DELETE /profiles/me` | Delete local history and invalidate derived profile/cache state under the documented policy |
| `GET /experiments/{run_id}` | Local learning dashboard for metrics, slices and version metadata |

Use a server-issued local session/profile token for live records. A public production authentication system is not part of the local release; a user-supplied arbitrary ID must not grant access to another local profile. A historical demo-user selector exposes only the source's anonymized demonstration data and is visibly separate.

UI flow: choose mode/profile → view current method and snapshot → request a list → inspect a reason → render acknowledgment → optional feedback → request a new list. Distinguish “generated” from “rendered.” Keep detailed candidate traces in a local inspection view rather than forcing implementation details into the ordinary user flow.

## 10. Establish: a popularity baseline you can explain

Implement eligibility and a train-only popularity scorer before personalization. For each movie, count positive fitting ratings of at least 4.0. Rank descending by this count, then movie ID ascending. Count only fitting rows; a mean star rating based on one person is not this baseline.

Explain a recommendation as “Popular in this training snapshot: N positive ratings,” with the actual snapshot/count. Do not describe historical popularity as “trending now.” No-history users receive this list after the common exclusions.

### Required sequence

1. You predict the popularity order and excluded IDs in the tiny fixture.
2. The agent implements candidate policy and baseline, including stable ID mappings.
3. You run the targeted checks and inspect the full score table for the fixture.
4. You run the real-data structural audit and baseline fit.
5. You inspect at least five profiles spanning unknown, low-history and established users.
6. You execute the first development evaluation and inspect per-user results before the average.

**Controlled experiment:** temporarily compare positive-rating count with all-rating count on development only. Predict which titles may move and why; hold candidates and exclusions fixed. Record whether the score represents exposure volume or expressed positive ratings. Keep positive-count popularity as the declared baseline unless you approve a recorded change before final freeze.

**Gate:** zero contract violations, no post-cutoff fitting input, deterministic fallback and one trace you can reconstruct from raw fitting rows. Create a baseline result bundle even if metrics are low.

## 11. Personalize: genre-content ranking

Represent each movie using its known genres as a multi-hot vector. Treat `(no genres listed)` as missing metadata rather than a meaningful taste category. Freeze the feature vocabulary from the fitting catalogue and document handling of unknown genres. scikit-learn supplies multi-label encoding and cosine utilities; inspect their input/output shapes rather than treating a matrix as a black box. [S4]

Build a user profile by averaging the genre vectors of their pre-origin positive ratings. Normalize deliberately and persist the chosen formula. Score a candidate by cosine similarity to that profile. A user's low ratings still exclude those movies, but do not create positive taste features. Explicit negative preference modelling is an extension, not an unnoticed change.

If the profile is empty/zero, use popularity. For positive-similarity candidates, sort by similarity then ID. For candidates with zero similarity, append popularity-ordered candidates to fill the remaining slots. The score response must distinguish primary content scores from fallback entries; a fallback item's popularity value must not masquerade as cosine similarity.

Deterministic explanation: identify actual overlapping genre features, such as “Shares Science Fiction with movies you rated positively.” Include the contributing seed IDs in the trace. Shared genre is a descriptive reason from this model, not proof the user will enjoy it. Do not invent a plot, director or mood absent from the data.

### Learning steps

1. Inspect three movie vectors and one user profile. Predict their strongest shared feature.
2. Calculate cosine for a small two-feature example with the agent explaining the math after your attempt.
3. Run a fixture ranking, inspect feature/profile dimensions and explain one tie.
4. Run development evaluation with identical candidates and relevance labels as popularity.
5. Remove exactly one positive seed from a development profile; predict the effect, rerun and inspect which scores moved.
6. Execute a metadata-only new-item fixture in a separate serving scenario. Explain why content can score it while collaborative evidence is absent.

**Gate:** profile features use only pre-origin positive history; no final tags/ratings enter fitting; explanations match contributing features; zero-profile fallback is explicit. State why genre-only content is a limited but inspectable baseline.

## 12. Personalize: item-item collaborative filtering

Collaborative filtering uses patterns in users' interactions, rather than item genres. The required method is a small, transparent item-item model, not a neural architecture.

Build a sparse user-by-item binary matrix `B` from positive fitting ratings. An entry is 1 for a positive observation; zero means no positive observation in the fitting data, not a confirmed dislike. Preserve user/item ID mappings and set self-similarity to zero.

For items `i` and `j`, let `c_ij` be the count of fitting users positive on both, and `n_i`, `n_j` their positive-user counts. Start with cosine `c_ij / sqrt(n_i * n_j)` where denominators are nonzero. Multiply that cosine by the shrinkage factor `c_ij / (c_ij + alpha)` and require a minimum support. Proposed development defaults: `alpha=10`, minimum support 2 and at most 50 retained neighbors per item. These are local learning settings, not universal best values.

Score a candidate by the sum of retained similarities to the user's positive seed items. Keep pruning direction/aggregation explicit and deterministic. Normalize only if you choose and document that alternative before tuning; do not call the raw sum a predicted star rating. If no positive collaborative score is available, fill with the common popularity fallback after exclusions. Explain zero-history, zero-positive and disconnected-user fallback separately in the trace.

Avoid building an unbounded dense all-item matrix. Use sparse multiplication and bounded per-row neighbors; measure actual memory at this dataset size. Zero-count items and missing vectors must be ordinary paths, not division-by-zero errors. Save matrix orientation, IDs, neighbor settings and dataset/fit cutoff with the artifact.

Deterministic explanation: “Recommended using item-item similarity to movies you rated positively,” with actual contributing seed IDs and similarities in the inspection view. Do not say “people like you watched this” when the dataset records ratings and you have not defined or measured similar people.

### Learning steps

1. Draw a small user-item matrix, identify a co-liked pair and predict its similarity relative to a one-user pair.
2. Run a fixture with exact known support counts; inspect the sparse matrix and saved mappings.
3. Increase only shrinkage on development, predict which low-support pairs weaken, and inspect neighbors before overall metrics.
4. Compare support thresholds 2 and 5 while keeping all other settings fixed. Record fallback frequency and slice changes.
5. Run all three methods for the same five development users and inspect at least five disagreements.
6. Trigger a deliberately mismatched mapping in a test artifact. Predict how incorrect titles could appear and verify that manifest validation blocks serving.

**Gate:** you can explain content versus collaborative similarity, unknown versus negative observations, support/shrinkage, mapping identity and why this method may fail for sparse users/items. A collaborative method is complete even if popularity wins.

## 13. Measure: the exact offline comparison

### Primary metrics

Use binary relevance from section 8 and `k=10` for the main comparison. For each evaluable user, compute:

- **Recall@10:** number of relevant eligible targets in the top ten divided by `|R_u|`.
- **nDCG@10:** sum `1/log2(rank+1)` at relevant returned positions, divided by the ideal sum for `min(10, |R_u|)` relevant items at the top.
- **Catalogue coverage@10:** number of distinct movies recommended across a declared evaluation-user population, divided by `|C_T|`.

Calculate macro Recall/nDCG across users with at least one eligible positive target, giving each such user equal weight. Report their count and the zero-target count. Compute coverage over all users with any label-window activity, including zero-target users; explicitly label this different denominator. Also report coverage for the evaluable cohort so comparisons can be inspected consistently.

Additional diagnostics: candidate-set sizes, fraction of lists using fallback, list length, seen/duplicate/ineligible violation counts, pre-origin popularity distribution of recommended items, fit time, artifact size and serving latency. Report coverage as a catalogue measure; it is not evidence of demographic fairness or user satisfaction.

### Understand the metric on a small example

Suppose a user has three relevant eligible targets, and two appear at ranks 1 and 3 in a five-item list. Recall@5 is `2/3`. DCG is `1 + 1/log2(4) = 1.5`. Ideal DCG is `1 + 1/log2(3) + 1/log2(4)`, about `2.131`; nDCG@5 is about `0.704`. You calculate the expected result before running the scorer fixture.

Implement the metric from final ordered IDs so the serving tie-break is honored. Compare tiny non-tied fixtures against scikit-learn `ndcg_score`. Its default tie averaging is different from a deterministic served ordering, so do not feed tied raw scores and expect identical semantics. For a cross-check, encode the actual order with unique descending position scores; keep labels and candidate universe aligned. [S5]

### Fairness of the experiment

Every method uses the same snapshot, users, eligible IDs, unseen policy, relevance threshold, `k`, labels and metric implementation. Score all eligible movies at this scale. Do not compare one method on 100 sampled negatives with another on the full catalogue. The list may have fewer than ten entries only when the candidate set does; never expand it using future items.

Keep popularity as the declared reference. Limit development tuning to a predeclared small table: two content-profile choices at most if needed, and a few CF support/shrinkage/neighbor settings. Log every tried configuration. No automatic hyperparameter search on final labels.

Use an earlier chronological subwindow inside the development-fitting period for a stability check after the first working comparison. Fit its own counts, catalogue and profiles from that earlier origin. Never apply the final fitted model to an earlier origin. This check may expose sensitivity; do not average incomparable candidate populations without showing their origins separately.

### Required slice report

| Slice | Definition from information available at origin | What to inspect |
| --- | --- | --- |
| No history | Zero fitting ratings | Explicit popularity fallback and eligible positive target count |
| Low history | One to four fitting ratings | Sparse profile failures and gain/loss versus popularity |
| Established | At least five fitting ratings | Personalization benefit and popularity concentration |
| No positive seeds | No fitting ratings >=4.0 | Fallback despite having seen items |
| Long-tail targets | Candidate items outside the top 20% by fitting positive count; deterministic ID ties | Recall on these targets and eligible-target counts |
| Cold items | Held-out positive items absent from the phase catalogue | Target availability limitation and separate metadata-only correctness case |

Slice definitions can overlap; label that clearly. For long-tail recall, use relevant eligible long-tail targets in the denominator and report users with such targets. Never compute an empty slice as zero accuracy. Return `not measurable` with its count. A small cold cohort supports a limitation statement, not a strong broad claim.

### Final experiment and uncertainty

Freeze the split, candidate policy, relevance, three configurations, diversity setting if retained, scorers and release decision rule. Refit each frozen configuration on data at/before `T_final`, then evaluate once against the final window. Save all three results even if your preferred method loses. If a software defect invalidates results, record that run as invalid, fix the shared implementation and rerun all affected methods; do not quietly tune on the revealed final results.

Use paired per-user differences on the common evaluable cohort. A proposed 1,000-resample user bootstrap can summarize variation in mean differences; record its seed and that it does not remove selection/exposure bias or guarantee future performance. Deterministic rankers need not be rerun hundreds of times as if they were stochastic agents. Separate reproducibility checks from uncertainty estimation.

Predeclare an educational selection rule on development: prefer a personalized model only if overall nDCG@10 exceeds popularity, Recall@10 does not regress by more than 0.01 absolute, and low-history nDCG does not regress by more than 0.02 absolute when that slice has at least 20 evaluable users. Treat smaller slices as inconclusive and retain the safer fallback for them. These are proposed tolerance choices; you approve or revise them before final exposure. If no candidate qualifies, release popularity and explain the limitations of the others.

Keep numerical estimates, paired differences, uncertainty and sample sizes visible even when a rule passes. A mechanical threshold is a release aid, not a claim of scientific certainty.

### Result bundle

Each run includes `manifest.json`, `metrics.json`, `per-user.jsonl`, `slice-metrics.json`, `violations.json`, resource measurements, inspected disagreements and a Markdown decision report. Record code SHA, data/split/feature/mapping/model/config/scorer hashes and execution environment. Aggregate metrics alone cannot explain a ranking failure.

## 14. Controlled transfer: coverage under a relevance floor

After the three-method development comparison, change the objective:

> Increase catalogue coverage while keeping development nDCG@10 at least 95% of the chosen method's value, with the same candidate and exclusion rules.

You state the expected trade-off before the agent designs the reranker. Implement one bounded diversity method, such as greedy reranking using genre dissimilarity, over the chosen method's top 100 candidates. Normalize the base relevance scores inside this experiment, document the formula, and make ties deterministic. Do not silently apply it to every baseline.

Try a small predeclared weight set on development only. Compare the chosen base method with its reranked variant; show both relevance and coverage rather than reporting only the improved metric. Inspect the effect of a top-100 pool limit on reachable coverage. A dissimilar item is not necessarily useful novelty, and genre diversity is not demographic fairness.

**Learning loop:** predict which of ten recommendations will move; run one weight; inspect exact movements and exclusions; explain the result; change only the weight and repeat. Freeze one setting or reject the feature before the final experiment. If retained, it is one explicitly named additional final variant, not a redefinition of the original three rankers.

**Transfer gate:** you can define the objective, relevance floor and acceptance cases without asking the agent to invent them first. Include “no candidate”, “all same genre” and “reranking cannot recover a target outside its pool.”

## 15. Observe: impressions, clicks, hides and ratings

The historical source contains explicit ratings, not impression/click logs for our UI. Build your own feedback plumbing to learn what exposure means. Synthetic events test the system; they do not show real engagement, click-through uplift or user satisfaction.

### Event lifecycle and meanings

1. The server creates an immutable recommendation result with request ID, ordered IDs/ranks, reasons, profile and versions.
2. The browser renders the list and sends a stable impression acknowledgment tied to that result. The server validates that it matches the generated payload and owner. Mark acknowledgement-based exposure honestly; rendering does not prove the person noticed every item.
3. A click/hide/rating references the valid impression and an item actually present in it. Client-supplied rank/model fields are not authoritative; reconstruct them from the immutable impression.
4. The server transactionally stores the event using a unique event ID. Same ID and same canonical payload is an idempotent success; same ID with a different payload is a conflict.
5. An explicit rating has validated scale and its own meaning. A click is not a positive rating, and no click is not a negative rating. A hide suppresses the item in subsequent live requests according to the product contract.

Store both event time and server receipt time in UTC. Validate malformed/far-future values and document the allowed client clock tolerance. Do not trust event time to establish causal ordering of receipt. Initial behavior for click-before-impression is a clear retriable missing-reference error; retry after the acknowledgment with the same event ID. No silent orphan events.

Use source tags such as `historical_rating`, `synthetic_fixture` and `local_demo`. Keep them separate in queries, reports and training jobs. Raw event rows and derived current preference state are distinct. Repeated deliveries of the same ID count once; two genuinely distinct clicks may have different IDs. A repeated rating updates the explicit local preference under a documented event/receipt ordering rule, preserving its event audit.

### What you personally execute

- Request a list, render it, then click one item; query the joined request/impression/event rows.
- Predict the result of replaying 100 recorded event payloads with unchanged IDs; run the replay and verify unchanged unique-event counts.
- Change the payload under an existing ID; verify conflict rather than overwrite.
- Submit a click for an item absent from the list or another local profile; verify rejection.
- Interrupt between storing the recommendation and acknowledgment; verify no displayed impression is inferred from generation alone.
- Hide a movie, request again and inspect eligibility/cache behavior.
- Delete a local profile; verify history, cached recommendations and derived state are cleared under the agreed retention policy. Keep only non-identifying operational aggregates if explicitly documented.

Use a database unique constraint and transaction as the authority for deduplication, not just a pre-insert lookup vulnerable to concurrent requests. Force two simultaneous inserts of the same event in a meaningful integration check.

### Feedback limitations

Users can rate only what they encountered or chose to seek out. Your ranker changes exposure, so subsequent clicks are not an unbiased comparison of all films. Position also affects observations. Log enough to reconstruct what was shown before interpreting feedback.

Do not train a click model from a handful of demo clicks or treat historical unrated items as known negatives. Do not claim causal uplift, unbiased off-policy estimates or a valid A/B test from these logs. A real online experiment needs a separately specified assignment unit, exposure counts, success/guardrail metrics, duration/sample-size reasoning and data-handling plan. Designing that plan is useful learning; running a statistically meaningful experiment is not required for this local project.

**Gate:** real local round trip, exact joins, 100-event replay, concurrent deduplication, invalid-reference rejection and profile isolation. State what can and cannot be concluded from the recorded events.

## 16. Tracing, budgets and failure diagnosis

Trace request → profile/snapshot resolution → eligibility/exclusions → representation → candidate scores → fallback/reranking → validation → response → impression → feedback. Record timings and request/release/snapshot IDs. Keep IDs and score contributions inspectable in local diagnostics; ordinary users receive concise reasons and controls.

For inspected requests retain the input profile version, candidate count, exclusion reason counts, top contributions and final order. Full per-item score traces can be opt-in for this small application. Avoid retaining unnecessary local-user details in general logs. Log a hash/version when a full object is not needed.

Proposed local engineering budgets, to measure on your hardware: at most 50 returned items, at most 100 candidates for the optional reranker, sparse CF with at most 50 neighbors/item by default, and a warm `k=10` API p95 under 500 ms. Record hardware and actual catalogue size. Measure cold loading separately. Revise an infeasible target before release and record why; do not label an unmeasured target an achieved SLA.

Measure warm API latency over a saved mix of 100 local requests spanning the history slices, after a declared warmup. State concurrency, included stages and whether database/impression acknowledgment is inside the timing. Keep training/evaluation throughput separate from interactive latency. A laptop test does not establish production scalability.

### Required failure drills

| Drill | Your prediction before execution | Evidence to inspect |
| --- | --- | --- |
| Add a future positive rating to fitting input | Fitting rejects/filters it; pre-origin artifacts stay unchanged | Boundary check and artifact inputs/hash |
| Deliberately fit popularity on all rows in a quarantined experiment | Leakage check fails even if metrics improve | Invalid-run report and corrected comparison |
| Use all low ratings as positive seeds accidentally | Content profile becomes incorrect; fixture detects it | Profile contributions and expected fixture |
| Return a seen/duplicate item | Result contract rejects the list | Validation error and excluded IDs |
| Permute movie mapping but keep matrix bytes | Bundle compatibility check blocks loading | Mapping hash mismatch |
| Missing/corrupt model file | No partial bundle serves; use a compatible declared baseline or fail clearly | Load validation and fallback/release record |
| Old model with new feature vocabulary | Compatibility check rejects it | Schema/feature/model version mismatch |
| Replay feedback concurrently | One unique stored event | Transaction result and row count |
| Delayed click references a retired release | Resolve immutable impression, not today's model | Stored rank/version and joined event |
| Crash during promotion | Active pointer refers to one complete valid release | Restart status and active manifest |
| Hide item with a cached list | New request respects new profile state | Cache key/version and exclusions |
| Request another local profile's history | Ownership check rejects it | Boundary response without foreign data |

Use hand-authored fixtures and quarantined artifacts for deliberate contamination. Never overwrite the trusted source or final labels to stage a failure. Ask for your hypothesis before the agent diagnoses the fault. Explain the cause and rerun the relevant check; a patched stack trace alone is not the learning outcome.

## 17. Proposed CLI and verification commands

**These application commands do not exist just because this guide lists them.** They are the interface the agent must implement incrementally. It must first provide `--help`, a smoke invocation and an exact expected output description for the completed command. Do not paste the whole block as a first-session script.

### Data and protocol

```bash
uv run recommendation-playground doctor
uv run recommendation-playground data acquire --source movielens-small
uv run recommendation-playground data audit --manifest data/manifest.json
uv run recommendation-playground split create --config configs/split.yaml
uv run recommendation-playground split verify --manifest data/split-manifest.json
```

`doctor` checks installed/runtime versions, schema, data/artifact compatibility and active release; it does not silently install or retrain. Acquisition prints actual hashes and source notice locations. Split creation requires concrete reviewed cutoffs in the config and refuses to overwrite a frozen split without a new ID. Verification reports window sizes, max fitting timestamps, target eligibility and slice counts; it must not reveal final quality to development.

### Fit, inspect and evaluate development

```bash
uv run recommendation-playground fit --phase development --method popularity --config configs/popularity.yaml
uv run recommendation-playground fit --phase development --method content --config configs/content.yaml
uv run recommendation-playground fit --phase development --method item-cf --config configs/item-cf.yaml
uv run recommendation-playground inspect --case low-history --phase development --k 10
uv run recommendation-playground evaluate --phase development --methods popularity,content,item-cf --k 10
```

`inspect --case` resolves a saved development case chosen and documented by the agent, prints its exact anonymized ID and snapshot, then shows history, candidate exclusions, score contributions and order. Cases include unknown, low-history, established, no-positive-seeds and metadata-only fixture scenarios. Commands save a new run/artifact ID and print its path. They do not overwrite previous runs or automatically promote.

### Freeze and final assessment

```bash
uv run recommendation-playground freeze --config configs/final.yaml
uv run recommendation-playground fit --phase final --frozen-config configs/final.yaml
uv run recommendation-playground evaluate --phase final --frozen-config configs/final.yaml
```

Freeze records the approved hashes, selected variants, metrics and decision rule. The final runner verifies them and refits/loads each final model with the `T_final` cutoff. It reports a mismatch instead of improvising. The learner executes final assessment after development decisions are recorded. Keep final result access outside ordinary coding-agent context until freeze; file names alone are not access controls. For a solo local workflow, use a separate evaluator-owned location/process or explicit context restrictions and review; state the actual protection used rather than claiming strong isolation you did not implement.

### Events and recovery

```bash
uv run recommendation-playground events replay --fixture tests/fixtures/feedback-replay.jsonl --twice
uv run recommendation-playground events audit --source synthetic_fixture
uv run recommendation-playground release verify --candidate artifacts/candidate/release.json
uv run recommendation-playground release promote --candidate artifacts/candidate/release.json
uv run recommendation-playground release rollback --previous
```

Promotion happens only after the candidate manifest and local result report are concrete and reviewed by you. `--previous` resolves and prints a recorded compatible release, not any arbitrarily old file. It rolls back model/config/feature/mapping/explanation bundle together; it does not erase feedback. Event audit prints unique/duplicate/conflict/orphan counts by source and resolves impression versions.

### Code checks and local serving

After the agent implements the named directories and app object:

```bash
uv run ruff check .
uv run mypy src
uv run pytest tests/unit tests/integration
uv run uvicorn recommendation_playground.api.main:app --host 127.0.0.1 --port 8003
```

Port 8003 is a proposed local convention; change it if occupied. Bind to localhost for the learning release. The agent must explain a failure before giving you repeated broad command sequences. Run focused meaningful checks during tasks, then the full declared gate at milestone/release time. No new tests are needed for a purely editorial note change.

### Meaningful verification minimum

1. Numerical fixtures for popularity, content vectors/cosine, CF support/shrinkage and Recall/nDCG.
2. Time-boundary, target-eligibility, no-future-feature and ID-mapping checks.
3. Shared contract checks for every ranker: exclusion, uniqueness, finite scores, tie order, small/empty catalogue and fallback.
4. Real data→fit→recommend→explain integration using a pinned development subset.
5. Real API→render acknowledgment→feedback join, ownership and transactional replay checks.
6. Bundle compatibility, interrupted promotion and rollback reproduction.

A test that repeats the implementation's formula without independent expected values is weak evidence. You supply/predict tiny expected examples; the agent writes the test code and cross-checks an independent library where appropriate.

## 18. Release, freshness and operational decisions

Build immutable artifact directories containing model/scoring state, feature vocabulary, ID mappings, fit cutoff, catalogue policy, configs, explanation version and hashes. Write to a temporary candidate location, validate fully and then atomically update a small active-release pointer. In-flight requests retain their resolved release identity. Cache keys include release, snapshot/profile version and applicable filters.

Freshness has several meanings: historical data origin, fitted model age, catalogue version and local profile/event state. Expose the relevant versions and avoid calling an old historical model “current.” A new explicit local rating can update that user's content/seed profile while collaborative item similarities stay fixed; document that distinction. A click alone does not retrain anything.

For this release, retraining is a deliberate command you execute, not an automatic feedback-triggered deployment. A stale/missing artifact yields a clear unavailable response or an explicitly compatible popularity fallback. Never bypass snapshot compatibility to return any list at all.

### CI and promotion gates

On code changes, run locked installation, lint/type checks, small deterministic fixtures and API/event integration tests. Run a fixed development smoke evaluation if a ranker/scorer/policy changes. Avoid repeatedly evaluating final labels in pull requests. Keep the frozen full comparison as a separate learner-executed release step.

Hard gates: zero seen/duplicate/ineligible outputs; no future fitting input; valid and compatible artifact bundle; exact event deduplication and ownership behavior; reproducible report provenance. Quality decisions follow the predeclared slice rule from section 13. A ranker cannot compensate for a failed hard gate by scoring well.

Use the existing container pattern to reproduce the local service and mount data/artifacts explicitly. Keep acquisition/training out of an unexpected startup side effect. Start from a clean environment, restore the recorded bundle, reproduce one fixed recommendation and execute rollback. A cloud deployment is optional here unless already required by your wider plan; the later deployment dashboard deepens that work.

Write `decisions/default-ranker.md`: intended users, candidate protocol, main/slice results and counts, resource findings, fallback, selected method and rejected alternatives. Keep examples where personalization fails. Describe offline ranking evidence precisely; do not claim reduced churn, increased engagement or business revenue from it.

## 19. Session-by-session progression

Plan approximately 28 sessions of two to three focused hours, about 56–84 hours. Use this as a pacing estimate, not a deadline. Split a session when a learning gap needs more work; combine routine setup if already familiar.

| Session | Work | Your learning evidence |
| --- | --- | --- |
| 1 | Handover and earlier-concept recall | Reuse/gap inventory and product explanation |
| 2 | Setup decisions, constitution and first spec | Working versions and approved boundaries |
| 3 | Clarify/plan/checklist/tasks/analyze | Requirement-to-check map and first scoped task |
| 4 | Dataset acquisition and audit | Actual hashes, schema and timestamp explanation |
| 5 | Tiny fixture and eligibility contract | Predicted IDs, seen/unknown/empty cases |
| 6 | Global split and availability policy | Frozen origins and leakage invariants |
| 7 | Popularity fit and deterministic explanation | Reconstructed count/order and inspected trace |
| 8 | First development evaluation | Hand-calculated Recall/nDCG and per-user report |
| 9 | Content spec, genre representation and profile | Feature vectors and predicted similarity |
| 10 | Content scorer, fallback and explanations | One-seed-change experiment |
| 11 | Content/popularity comparison | Same-candidate disagreements and slice findings |
| 12 | CF spec and sparse interaction matrix | Co-like counts, IDs and zero meaning |
| 13 | CF similarity/support/shrinkage | Predicted neighbor changes and checks |
| 14 | CF scorer and cold paths | Real trace and explicit fallback reasons |
| 15 | Three-method development comparison | Resource/quality report and five disagreements |
| 16 | Leakage and mapping failure drills | Invalid run diagnosis and corrected artifacts |
| 17 | Coverage objective and reranking spec | Your own relevance-floor acceptance cases |
| 18 | Controlled diversity experiment | Rank movements and keep/remove decision |
| 19 | Feedback specification and persistence | Exact impression/event contracts |
| 20 | UI acknowledgment and real local feedback | Joined exposure/click/rating evidence |
| 21 | Replay, concurrency, isolation and deletion | 100-event replay and boundary results |
| 22 | Full pipeline traces and latency | Reconstructed failure and measured local budget |
| 23 | Earlier-origin stability check and final freeze | Recorded configuration/selection decision |
| 24 | Final refit/evaluation and uncertainty | Results with origins, denominators and limitations |
| 25 | Bundle promotion, restart and rollback | Compatible atomic release demonstration |
| 26 | Clean reproduction and peer/local usability task | Observed handover gaps and corrections |
| 27 | Independent transfer and shared evaluator adapter | Ranking-specific results in common envelope |
| 28 | Interview, teaching artifact and next handoff | Evidence package and explicit remaining gaps |

The agent updates the session log; you confirm it reflects what you actually understood. No session counts as completed merely because generated code was committed.

## 20. Independent understanding and transfer checks

Answer before receiving the agent's explanation:

- Why does a low rating exclude an item without making it a positive content seed?
- What is the difference between a movie missing from the catalogue and an eligible movie with zero score?
- Which exact data can change a prediction made at `T_dev`?
- Why are two users with the same ratings count not necessarily equally easy to personalize?
- How can Recall increase while nDCG falls? Construct a short ranked list.
- Why does higher coverage not automatically imply a better experience?
- What does CF similarity measure, and why shrink a pair supported by one or two users?
- Why can a valid-looking explanation misrepresent the actual scorer?
- What changes after a click, a hide, a rating and a model promotion respectively?
- Why are equal candidate pools essential to comparing two rankers?
- What would additional evidence need to show before claiming online business impact?

For a new-item transfer, you specify five metadata-only movies with known/unknown genres and no interactions, define eligibility and fallback expectations, and predict the three methods' outputs. The agent implements the adapter/fixture after you state those requirements. Keep it separate from the historical benchmark and explain why.

For objective transfer, revisit section 14 without reading the agent's summary. State the relevance floor, coverage denominator, candidate-pool limitation and failure cases. You have learned the method when you can adapt the contract and interpret a trade-off, not only execute the original commands.

If a peer is available, ask them to create a local profile, inspect a reason and hide an item using only the runbook. Observe confusion rather than coaching through every step. With no peer, run a clean-environment self-test and label external usability untested. A small qualitative pilot is useful; it is not a causal engagement experiment.

### Carry evidence into the shared evaluation tooling

Adapt the existing evaluation runner to accept ranking runs without renaming nDCG as generic accuracy. Preserve per-user outputs, slice denominators, cutoffs and candidate-policy identity. Reuse the common run envelope; keep project-specific scorers distinct. Compare one documentation, extraction, research and ranking report to demonstrate that the shared infrastructure does not flatten different quality questions into one number.

Any reusable evaluation procedure or skill update should include data access restrictions and avoid changing labels/gates. The coding agent may implement a bounded adapter; you run and inspect it. Save the gap list for the later AI Quality and Deployment Dashboard.

## 21. Optional extensions, after the required gates

Do not let these displace temporal evaluation, cold-start behavior, feedback integrity or release verification.

| Extension | Prerequisite | Separate learning question |
| --- | --- | --- |
| Conversational preference input with LangChain | Core ranking is stable; schema and exclusions are authoritative | Can a model translate “short science-fiction movies” into only metadata fields we actually possess? Reject unsupported runtime constraints such as duration if duration is absent. Evaluate parsing separately from ranking. |
| A normal read-only recommendation tool/MCP adapter | Another real client needs the service | Is a protocol boundary useful here, or is a function/API enough? Preserve ownership and eligibility. |
| Matrix factorization | Three-baseline comparison is complete | Can a different collaborative representation help under the same temporal/candidate protocol? Treat missing observations deliberately. |
| Rating prediction | A separately specified numerical objective | Why does lower rating RMSE not necessarily improve top-ten discovery? |
| Online experiment design | Enough genuine traffic and an explicit hypothesis | Which observations would support a causal claim, and what guardrails are needed? |

If using conversational input, keep the numerical ranker deterministic and use typed validated preferences. The language model cannot invent metadata, override hidden/seen exclusions, inspect final labels or turn an internal ranking score into a confidence percentage. Multi-agent orchestration is not a core recommender requirement.

## 22. Interview, leadership and publishing evidence

The capability mapping follows the wider curriculum's earlier career research; it does not assert that any particular vacancy remains open today.

| Interview question | Concrete evidence | Capability |
| --- | --- | --- |
| “How do you evaluate a recommender?” | Temporal protocol, all-item candidates, Recall/nDCG and slice counts | Applied ML judgment |
| “How do you detect leakage?” | Post-origin mutation test and invalid popularity run | Data/evaluation reliability |
| “Content versus collaborative filtering?” | Same-user feature and neighbor traces | Representation and ranking understanding |
| “What happens for a new user or item?” | Separate fallback, onboarding and metadata-only cases | Product/ML boundary design |
| “How do you learn from clicks?” | Exposure-linked events, replay and bias explanation | Event-driven engineering and measurement |
| “Why not deploy the best overall model?” | Low-history comparison and recorded decision rule | Slice-aware ownership |
| “How do you operate a model safely?” | Compatible bundle, freshness, interruption and rollback | Serving/platform engineering |
| “How do you lead AI-assisted work?” | Bounded tasks, review findings and peer handover revision | Technical influence and delivery discipline |

After each milestone spend 30 minutes: ten explaining architecture, ten diagnosing a real failure and ten defending a decision. You answer first; the agent challenges the evidence and drafts notes. Do not claim recommendation production scale, people management or measured revenue that the local project has not demonstrated.

### Turn experiments into teaching

| Moment | Post/article idea | Demonstration |
| --- | --- | --- |
| Baseline | “Popularity is a baseline worth taking seriously” | Reconstruct one ranking and its limitations |
| Time split | “My recommender improved because I leaked the future” | Quarantined invalid result and boundary check |
| Personalization | “The same movie list should not fit every profile” | Content/CF differences and cold-user fallback |
| Objective change | “More variety at what relevance cost?” | Development coverage/relevance comparison with denominators |
| Feedback | “No click does not mean dislike” | Reconstruct exposure and replay an event |
| Release | “Why I kept the simpler recommender” or the actual opposite result | Slice-aware decision and rollback |

Capture short notes after each session: prediction, observed result, inspected artifact and limitation. Aim for one short post per milestone, one comparison article and a five-to-eight-minute screen recording at completion. The agent drafts; you verify and publish manually. Include source attribution, model/data/split identities and sample sizes. Keep synthetic cases clearly labelled and do not redistribute licensed data/metadata contrary to source conditions.

## 23. Completion checklist and copy-ready mentor prompt

### Completion evidence

- [ ] Product objective, catalogue boundary, data conditions and setup decisions are recorded.
- [ ] Actual prior repositories were inspected; reusable components were verified rather than assumed.
- [ ] Spec Kit constitution and per-feature spec/plan/tasks/checks agree with the implementation.
- [ ] You executed important commands and recorded predictions, results and explanations.
- [ ] Official data is pinned by hash; schema, timestamps and mappings are audited.
- [ ] Tiny independently reasoned fixtures precede full-data fitting.
- [ ] Global chronological origins, eligibility proxy and relevance definitions are frozen.
- [ ] Future interactions cannot affect a pre-origin fit/profile/candidate policy.
- [ ] Popularity, genre-content and item-item CF share the recommendation contract.
- [ ] Unknown users, no-positive seeds, sparse profiles, empty lists and new items have explicit paths.
- [ ] Explanations refer to actual inputs and scores are not presented as probabilities.
- [ ] Recall/nDCG are independently checked; tie semantics and denominators are explicit.
- [ ] Development/final labels, configurations and selection roles are separated.
- [ ] Main/slice quality, target availability, fallback, coverage and resource measurements are reported.
- [ ] Diversity objective experiment has a predeclared floor and a keep/remove decision.
- [ ] Real local impression/feedback joins, 100-event replay and concurrent deduplication pass.
- [ ] Synthetic events never masquerade as real engagement or training evidence.
- [ ] Local profile isolation, hide invalidation and deletion behavior pass.
- [ ] Leakage, mapping, artifact compatibility and interrupted-promotion drills are explained.
- [ ] A complete release bundle can be reproduced, promoted and rolled back.
- [ ] The default method is chosen from actual evidence, even if it is popularity.
- [ ] Independent transfer, runbook reproduction and the shared evaluator adapter are demonstrated.
- [ ] Interview/teaching evidence and an honest remaining-gap list are ready.

Carry forward temporal availability rules, ranking scorers, candidate traces, event contracts, artifact compatibility and the release decision. The Energy Forecasting Dashboard will deepen time dependence, forecast origins/horizons, rolling backtests and uncertainty. The shared evaluation dashboard will consolidate adapters you have already built; evaluation is not deferred until that project.

### Copy-ready agent chat prompt

```text
Act as my technical mentor and implementation partner for Recommendation
Playground. Read this guide and the actual earlier repositories I provide.
Use project names throughout. Do not build the entire application autonomously.

You write code, tests and documentation. I personally execute important terminal,
Spec Kit, acquisition, fitting, evaluation, failure-recovery and release commands.
I make requirements and trade-off decisions and inspect evidence. Do not run
these learning commands on my behalf unless I explicitly ask. You may edit files
for the bounded task we have agreed.

For each meaningful step use understand → predict → execute → inspect → explain.
Explain the purpose and the connection to earlier work. Ask one concrete prediction
before execution. Give one command or a small related group, labelling terminal
versus agent chat and explaining important arguments, expected output and failure
signs. Wait for my real output. Let me interpret it before you explain. Where useful,
change one variable and repeat. Avoid quizzes for trivial commands and never require
me to handwrite code. Record learning evidence and gaps rather than assuming that
working generated code means I understand it.

Use my pinned GitHub Spec Kit integration and its actual invocation spelling.
Inspect active-feature selection. Review constitution/spec/clarify/plan/checklist/
tasks/analyze before implementing a scoped task; converge after each milestone.
Distinguish proposed application commands from those already implemented.

Start with the tiny fixture, explicit eligibility and global chronological protocol.
Teach popularity before genre-content ranking and sparse item-item collaborative
filtering. Protect cutoffs, final labels, candidate pools and metric definitions.
Do not tune on final results. Show exact candidate, feature, score, fallback and
explanation traces. Teach cold users, cold items, missing observations, support,
shrinkage, Recall/nDCG, coverage and slice-aware decisions through real experiments.

Do not insert a runtime LLM or multi-agent workflow just to use a framework.
Preserve what I learned about LangChain/LangGraph and use the numerical stack that
fits this product. Optional conversational preferences are a separately evaluated
feature with a validated schema.

Have me predict rankings and metric examples, inspect five method disagreements,
diagnose a future-data leak, change one ranking setting and repeat, reconstruct
an impression/click, replay 100 events, test isolation, and perform a real bundle
rollback. Ask for my diagnosis before revealing fixes. Do not invent engagement
gains, user satisfaction, production scale or causal effects from offline scores.

Keep local interactive profiles/events separate from historical evaluation.
Use transactional deduplication and explicit source labels. Freeze a concrete
comparison and decision rule before final assessment. Keep popularity if the
evidence does not justify a more complex method.

Maintain session progress, skills/gaps, decisions, interview stories and content
notes. At session end record the last reviewed commit, what ran, my explanation,
remaining uncertainty and the next exact task. Draft publishing material only;
I verify and publish it myself.

Start with the handover inventory and two earlier-concept recall questions. Ask
for repository locations if unavailable. Help me state the product objective and
first scoped task. Stop for my input after that first useful step, before building.
```

## 24. Sources, continuity and preparation limits

The current Cumulative AI Engineering Practice Curriculum and Research Discovery Assistant guide were read to preserve sequence, reuse and learning expectations. This guide uses project names and your later preference for agent-authored code with learner-executed important commands. It expands the curriculum's recommendation requirements without changing the six-project order.

Official sources checked on 14 November 2026:

- [S1 — MovieLens small README](https://files.grouplens.org/datasets/movielens/ml-latest-small-README.html): source structure, timestamps, development-snapshot caveat, attribution and usage conditions. Follow the bundled README of your actual pinned acquisition.
- [S2 — Spec Kit quickstart](https://github.github.io/spec-kit/quickstart.html) and [installation](https://github.github.io/spec-kit/installation.html): process, initialization, release pinning and active-feature behavior.
- [S3 — Spec Kit integration/command invocation](https://github.github.io/spec-kit/integrations/cli.html): agent-chat spelling versus terminal setup and integration discovery.
- [S4 — scikit-learn MultiLabelBinarizer](https://scikit-learn.org/stable/modules/generated/sklearn.preprocessing.MultiLabelBinarizer.html) and [cosine similarity](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.pairwise.cosine_similarity.html): numerical building blocks; the profile, shrinkage and fallback policies here are this guide's proposed design.
- [S5 — scikit-learn nDCG](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.ndcg_score.html): normalized ranking gain and tie handling.
- [S6 — scikit-learn common pitfalls](https://scikit-learn.org/stable/common_pitfalls.html): separation of fitting and evaluation transformations; apply the guide's stricter time-availability protocol to this project.
- [S7 — uv project creation](https://docs.astral.sh/uv/concepts/projects/init/): packaged application layout and command entry points; check compatibility with the installed uv release.

Read the relevant short reference immediately before its exercise, then explain its implication in your own words. You need not read entire framework manuals before starting. Record installed versions and consult their matching documentation before copying APIs.

Dataset acquisition, dependency installation, application code, actual cutoffs, fitted models, measured metrics, user feedback and release artifacts are implementation work you will perform with your mentor agent. They have not been produced by writing this guide. The proposed protocol measures ranking of observed future positive ratings within a bounded historical catalogue; it does not establish present-day taste, causal recommendation impact or commercial readiness.


