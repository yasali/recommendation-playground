"""CLI diagnostics and explicit custody commands; ranking arrives later."""

import asyncio
import json
import os
import tempfile
from collections.abc import Mapping
from dataclasses import asdict
from pathlib import Path
from typing import Annotated, NoReturn

import typer

from recommendation_playground.data.audit import AuditError
from recommendation_playground.data.custody import (
    DATASET_ID,
    CustodyError,
    DownloadError,
    acquire_source,
    audit_pinned_source,
    validate_custody_root,
)
from recommendation_playground.doctor import inspect_environment

app = typer.Typer(
    name="recommendation-playground",
    help="Recommendation Playground. Explicit custody data commands; ranking is not available.",
    add_completion=False,
    rich_markup_mode=None,
    pretty_exceptions_enable=False,
)
data_app = typer.Typer(help="Explicit source custody commands; no fitting or ranking.")
app.add_typer(data_app, name="data")


@app.callback(invoke_without_command=True)
def root(ctx: typer.Context) -> None:
    """Show help when no command is selected."""
    if ctx.invoked_subcommand is None:
        typer.echo(ctx.get_help())


@app.command()
def doctor(
    as_json: Annotated[
        bool, typer.Option("--json", help="Print a machine-readable diagnostic report.")
    ] = False,
) -> None:
    """Inspect runtime/package metadata without installing or preparing anything."""
    report = inspect_environment()
    if report["status"] == "environment_unavailable":
        message = "Python 3.12 and installed application/Typer metadata are required."
        if as_json:
            typer.echo(
                json.dumps({"code": "environment_unavailable", "message": message}), err=True
            )
        else:
            typer.echo(f"environment_unavailable: {message}", err=True)
        raise typer.Exit(code=4)
    if as_json:
        typer.echo(json.dumps(report, sort_keys=True, allow_nan=False))
    else:
        typer.echo(f"Python: {report['python_version']} (supported)")
        for package in report["packages"]:
            typer.echo(f"{package['name']}: {package['version']}")
        typer.echo("Data: not configured (not searched)")
        typer.echo("Model: not configured (not searched)")
        typer.echo("Artifact validation: not implemented")
        typer.echo("Ready to recommend: no")


@data_app.command("acquire")
def data_acquire(
    source: Annotated[str, typer.Option("--source", help="Reviewed source name.")],
    custody_root: Annotated[
        Path, typer.Option("--custody-root", help="Existing external evaluator directory.")
    ],
    as_json: Annotated[bool, typer.Option("--json", help="Print safe JSON output.")] = False,
) -> None:
    """Explicitly fetch, audit and pin official source bytes in learner custody."""

    if source != DATASET_ID:
        _cli_error("unsupported_source", "Use --source movielens-small.", 2, as_json)
    try:
        validate_custody_root(custody_root)
        manifest = asyncio.run(acquire_source(custody_root))
    except DownloadError as exc:
        _cli_error(
            exc.code, "Source download failed; inspect the custody attempt record.", 4, as_json
        )
    except AuditError as exc:
        _cli_error(exc.code, "Source audit failed; details remain in custody.", 3, as_json)
    except CustodyError as exc:
        exit_code = 2 if exc.code in {"custody_root_unavailable", "custody_inside_project"} else 3
        _cli_error(
            exc.code,
            "Custody source was not published; inspect the attempt record.",
            exit_code,
            as_json,
        )
    except OSError:
        _cli_error("custody_unavailable", "Custody operation could not complete.", 4, as_json)
    result = {
        "dataset_id": manifest.dataset_id,
        "manifest_path": str(custody_root / DATASET_ID / "manifest.json"),
        "notice_path": str(custody_root / DATASET_ID / manifest.notice_path),
        "archive_sha256": manifest.archive_hash,
        "notice_sha256": manifest.notice_hash,
        "movie_count": manifest.movie_count,
        "rating_count": manifest.rating_count,
        "audit_status": manifest.audit_status,
    }
    if as_json:
        typer.echo(json.dumps(result, sort_keys=True))
    else:
        typer.echo(f"Pinned {result['dataset_id']}: {result['manifest_path']}")
        typer.echo(f"Archive SHA-256: {result['archive_sha256']}")
        typer.echo(f"Notice SHA-256: {result['notice_sha256']} ({result['notice_path']})")
        typer.echo(f"Audited: {result['movie_count']} movies, {result['rating_count']} ratings")


@data_app.command("audit")
def data_audit(
    manifest_path: Annotated[Path, typer.Option("--manifest", help="Pinned custody manifest.")],
    summary_out: Annotated[Path, typer.Option("--summary-out", help="New safe summary JSON path.")],
    as_json: Annotated[bool, typer.Option("--json", help="Print safe JSON output.")] = False,
) -> None:
    """Verify a pinned source and write only aggregate structural information."""

    if summary_out.exists() or summary_out.is_symlink():
        _cli_error("summary_exists", "Choose a new summary output path.", 2, as_json)
    if summary_out.resolve().is_relative_to(manifest_path.parent.resolve()):
        _cli_error(
            "invalid_summary_path", "Write the summary outside the pinned source.", 2, as_json
        )
    try:
        manifest, summary = audit_pinned_source(manifest_path)
        payload = {
            "dataset_id": manifest.dataset_id,
            "archive_sha256": manifest.archive_hash,
            "summary": asdict(summary),
        }
        _write_new_json(summary_out, payload)
    except AuditError as exc:
        _cli_error(exc.code, "Source audit failed; inspect details in custody.", 3, as_json)
    except CustodyError as exc:
        _cli_error(exc.code, "Pinned source verification failed.", 3, as_json)
    except FileExistsError:
        _cli_error("summary_exists", "Choose a new summary output path.", 2, as_json)
    except OSError:
        _cli_error("summary_unavailable", "Could not write the safe summary.", 4, as_json)
    result = {**payload, "summary_path": str(summary_out)}
    if as_json:
        typer.echo(json.dumps(result, sort_keys=True, allow_nan=False))
    else:
        typer.echo(f"Audited {manifest.dataset_id}: {summary.rating_count} ratings")
        typer.echo(f"Safe summary: {summary_out}")


def _write_new_json(path: Path, payload: Mapping[str, object]) -> None:
    descriptor, temporary = tempfile.mkstemp(prefix=".summary-", dir=path.parent)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8") as output:
            json.dump(payload, output, sort_keys=True, allow_nan=False)
            output.write("\n")
        os.link(temporary, path)
    finally:
        os.unlink(temporary)


def _cli_error(code: str, message: str, exit_code: int, as_json: bool) -> NoReturn:
    if as_json:
        typer.echo(json.dumps({"code": code, "message": message}), err=True)
    else:
        typer.echo(f"{code}: {message}", err=True)
    raise typer.Exit(code=exit_code)


def main() -> None:
    """Installed console entry point."""
    app()
