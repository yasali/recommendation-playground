# Runbook — current implemented commands

## Read-only environment diagnostics (T002)

Terminal, from the installed project:

```bash
uv run --locked recommendation-playground doctor --help
uv run --locked recommendation-playground doctor
uv run --locked recommendation-playground doctor --json
```

Doctor reads Python and installed distribution metadata only. It never searches for datasets,
opens a database, creates folders, downloads, trains or serves. Exit 0 means diagnostics could
be produced, **not** that recommendations are available. Current data/model state is
`not_configured`; artifact validation is `not_implemented`; readiness is false. These are capability
statements, not a claim that there are no files anywhere on the machine.

JSON schema version 1 reports Python support and observed application/Typer versions. A missing
required distribution or unsupported Python yields exit 4 with a safe `environment_unavailable`
error; with `--json`, the error object goes to stderr and stdout is empty. Malformed CLI arguments
use Typer's usage error (exit 2). No model-manifest option exists until bundle validation in T014.

T002 verification (learner-run):

```bash
uv run --locked pytest tests/unit/test_foundation.py tests/unit/test_doctor.py -q
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked mypy src/recommendation_playground
```

Expected seven tests, including guarded fresh-process doctor calls and missing-metadata behavior.
Share actual failures before proceeding. Data/ranking commands remain unavailable.

## Source and manifest contracts (T003)

Library contracts are implemented in `src/recommendation_playground/contracts.py`; no new CLI
command or dataset reader is added. Pydantic is now a direct dependency (it was previously
present transitively). Learner updates the dependency declaration in the lock, without requesting
an upgrade, then synchronizes:

```bash
uv lock --python 3.12
uv sync --locked --python 3.12
```

After setup, learner verification:

```bash
uv run --locked pytest tests/unit/test_records.py -q
uv run --locked pytest tests/unit/test_foundation.py tests/unit/test_doctor.py -q
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked mypy src/recommendation_playground
```

The new record cases cover exact/future origins, open/closed label bounds, strict IDs/ratings,
empty/null consistency, immutable tuples, canonical bytes/hash, lexical member paths and
synthetic split/snapshot/dataset declarations. They never inspect real data or final labels.
Python constructors use tuples for collections; JSON arrays are accepted by model_validate_json.
Unknown fields are rejected. Stored ratings use half-star integer units: 8 means 4.0 stars.

A valid declaration is not proof of matching bytes, no symlinks, unique source keys, real learner
approval or a complete/disjoint split. Those require later external evidence. `approval_record`
is a reference, not an authorization token. Source and full split manifests are custody-side
records; do not paste real full manifests into chat. Only sanitized exports belong in development.
