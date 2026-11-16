# Recommendation Playground

A local movie recommendation learning project: trustworthy time boundaries, explainable rankings
and honest offline comparisons. Follow the [implementation and learning guide](Recommendation_Playground_Implementation_and_Learning_Guide.md).

## Current scope

T001 package/help foundation is verified by learner-run checks. T002 adds a read-only `doctor`
command, awaiting learner verification; see [the runbook](docs/runbook.md). Data acquisition,
fitting, evaluation, API and UI are **not implemented**.
The [task list](specs/001-establish-popularity/tasks.md) describes future work, not available commands.

## Learner setup — terminal

From this repository, resolve dependencies and create its separate environment:

```bash
uv lock --python 3.12
uv sync --locked --python 3.12
```

The first command creates `uv.lock`; the second installs exactly that resolution into `.venv`.
uv may provision Python 3.12 if it is missing. Preserve and review the generated lockfile; do not
copy a sibling environment. The build backend is pinned to setuptools 84.2.1 in pyproject.toml,
matching the installed wheel's generator metadata from the learner's successful build.
uv.lock separately records project/development dependencies.

Then inspect and check this bounded foundation:

```bash
uv run --locked python --version
uv run --locked recommendation-playground --help
uv run --locked pytest tests/unit/test_foundation.py -q
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked mypy src/recommendation_playground
```

Expected: Python 3.12.x, help identifying the diagnostics-only scope, four passing foundation tests, clean
lint/format/type checks. Both no arguments and `--help` show help. Unknown commands such as `fit` fail with exit
code 2. Imports/help must not create application storage, access the network, fit or provision data.
The tests deny those operations in fresh child processes; they do not prove all possible future
code paths. The Python interpreter may normally create bytecode caches; the guard disables those
to distinguish interpreter caching from application work.

If setup or checks fail, stop and share the actual output and your hypothesis; do not proceed to
another task. Setup itself intentionally creates `.venv` and the lockfile—the no-side-effect rule
applies to package imports/help, not installing the project.

## Learning and review

The agent writes code/tests/docs and commits bounded checkpoints. The learner runs important
commands, inspects results and makes decisions. Tasks remain incomplete until actual verification
and required learning evidence are recorded in [the session log](learning/session-log.md).

CLI structure follows the [Typer callback](https://typer.tiangolo.com/tutorial/commands/callback/)
and [context](https://typer.tiangolo.com/tutorial/commands/context/) documentation. Runtime
compatibility will be checked against the learner's resolved dependencies.
