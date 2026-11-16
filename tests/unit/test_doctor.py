"""Doctor reports only observed metadata, and never implies a ready model."""

import json
from importlib.metadata import PackageNotFoundError
from pathlib import Path

import pytest
from test_foundation import run_guarded
from typer.testing import CliRunner

from recommendation_playground import doctor
from recommendation_playground.cli import app


def test_doctor_json_has_no_provisioning_side_effects(tmp_path: Path) -> None:
    result = run_guarded(
        "from recommendation_playground.cli import main\n"
        "sys.argv = ['recommendation-playground', 'doctor', '--json']\nmain()",
        tmp_path,
    )
    assert result.returncode == 0, result.stderr
    report = json.loads(result.stdout)
    assert report["python_supported"] is True
    assert report["status"] == "diagnostics_available"
    assert {item["name"] for item in report["packages"]} == {"recommendation-playground", "typer"}
    assert all(item["status"] == "installed" and item["version"] for item in report["packages"])
    assert report["data_status"] == report["model_status"] == "not_configured"
    assert report["artifact_validation"] == "not_implemented"
    assert report["recommendation_ready"] is False
    assert result.stderr == ""
    assert list(tmp_path.iterdir()) == []


def test_doctor_human_report_is_explicit(tmp_path: Path) -> None:
    result = run_guarded(
        "from recommendation_playground.cli import main\n"
        "sys.argv = ['recommendation-playground', 'doctor']\nmain()",
        tmp_path,
    )
    assert result.returncode == 0, result.stderr
    assert "Data: not configured (not searched)" in result.stdout
    assert "Artifact validation: not implemented" in result.stdout
    assert "Ready to recommend: no" in result.stdout
    assert list(tmp_path.iterdir()) == []


def test_missing_package_is_not_reported_as_installed(monkeypatch: pytest.MonkeyPatch) -> None:
    def missing_version(name: str) -> str:
        raise PackageNotFoundError(name)

    monkeypatch.setattr(doctor, "version", missing_version)
    report = doctor.inspect_environment()
    assert report["status"] == "environment_unavailable"
    assert all(
        item["status"] == "missing" and item["version"] is None for item in report["packages"]
    )
    result = CliRunner().invoke(app, ["doctor", "--json"])
    assert result.exit_code == 4
    assert result.stdout == ""
    assert json.loads(result.stderr)["code"] == "environment_unavailable"
