# Recommendation Playground — initial handover

Inspected 14 November 2026. Source inspection only; no sibling tests or learning commands executed. The implementation guide was read in full. Its proposed commands and thresholds are plans, not existing functionality or measured results.

## Repositories located

- Documentation Assistant: `/Users/Yasir.Ali/yasir_docs/docs-assistant`
- Document Extraction Workbench: `/Users/Yasir.Ali/yasir_docs/document-extractor`
- Research Discovery Assistant: `/Users/Yasir.Ali/yasir_docs/research-discovery-assistant`

The adjacent `research-discovery-assistant__` is described in Research Discovery Assistant's setup notes as the old folder retained after a move. Use the populated repository above.

## Reuse inventory

| Asset | Status | Inspected evidence and adaptation |
| --- | --- | --- |
| Spec Kit | available in siblings; missing here | All three integration manifests record 1.1.3. Research has ten `speckit-*` skills, including converge. Extraction setup records learner execution with `--integration codex --integration-options="--skills"`. Confirm today's CLI before initializing. |
| Active feature | available pattern | Research's `common.sh` resolves `SPECIFY_FEATURE_DIRECTORY` or `.specify/feature.json`; branch alone is insufficient. Current Research pointer is `specs/005-research-workspace`. Do not copy its feature state. |
| Python/uv | adapt | All three have `pyproject.toml`, `uv.lock`, src packages, pytest/Ruff/strict mypy. Extraction and Research constrain Python to 3.12. Separate environment and lock needed here. |
| API/UI/contracts | adapt | All have API, contracts, Jinja templates and static assets. Reuse validation/small local shell conventions; recommendation ordering, exclusions and fallback contracts are new. |
| Persistence | adapt | Extraction has storage; Research has storage and packaged Alembic revisions. Research feedback code uses SQLite owner-scoped uniqueness and canonical payload checks. Dependencies alone do not establish that every store uses SQLAlchemy. New impression-linked schema and concurrency checks needed. |
| Evaluation | adapt | All have evaluation modules; Documentation has tracking. Research evaluation distinguishes development, reviewer judgments and software fixtures. Reuse provenance/report practices, not research quality definitions. Temporal ranking metrics and final-label access controls are missing here. |
| Tracing | adapt | Citation code validates supplied evidence membership. Research tracing records software/lock identity. Add candidate exclusions, numerical contributions, cutoff and release identities. |
| CI/container/release | partial | Research Dockerfile exists. Its AGENTS.md explicitly prohibits GitHub Actions there; do not assume a reusable hosted CI pipeline. Local verification conventions exist. Recommendation bundle promotion/rollback remains new work. |
| Learning | adapt | Extraction `learning/skills.csv` distinguishes guided execution from assessed understanding; `learning/progress.md` and Research learning progress exist. Start fresh evidence here; do not infer mastery. |

Recommendation Playground initially has README, guide and Git history only. No application, data, environment, Spec Kit integration or recommendation commands exist. No protected evaluation labels were opened. Existing tests and files demonstrate available implementation, not verified correctness in this session.

## First bounded task

Learner verifies installed tool versions/help; then review the actual initialization syntax for this existing directory. No initialization, dependency installation or application implementation is authorized by a generated downstream task list. Recall answers and product explanation are pending.
