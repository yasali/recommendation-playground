# Validation guide — proposed, not runnable yet

No application package, config, fixture, tests or dataset exists at this planning checkpoint.
Do not paste this entire guide into a terminal. Each stage becomes runnable only after its bounded
implementation task; the mentor supplies one concrete command group with real paths and waits
for learner output. See [interfaces](contracts/interfaces.md) and [artifact rules](contracts/artifacts.md).

## 1. Package foundation

Prerequisite: reviewed plan/checklist/tasks/analysis and agreement on the foundation task.
The agent authors pyproject/source/test files. The learner checks installed uv help and available
Python 3.12, then resolves dependencies and creates the separate environment. Existing source
repository must not be overwritten by uv initialization. Planned terminal commands after files exist:

```bash
uv lock
uv sync --locked --python 3.12
uv run --locked recommendation-playground --help
uv run --locked recommendation-playground doctor
```

`uv lock` resolves and writes the lock; `--locked` prevents later silent dependency re-resolution.
Python selection uses 3.12; missing interpreter may require explicit provisioning. Doctor must
report missing data/model as missing, not acquire or train. Inspect lock/runtime output and diff.
No successful installation is inferred until the learner provides output.

## 2. Tiny fixture and contract

Before execution, learner predicts exact eligible IDs for boundary, low-rating and unknown-user
cases and writes the expected order in the learning record. Agent authors tests from independent
expectations. This stage covers eligibility only; no popularity implementation is authorized
before the actual protocol is approved in stage 3. Planned terminal check after its path exists:

```bash
uv run --locked pytest tests/unit/test_eligibility.py -q
```

Expected: exact fixture membership/order, not merely successful exit. A failed expectation invites
the learner's hypothesis first. Full popularity implementation waits for protocol approval as
required by the constitution; fixture authoring/eligibility can precede real-data acquisition.

## 3. Custody and source audit

Prerequisite: learner reviews the external custody/context rule and runs synthetic export/phase
boundary checks. Agent supplies the implemented data-acquire and audit commands with the actual
learner-selected custody path. Learner inspects archive hashes, bundled notice, counts, timestamps
and duplicates; shares only the safe structural summary. Do not paste source/final rows.

Predict whether future additions can affect fit counts at a fixed origin. Review proposed actual
cutoffs, preserve tied timestamps, approve the protocol, then run split create/verify. Failed
integrity, collapsed origins, unexpected sizes or unusable slices stop before fitting.

## 4. Baseline fit and inspection

After stage 3 protocol approval, implement and inspect the synthetic popularity expectations
(including zero counts and ties) before real-data fitting. The learner runs the targeted
`tests/unit/test_popularity.py` checks only after that task exists.

After completed command help and reviewed concrete manifests/configs, learner runs fit for
popularity on the development-fit export. It prints a new model manifest path. Inspect five saved
cases across unknown, low-history, established and no-positive history; no future-derived profile
selection claims. Reconstruct one movie's count and explain one exclusion. Rerun identical request
and compare semantic IDs/counts, not UUID/timing fields. No automatic promotion follows fitting.

## 5. Independent metrics and development report

Learner calculates a small Recall/nDCG example before the scorer check. Planned commands after
implementation (explicit real-data test excluded from default tests):

```bash
uv run --locked pytest tests/unit/test_metrics.py -q
uv run --locked pytest tests/integration/test_development_pipeline.py -m real_data -q
```

The second test requires an explicit approved export configured by the task; no network or
custody reads. Missing export must skip with a visible reason, never claim real-data verification.
Evaluate with actual model/development-label manifests. Inspect per-user reports before macro
metrics; verify coverage populations, null empty slices and target availability. No final phase.

## 6. Local service and milestone gate

After API implementation and explicit verified model-catalogue configuration, planned terminal:

```bash
uv run --locked uvicorn recommendation_playground.api.main:app --host 127.0.0.1 --port 8003
```

Expected: localhost service, health with loaded model identity, strict recommendation response.
Missing/incompatible model reports unavailable; startup must not fit it. The task supplies a
concrete request file matching the actual snapshot origin; invalid as_of must fail clearly.

Local quality gate, once all named tooling/tests exist:

```bash
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked mypy src/recommendation_playground
uv run --locked pytest -q
```

Default tests are offline/synthetic; real-data evidence is recorded separately. Measure warm
latency with the saved 100-request mix after 10 warmups, concurrency 1; record rather than assume
resource success. Commit reviewed checkpoints. Stop for interpretation and convergence review.
Future personalization/feedback/final release remain separate features.
