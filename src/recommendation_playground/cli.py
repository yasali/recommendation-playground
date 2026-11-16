"""CLI foundation and read-only diagnostics; ranking arrives in later tasks."""

import json
from typing import Annotated

import typer

from recommendation_playground.doctor import inspect_environment

app = typer.Typer(
    name="recommendation-playground",
    help="Recommendation Playground. Diagnostics only; data and ranking are not available.",
    add_completion=False,
    rich_markup_mode=None,
    pretty_exceptions_enable=False,
)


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


def main() -> None:
    """Installed console entry point."""
    app()
