# Recommendation Playground

A local movie recommendation learning project: trustworthy time boundaries, explainable rankings
and honest offline comparisons. Follow the [implementation and learning guide](Recommendation_Playground_Implementation_and_Learning_Guide.md).

## Current scope

T001 authors a Python 3.12 package and help-only CLI. Installation and software checks await
learner execution. `doctor`, data acquisition, fitting, evaluation, API and UI are **not implemented**.
The [task list](specs/001-establish-popularity/tasks.md) describes future work, not available commands.

## Learner setup — terminal

From this repository, resolve dependencies and create its separate environment:

```bash
uv lock --python 3.12
uv sync --locked --python 3.12
```

The first command creates `uv.lock`; the second installs exactly that resolution into `.venv`.
uv may provision Python 3.12 if it is missing. Preserve and review the generated lockfile; do not
copy a sibling environment. The build-backend range is declared in pyproject.toml; uv.lock records
project/development dependencies, not an exact pin of the isolated build backend. Record and pin
an actually verified backend version during the learner setup follow-up.

Then inspect and check this bounded foundation:

```bash
uv run --locked python --version
uv run --locked recommendation-playground --help
uv run --locked pytest tests/unit/test_foundation.py -q
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked mypy src/recommendation_playground
```

Expected: Python 3.12.x, help identifying the foundation-only scope, four passing tests, clean
lint/format/type checks. Both no arguments and `--help` show help. Unknown commands fail with exit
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
