"""Synthetic archive guards only; no HTTP request or real MovieLens bytes."""

import hashlib
import stat
import warnings
import zipfile
from dataclasses import replace
from pathlib import Path

import pytest

from recommendation_playground.data.custody import (
    DEFAULT_LIMITS,
    ArchiveLimits,
    CustodyError,
    inspect_archive,
)


def make_archive(
    tmp_path: Path,
    members: dict[str, bytes] | None = None,
    *,
    name: str = "synthetic.zip",
) -> Path:
    archive_path = tmp_path / name
    contents = members or {
        "ml-latest-small/movies.csv": b"movieId,title,genres\n1,Film,Drama\n",
        "ml-latest-small/ratings.csv": b"userId,movieId,rating,timestamp\n1,1,4.0,100\n",
    }
    with zipfile.ZipFile(archive_path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for path, content in contents.items():
            archive.writestr(path, content)
    return archive_path


def test_valid_archive_records_actual_byte_hashes_without_extraction(tmp_path: Path) -> None:
    archive = make_archive(tmp_path)
    result = inspect_archive(archive)
    assert result.archive_sha256 == hashlib.sha256(archive.read_bytes()).hexdigest()
    assert [member.path for member in result.members] == [
        "ml-latest-small/movies.csv",
        "ml-latest-small/ratings.csv",
    ]
    assert (
        result.members[0].sha256
        == hashlib.sha256(b"movieId,title,genres\n1,Film,Drama\n").hexdigest()
    )
    assert result.expanded_byte_count == sum(member.byte_count for member in result.members)
    assert list(tmp_path.iterdir()) == [archive]


def test_changed_pinned_bytes_are_rejected_without_touching_old_source(tmp_path: Path) -> None:
    pinned = make_archive(tmp_path, name="pinned.zip")
    pinned_hash = inspect_archive(pinned).archive_sha256
    changed = make_archive(
        tmp_path,
        {"ml-latest-small/movies.csv": b"changed", "ml-latest-small/ratings.csv": b"rows"},
        name="changed.zip",
    )
    old_bytes = pinned.read_bytes()
    with pytest.raises(CustodyError, match="source_changed"):
        inspect_archive(changed, expected_sha256=pinned_hash)
    assert pinned.read_bytes() == old_bytes


@pytest.mark.parametrize(
    "bad_path",
    [
        "../movies.csv",
        "/ml-latest-small/movies.csv",
        "ml-latest-small/../movies.csv",
        "ml-latest-small/./movies.csv",
        "ml-latest-small//movies.csv",
        "ml-latest-small\\movies.csv",
        "other/movies.csv",
    ],
)
def test_unsafe_member_paths_are_rejected(tmp_path: Path, bad_path: str) -> None:
    archive = make_archive(
        tmp_path,
        {bad_path: b"malicious", "ml-latest-small/ratings.csv": b"rows"},
    )
    with pytest.raises(CustodyError) as caught:
        inspect_archive(archive)
    assert caught.value.code == "unsafe_member"
    assert bad_path not in str(caught.value)


def test_symlink_member_is_rejected(tmp_path: Path) -> None:
    archive_path = tmp_path / "symlink.zip"
    link = zipfile.ZipInfo("ml-latest-small/movies.csv")
    link.create_system = 3
    link.external_attr = (stat.S_IFLNK | 0o777) << 16
    with zipfile.ZipFile(archive_path, "w") as archive:
        archive.writestr(link, "../../outside")
        archive.writestr("ml-latest-small/ratings.csv", "rows")
    with pytest.raises(CustodyError, match="unsafe_member"):
        inspect_archive(archive_path)


def test_duplicate_member_is_rejected(tmp_path: Path) -> None:
    archive_path = tmp_path / "duplicate.zip"
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", UserWarning)
        with zipfile.ZipFile(archive_path, "w") as archive:
            archive.writestr("ml-latest-small/movies.csv", "first")
            archive.writestr("ml-latest-small/movies.csv", "second")
            archive.writestr("ml-latest-small/ratings.csv", "rows")
    with pytest.raises(CustodyError, match="duplicate_member"):
        inspect_archive(archive_path)


def test_missing_required_member_is_rejected(tmp_path: Path) -> None:
    archive = make_archive(tmp_path, {"ml-latest-small/movies.csv": b"only movies"})
    with pytest.raises(CustodyError, match="missing_required_member"):
        inspect_archive(archive)


def test_unexpected_member_is_rejected(tmp_path: Path) -> None:
    archive = make_archive(
        tmp_path,
        {
            "ml-latest-small/movies.csv": b"movies",
            "ml-latest-small/ratings.csv": b"ratings",
            "ml-latest-small/unreviewed.csv": b"extra",
        },
    )
    with pytest.raises(CustodyError, match="unexpected_member"):
        inspect_archive(archive)


@pytest.mark.parametrize(
    ("limit_name", "limit_value", "code"),
    [
        ("max_archive_bytes", 1, "archive_too_large"),
        ("max_member_bytes", 8, "member_too_large"),
        ("max_expanded_bytes", 8, "expanded_too_large"),
        ("max_members", 1, "too_many_members"),
    ],
)
def test_archive_limits_are_enforced(
    tmp_path: Path, limit_name: str, limit_value: int, code: str
) -> None:
    archive = make_archive(tmp_path)
    limits = replace(DEFAULT_LIMITS, **{limit_name: limit_value})
    with pytest.raises(CustodyError) as caught:
        inspect_archive(archive, limits=limits)
    assert caught.value.code == code


def test_invalid_zip_and_bad_pinned_hash_have_safe_codes(tmp_path: Path) -> None:
    archive = tmp_path / "not-a-zip.zip"
    archive.write_bytes(b"not a zip")
    with pytest.raises(CustodyError, match="invalid_archive"):
        inspect_archive(archive)
    with pytest.raises(CustodyError, match="invalid_pinned_hash"):
        inspect_archive(archive, expected_sha256="wrong")


def test_missing_archive_and_archive_symlink_are_rejected(tmp_path: Path) -> None:
    missing = tmp_path / "missing.zip"
    with pytest.raises(CustodyError, match="source_unavailable"):
        inspect_archive(missing)
    real_archive = make_archive(tmp_path)
    link = tmp_path / "link.zip"
    link.symlink_to(real_archive)
    with pytest.raises(CustodyError, match="unsafe_source_path"):
        inspect_archive(link)


def test_default_limits_are_the_reviewed_bounds() -> None:
    assert DEFAULT_LIMITS == ArchiveLimits(
        max_archive_bytes=50 * 1024 * 1024,
        max_expanded_bytes=250 * 1024 * 1024,
        max_member_bytes=100 * 1024 * 1024,
        max_members=20,
    )
