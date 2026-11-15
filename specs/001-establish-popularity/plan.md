# Implementation Plan: Establish Trustworthy Popularity Recommendations

**Branch**: `main` | **Date**: 2026-11-14 | **Spec**: [spec.md](spec.md)

**Input**: `specs/001-establish-popularity/spec.md`

Status: requirements/design approved by the delegated agent reviewer on 2026-11-15. Phase 0 research and Phase 1 design complete; no implementation
or task-list execution authorized. The helper reported `001-establish-popularity` as feature
context; actual Git branch is `main`. `.specify/feature.json` selects the active feature.

## Summary

Build a historical popularity reference that the learner can reconstruct from a tiny fixture,
then measure on a pinned development export. Separate source custody, fitting, serving and
label evaluation. Use typed immutable records and one recommendation service behind CLI/HTTP.
No local feedback, content/CF, final evaluation or release promotion in this feature.

## Technical Context

**Language/Version**: Python >=3.12,<3.13; separate uv environment. Default CLI Python 3.14.7 does
not select application Python. Actual package versions await learner-executed lock resolution.

**Primary Dependencies**: Pydantic and Typer for foundation/contracts; FastAPI/Uvicorn and HTTPX
for API/testing when needed; scikit-learn for independent metric cross-check at that task.
Standard-library CSV/JSON/math sufficient for first ranker. pandas/NumPy/SciPy and Jinja2 are
staged for tasks that use them, not installed speculatively. Setuptools packaged src layout.

**Storage**: Immutable JSON/JSONL and source CSV exports. SQLite/SQLAlchemy/Alembic remain later
local-profile/event persistence choices, not a database to provision for this read-only feature.

**Testing**: pytest, Ruff and strict mypy; independent numerical expectations; explicit
`real_data` integration marker for pinned development input. No final data in test fixtures.

**Target Platform**: Local macOS arm64 CPU; localhost HTTP on proposed port 8003. Python design
remains portable, but other-platform operation is unverified until exercised.

**Project Type**: Packaged CLI and historical recommendation web service; no browser UI in this
feature. CLI tables/JSON provide inspection. The first-release template UI arrives separately.

**Performance Goals**: Record fit duration, peak RSS, artifact bytes and warm request p50/p95.
Proposed warm p95 budget <500ms for 100 saved requests after 10 warmups, concurrency 1; includes
validation/scoring/serialization, excludes startup and future impression writes. Budget unmeasured.

**Constraints**: Train-only counts/history/catalogue; explicit fitting and acquisition; no paid
services or LLM runtime. Maximum k=50, default 10. No protected source/final rows in agent context.

**Scale/Scope**: Tiny synthetic fixture then complete pinned small dataset. Actual source counts,
origins and memory use come from learner execution, never from invented constants.

## Constitution Check

Pre-research assessment: approved spec supports all applicable principles; no waiver required.
Post-design assessment below evaluates the design, not working software or learned concepts.

| Principle | Design evidence | Gate |
| --- | --- | --- |
| I bounded learning | One task later; quickstart stages stop for actual output; predictions remain pending | Pass design |
| II temporal/final boundary | Separate custody/preparation and role-validated exports; no raw/final access in development | Pass design; rehearsal required before full-data fitting |
| III common eligibility | One eligibility function; strict request/result rules; fixed tie order | Pass design |
| IV provenance | Typed manifests, separate content/provenance hashes, score reason facts | Pass design |
| V honest baseline | Positive counts; common candidates; metric populations explicit; no quality target fabricated | Pass design |
| VI isolation/events | Local namespace rejected; live records/events deliberately absent | Pass current scope; later gates retained |
| VII recovery | Immutable artifact validation now; atomic release promotion/rollback explicitly later | Pass current scope |
| VIII checks/learning | Independent fixtures and exact boundaries; learner-run checks; no mastery claims | Pass design |

The final-data boundary is procedural/context isolation plus verified application constraints.
It MUST NOT be described as strong filesystem isolation. Before real acquisition the learner
reviews the custody location/policy; the agent never opens raw archive/full ratings/final files.
Synthetic denial/output tests precede the real preparation command. No design waiver permits
post-origin fitting or final tuning. See [research.md](research.md), decisions 2–4.

## Project Structure

### Documentation (this feature)

```text
specs/001-establish-popularity/
  spec.md
  plan.md
  research.md
  data-model.md
  quickstart.md
  checklists/requirements.md
  contracts/interfaces.md
  contracts/artifacts.md
```

A later separate tasks invocation creates tasks.md. Protocol/data dictionary/runbook become
bounded implementation deliverables, not invented measured artifacts in this planning step.

### Source Code (repository root)

Proposed only; these files/directories are not created by planning:

```text
pyproject.toml
uv.lock
src/recommendation_playground/
  contracts.py
  cli.py
  data/{custody,audit,split,snapshot}.py
  ranking/{eligibility,popularity}.py
  serving/{artifacts,service}.py
  evaluation/{metrics,populations,runner}.py
  api/main.py
tests/{fixtures,unit,integration}/
configs/
data/development/           # ignored, approved export only
artifacts/                  # ignored generated bundles
experiments/                # ignored generated runs; reviewed sanitized summaries may be tracked
learning/
docs/
```

**Structure Decision**: one package, pure domain functions and thin adapters. Reuse contracts,
API factories, errors and provenance conventions, not sibling runtime imports. Full raw archive,
full row assignments and final labels live in external learner custody, never this source tree.

### Data flow and sequencing boundaries

1. Package/contract/fixture work on synthetic data only; learner predicts fixture eligibility.
2. Learner-approved custody policy → explicit acquire/audit → safe structural report → learner
   approves actual cutoff protocol → frozen split/export. The preparation tool can read all
   source data but MUST NOT leak final details in its standard output or development export.
3. Read development-fit export → revalidate row bounds/IDs/hashes → build snapshot/count artifact.
   Fit never receives a label reader. Run numerical fitting only after protocol approval.
4. Request → validate → load verified immutable bundle → history/eligibility → count/order →
   explanation → response contract. CLI/HTTP share this path; no label input or mutable profile.
5. Development evaluator freezes ordered recommendations first, then joins development labels
   to compute targets/metrics. It records any contract violation as failure, not silently filters.
6. Learner inspects five cases, a metric example and baseline report. Later features reuse the
   same contract and cohort protocol. No final evaluation command is implemented here.

### Verification map

| Requirements | Checks and learner evidence |
| --- | --- |
| FR-001–002 | HTTP/checksum/archive failures, duplicate/invalid source; safe audit counts; pinned README |
| FR-003–006 | Independent fixture IDs, exact-cutoff, tied quantiles, future mutation; approved actual origins |
| FR-007–011 | Count reconstruction, zero/tied scores, invalid k/as_of/namespace, cold users, mapping corruption |
| FR-012–015 | Hand metric, independent cross-check, cohorts/coverage/empty slices, phase-role denial |
| FR-016–018 | No hidden I/O, explicit real-data gate, deterministic replay, learning logs/help/error paths |

Do not write redundant editorial tests. Agent validates design consistency now; learner executes
software tests later. Each generated task must name precise owned files and one learning pause.

## Complexity Tracking

No constitution violations or complexity waivers. External custody is a workflow boundary, not
new infrastructure. No database/UI/framework is added before its accepted need.
