"""Help-only CLI foundation; data and ranking commands arrive in later tasks."""

import typer

app = typer.Typer(
    name="recommendation-playground",
    help="Recommendation Playground. Foundation only; data and ranking commands are not available.",
    add_completion=False,
    rich_markup_mode=None,
    pretty_exceptions_enable=False,
)


@app.callback(invoke_without_command=True)
def root(ctx: typer.Context) -> None:
    """Show help when no command is selected."""
    if ctx.invoked_subcommand is None:
        typer.echo(ctx.get_help())


def main() -> None:
    """Installed console entry point."""
    app()
