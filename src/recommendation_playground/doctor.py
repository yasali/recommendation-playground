"""Read-only diagnostics, with no data discovery or artifact validation yet."""

import sys
from importlib.metadata import PackageNotFoundError, version
from typing import TypedDict


class PackageStatus(TypedDict):
    name: str
    status: str
    version: str | None


class DoctorReport(TypedDict):
    schema_version: int
    status: str
    python_version: str
    python_supported: bool
    packages: list[PackageStatus]
    data_status: str
    model_status: str
    artifact_validation: str
    recommendation_ready: bool


def inspect_environment() -> DoctorReport:
    """Read interpreter/package metadata without provisioning or searching data paths."""
    packages: list[PackageStatus] = []
    for name in ("recommendation-playground", "typer"):
        try:
            installed = version(name)
        except PackageNotFoundError:
            packages.append({"name": name, "status": "missing", "version": None})
        else:
            packages.append({"name": name, "status": "installed", "version": installed})

    supported = sys.version_info[:2] == (3, 12)
    available = supported and all(package["status"] == "installed" for package in packages)
    return {
        "schema_version": 1,
        "status": "diagnostics_available" if available else "environment_unavailable",
        "python_version": ".".join(str(part) for part in sys.version_info[:3]),
        "python_supported": supported,
        "packages": packages,
        "data_status": "not_configured",
        "model_status": "not_configured",
        "artifact_validation": "not_implemented",
        "recommendation_ready": False,
    }
