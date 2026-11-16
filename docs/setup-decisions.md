# Recommendation Playground — setup decisions

14 November 2026 — provisional, awaiting learner tool output and choices.

- Reuse Python 3.12, uv, a separate locked environment, pytest, Ruff and strict mypy conventions. Actual current runtime/tool versions are not yet learner-verified.
- Sibling Spec Kit manifests record 1.1.3 with Codex skills. Do not upgrade or copy active-feature state. Confirm `specify version` and `specify init --help` before choosing the initialization command. No local integration yet.
- Proposed API/UI: FastAPI, Pydantic and Jinja2/minimal JavaScript. Proposed persistence: SQLite with explicit migrations; inspect the chosen prior store more deeply when implementing it.
- Add numerical dependencies only for accepted tasks. No runtime LLM; conversational parsing requires a separate later decision.
- Proposed source: official MovieLens small archive. Before acquisition, review the bundled source conditions, retain attribution, pin actual bytes/hash and record usage restrictions. No dataset acquired or license review completed today.
- Local CPU and localhost-only service; no GPU or paid service prerequisite. Memory and latency remain unmeasured. No cloud deployment selected.
- No initialization or package commands have been executed. The guide's `recommendation-playground` commands are proposed interfaces only.

## Learner-supplied help evidence

The pasted initialization help confirms support for `--here --integration codex --integration-options="--skills" --script sh`. Keep interactive confirmation for this nonempty directory; omit `--force`. Current CLI version remains unverified because the supplied excerpt contains help only. Initialization has not been reported as executed.

## Learner-verified versions

Subsequent terminal output confirms Git 2.54.0 (Apple Git-157), default Python 3.14.7, uv 0.12.5 and Specify CLI 1.1.3. Spec Kit also runs under Python 3.14.7. Retain the existing Spec Kit version. Its runtime does not select the application's interpreter; the proposed separate Python 3.12 environment is still pending.

Next learner command: `specify init --here --integration codex --integration-options="--skills" --script sh`. This initializes the project integration only. Await actual output before claiming success or invoking constitution.

## Initialization verified

Learner supplied successful initialization output and accepted the nonempty-directory confirmation for this repository. Inspection confirms Spec Kit 1.1.3, Codex skills mode, shell helpers, ten installed skills, and bundled workflow. All 22 files listed across the Codex/shared infrastructure manifests match their recorded SHA-256 hashes. Previously tracked files were unchanged by initialization.

The constitution is still a placeholder template; no feature or application exists. `.specify/.gitignore` excludes per-checkout `feature.json`. Track the generated reusable skills and infrastructure. The inspected `.agents` inventory contains only the ten skill files.

## Application environment — 16 November 2026

Learner output confirms CPython 3.12.14 and successful editable installation of the foundation.
The generated uv.lock records the independent project resolution: Typer 0.29.1, pytest 9.2.0,
Ruff 0.17.5 and mypy 2.4.1. No sibling environment was reused. Application help, tests and static
checks remain learner verification steps; the isolated build backend's exact pin remains pending.

### Foundation verification and build identity

Learner reports four passing behavioral tests, successful Ruff lint, 35 files already formatted,
and mypy success for two source files. Inspection of the installed package's WHEEL metadata shows
`Generator: setuptools (84.2.1)`. Pinned that exact successful backend in pyproject.toml instead
of retaining a range outside the application lock. Learner sync of this pin remains pending;
application behavior is unchanged. Learning explanations remain separately unassessed.
