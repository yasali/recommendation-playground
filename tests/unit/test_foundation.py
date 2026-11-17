"""Exercise fresh-process imports/help with filesystem and network writes denied."""

import os
import subprocess
import sys
from pathlib import Path

import pytest

# This hook lives in the child so even first-import side effects are covered.
# -B disables interpreter bytecode-cache writes; application writes remain forbidden.
GUARD = r"""
import os
import sys

def deny_side_effects(event, args):
    if event == "open":
        flags = args[2]
        if isinstance(flags, int) and flags & (
            os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC | os.O_APPEND
        ):
            raise RuntimeError("Unexpected file write")
    if event in {
        "os.mkdir", "os.remove", "os.rename", "os.rmdir", "os.system",
        "os.link", "os.symlink", "os.truncate", "os.chmod", "os.utime",
        "sqlite3.connect", "subprocess.Popen",
    } or event.startswith(("socket.", "os.exec", "os.spawn", "os.posix_spawn")):
        raise RuntimeError("Unexpected side effect: " + event)

sys.addaudithook(deny_side_effects)
"""


def run_guarded(code: str, directory: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-B", "-c", GUARD + "\n" + code],
        cwd=directory,
        env={**os.environ, "NO_COLOR": "1", "TERM": "dumb", "COLUMNS": "120"},
        capture_output=True,
        text=True,
        timeout=20,
        check=False,
    )


def test_import_is_quiet_and_side_effect_free(tmp_path: Path) -> None:
    result = run_guarded(
        "import recommendation_playground\nimport recommendation_playground.cli", tmp_path
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout == ""
    assert result.stderr == ""
    assert list(tmp_path.iterdir()) == []


@pytest.mark.parametrize("arguments", [[], ["--help"]])
def test_help_is_available_without_data(arguments: list[str], tmp_path: Path) -> None:
    # Discover the installed console entry point, so this also checks package installation.
    code = (
        "from importlib.metadata import distribution\n"
        "entry = next(e for e in distribution('recommendation-playground').entry_points "
        "if e.group == 'console_scripts' and e.name == 'recommendation-playground')\n"
        f"sys.argv = ['recommendation-playground', *{arguments!r}]\n"
        "entry.load()()\n"
    )
    result = run_guarded(code, tmp_path)
    assert result.returncode == 0, result.stderr
    assert "Usage:" in result.stdout
    assert "Explicit custody data commands" in result.stdout
    assert "--help" in result.stdout
    assert list(tmp_path.iterdir()) == []


def test_unimplemented_command_is_rejected(tmp_path: Path) -> None:
    result = run_guarded(
        "from recommendation_playground.cli import main\n"
        "sys.argv = ['recommendation-playground', 'fit']\nmain()",
        tmp_path,
    )
    assert result.returncode == 2
    assert "No such command" in result.stderr
    assert list(tmp_path.iterdir()) == []
