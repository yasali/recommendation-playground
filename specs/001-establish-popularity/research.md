# Research decisions — Establish popularity

Status: proposed design, 2026-11-14. No dependencies installed, source data acquired or benchmarks
run. The planning skill's research delegation was used for local reuse and data-boundary review.

## 1. Minimal package and application boundary

**Decision:** Python >=3.12,<3.13 in a separate uv environment; src package
`recommendation_playground`, public Typer command `recommendation-playground`, Pydantic boundary
records, FastAPI transport. Use a packaged application with setuptools, following Extraction and
Research; choose compatible pinned build/dependency versions when the learner resolves the lock.
Use standard-library CSV/JSON and explicit counting for the first small baseline; add numerical
libraries when metrics cross-check/content/CF tasks actually use them. No model runtime dependency.

**Rationale:** All three earlier pyprojects use src packages and strict typing; Extraction/Research
provide packaging conventions without copying their unrelated model dependencies. uv's packaged
application mode provides build configuration and an installed command entry point.

**Alternatives:** Copy entire earlier dependency set (unnecessary frameworks); un-packaged script
(import/entry-point ambiguity); new frontend stack (no first-feature need).

**Evidence:** `../document-extractor/pyproject.toml`, `../research-discovery-assistant/pyproject.toml`,
[uv project creation](https://docs.astral.sh/uv/concepts/projects/init/). Installed uv 0.12.5 is
learner-verified; its help must be checked before any learner setup command.

## 2. Data custody includes the raw archive

**Decision:** A learner-operated preparation command owns the full archive, extracted ratings,
full audit/row assignments and final labels in an external evaluator directory. It exports only
an allowlisted development package: fitting rows <=T_dev, development labels in (T_dev,T_final],
phase metadata, safe manifests and aggregate structural diagnostics. The coding agent MUST NOT
open the evaluator directory, original archive, or final records before freeze. The learner must
not paste raw final records into chat. Acquisition/preparation run explicitly outside ordinary
ranker paths; development commands accept typed exported manifests, never the raw archive.

The boundary is a documented solo-workflow/context restriction plus application allowlists and
phase validation. Same-user filesystem permissions DO NOT isolate a general-purpose coding
agent; no OS-level security guarantee is claimed. The evaluator directory path is selected by
the learner before acquisition, outside the repo; it is recorded in local-only custody settings.
Full-data ranker work is blocked until learner review of this custody policy and a synthetic
boundary rehearsal. If stronger adversarial isolation is wanted, a separate OS identity or a
verified sandbox is a later explicit design change, not simulated with chmod on the same user.

**Rationale:** Sealing final.csv alone leaks through ratings.csv or the original archive. The guide
allows explicit context restrictions and review for a solo workflow. Application tests can prove
normal fitting/evaluation entry points reject forbidden phases, not prove the host cannot read.

**Alternatives:** Ignored repo subdirectory alone (no access boundary); encryption with a key
available to the same process (false assurance); mandatory new infrastructure (unnecessary here).

## 3. Source schema, audit and frozen boundaries

**Decision:** Pin the actual official archive bytes and retain its bundled README. Validate exact
required CSV headers, positive integer IDs, finite half-star ratings 0.5–5.0, nonnegative integer
UTC epoch seconds, unique movie IDs and unique (user_id,movie_id) rating keys. Duplicate or
conflicting keys fail, pending a separately approved policy. Tags/links are preserved in custody
but not exported as ranking features. Use nearest-rank timestamp quantiles: sorted values at
ceil(p*n)-1 for p=.70,.85; keep all equal timestamps in the inclusive earlier window. If origins
coincide or slices are unusable, stop for a reviewed pre-model revision. Never invent cutoffs.

Full audit may inspect all rows inside custody but emits no final user/movie/rating details;
safe reports contain schema, integrity counts, global timestamp range/quantiles, aggregate rating
and activity histograms, phase totals and aggregate history-slice counts. No per-user final rows,
positive-target titles or quality estimates. Detailed audit errors stay in custody; development
receives error codes/counts and the learner inspects offending keys there.

**Rationale:** The current README describes a changeable development snapshot, timestamped explicit
ratings and source conditions. Current published counts are guidance, not hash/row acceptance gates.
**Alternatives:** Random split (future information risk); release-year availability (unsupported);
silent duplicate removal (changes support).
**Source:** [MovieLens small README](https://files.grouplens.org/datasets/movielens/ml-latest-small-README.html).
Retain acknowledgment and bundled conditions; commercial use requires source permission. Do not
redistribute project data by default. The pinned bundled README governs actual acquisition.

## 4. Deterministic fitting identity versus provenance identity

**Decision:** Canonical sorted fitting rows, catalogue and mappings have separate hashes from the
whole archive/split/run provenance. A quarantined post-origin mutation changes dataset provenance
but must not change fixed-origin fitting content, eligibility, scores or their content hashes.
No mutation test recomputes the origin. JSON serialization fixes key ordering, UTF-8, separators
and finite number rules; serialize rating half-stars as integer units internally.

**Rationale:** Requiring the whole manifest hash to remain unchanged would incorrectly fail a
valid leakage invariant. Persist ascending numeric-ID mappings, including both directions.
**Alternatives:** Use one hash for every identity (conflates data provenance with fitted values).

## 5. Serving and persistence scope

**Decision:** Pure snapshot→eligibility→count→order→validate service shared by CLI and FastAPI.
Read-only historical HTTP endpoints plus a CLI inspection table; template UI and SQLite event/
profile storage arrive when their feature begins. Immutable JSON manifests/JSONL rows suffice for
this feature. No database is provisioned on import/startup. SQLite remains the release-level
persistence choice; this feature has no mutable local profile state.

**Rationale:** Reuse earlier typed contract/error patterns and request provenance, not their full
storage engines. Unknown positive integer IDs are valid cold users, not malformed requests.
**Alternatives:** Add migration/event machinery now (outside accepted scope); API-only scoring
(duplicates logic in later CLI); automatic fitting on server start (violates explicit execution).

## 6. Metrics and checks

**Decision:** Compute binary Recall/nDCG from final ordered IDs. Independently cross-check small
non-tied fixtures against scikit-learn when the metrics task adds it as a development dependency.
Use unique descending position scores over the aligned full candidate set for cross-checking
served ties. Empty targets yield null quality with a reason; empty catalogue yields null coverage.

**Rationale:** Library score-tie averaging differs from numeric-ID served ordering.
**Alternatives:** Passing tied popularity counts directly to the cross-check (different metric);
reporting zero for empty populations (misleading).
**Source:** [scikit-learn nDCG](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.ndcg_score.html).

## 7. Verification and performance

**Decision:** pytest, Ruff and strict mypy follow earlier projects; no hosted CI workflow added.
Targeted learner-run checks precede a local milestone gate. Real-data checks are explicit and
separate from offline synthetic tests. Record fit time, peak RSS, artifact bytes, and warm request
latency. The guide's warm p95 <500ms over 100 requests is a proposed diagnostic budget, not a
measured SLA or reason to weaken correctness. Measure startup separately, concurrency 1, exclude
future impression acknowledgment, retain the exact request mix and warmup count (10).

**Rationale:** Existing test conventions are reusable; model/live-source markers are not ranking
quality evidence. No unresolved dependency compatibility claims: actual compatibility is checked
when the learner creates and inspects uv.lock.
