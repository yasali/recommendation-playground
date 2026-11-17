"""Synthetic archive guards only; no HTTP request or real MovieLens bytes."""

import asyncio
import hashlib
import json
import stat
import warnings
import zipfile
from collections.abc import AsyncIterator
from dataclasses import replace
from pathlib import Path

import httpx
import pytest
from typer.testing import CliRunner

from recommendation_playground import cli
from recommendation_playground.cli import app
from recommendation_playground.contracts import DatasetManifest
from recommendation_playground.data.audit import AuditError
from recommendation_playground.data.custody import (
    DATASET_ID,
    DEFAULT_DOWNLOAD_POLICY,
    DEFAULT_LIMITS,
    OFFICIAL_NOTICE_URL,
    OFFICIAL_ZIP_URL,
    ArchiveLimits,
    CustodyError,
    DownloadError,
    DownloadPolicy,
    DownloadReceipt,
    acquire_source,
    download_attempt,
    inspect_archive,
    publish_custody_source,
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


class BytesStream(httpx.AsyncByteStream):
    def __init__(self, payload: bytes):
        self.payload = payload

    async def __aiter__(self) -> AsyncIterator[bytes]:
        yield self.payload


def test_mock_download_writes_one_new_attempt_and_actual_hash(tmp_path: Path) -> None:
    payload = b"invented archive bytes"
    calls = 0

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        assert str(request.url) == OFFICIAL_ZIP_URL
        return httpx.Response(200, stream=BytesStream(payload))

    attempt = tmp_path / "attempt.zip"
    receipt = asyncio.run(
        download_attempt(OFFICIAL_ZIP_URL, attempt, transport=httpx.MockTransport(handler))
    )
    assert calls == 1
    assert attempt.read_bytes() == payload
    assert receipt.sha256 == hashlib.sha256(payload).hexdigest()
    assert (receipt.byte_count, receipt.redirect_count) == (len(payload), 0)


def test_same_host_redirect_is_followed_at_most_three_times(tmp_path: Path) -> None:
    calls = 0

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        if calls == 1:
            return httpx.Response(302, headers={"Location": OFFICIAL_ZIP_URL})
        return httpx.Response(200, stream=BytesStream(b"approved second response"))

    attempt = tmp_path / "redirect.zip"
    receipt = asyncio.run(
        download_attempt(OFFICIAL_ZIP_URL, attempt, transport=httpx.MockTransport(handler))
    )
    assert calls == 2
    assert receipt.redirect_count == 1

    def loop_handler(request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        return httpx.Response(302, headers={"Location": OFFICIAL_ZIP_URL})

    calls = 0
    failed = tmp_path / "loop.zip"
    with pytest.raises(DownloadError, match="too_many_redirects"):
        asyncio.run(
            download_attempt(OFFICIAL_ZIP_URL, failed, transport=httpx.MockTransport(loop_handler))
        )
    assert calls == 4
    assert not failed.exists()


def test_cross_host_redirect_is_rejected_before_second_request(tmp_path: Path) -> None:
    calls = 0

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        return httpx.Response(302, headers={"Location": "https://example.org/file.zip"})

    attempt = tmp_path / "cross-host.zip"
    with pytest.raises(DownloadError, match="unsafe_url"):
        asyncio.run(
            download_attempt(OFFICIAL_ZIP_URL, attempt, transport=httpx.MockTransport(handler))
        )
    assert calls == 1
    assert not attempt.exists()


@pytest.mark.parametrize("status", [404, 429, 500])
def test_http_failure_is_not_retried_or_published(tmp_path: Path, status: int) -> None:
    calls = 0

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        return httpx.Response(status, content=b"private error body")

    attempt = tmp_path / "failed.zip"
    with pytest.raises(DownloadError) as caught:
        asyncio.run(
            download_attempt(OFFICIAL_ZIP_URL, attempt, transport=httpx.MockTransport(handler))
        )
    assert caught.value.code == "http_status"
    assert caught.value.status_code == status
    assert "private error body" not in str(caught.value)
    assert calls == 1
    assert not attempt.exists()


@pytest.mark.parametrize(
    ("headers", "payload", "code"),
    [
        ({"Content-Length": "20"}, b"short", "length_mismatch"),
        ({"Content-Encoding": "gzip"}, b"opaque", "encoded_response"),
        ({"Content-Length": "bogus"}, b"opaque", "invalid_length"),
    ],
)
def test_invalid_http_body_metadata_is_rejected(
    tmp_path: Path, headers: dict[str, str], payload: bytes, code: str
) -> None:
    transport = httpx.MockTransport(
        lambda request: httpx.Response(200, headers=headers, stream=BytesStream(payload))
    )
    attempt = tmp_path / "bad-body.zip"
    with pytest.raises(DownloadError) as caught:
        asyncio.run(download_attempt(OFFICIAL_ZIP_URL, attempt, transport=transport))
    assert caught.value.code == code
    assert not attempt.exists()


def test_declared_and_streamed_size_are_capped(tmp_path: Path) -> None:
    policy = replace(DEFAULT_DOWNLOAD_POLICY, max_bytes=4)
    declared = httpx.MockTransport(
        lambda request: httpx.Response(
            200, headers={"Content-Length": "9"}, stream=BytesStream(b"123456789")
        )
    )
    attempt = tmp_path / "declared.zip"
    with pytest.raises(DownloadError, match="download_too_large"):
        asyncio.run(download_attempt(OFFICIAL_ZIP_URL, attempt, policy=policy, transport=declared))
    assert not attempt.exists()

    streamed = httpx.MockTransport(
        lambda request: httpx.Response(200, stream=BytesStream(b"12345"))
    )
    with pytest.raises(DownloadError, match="download_too_large"):
        asyncio.run(download_attempt(OFFICIAL_ZIP_URL, attempt, policy=policy, transport=streamed))
    assert not attempt.exists()


class SlowStream(httpx.AsyncByteStream):
    async def __aiter__(self) -> AsyncIterator[bytes]:
        await asyncio.sleep(0.05)
        yield b"late"


def test_total_deadline_and_read_timeout_fail_without_partial_file(tmp_path: Path) -> None:
    policy = replace(DEFAULT_DOWNLOAD_POLICY, total_timeout=0.001)
    slow = httpx.MockTransport(lambda request: httpx.Response(200, stream=SlowStream()))
    attempt = tmp_path / "slow.zip"
    with pytest.raises(DownloadError, match="timeout"):
        asyncio.run(download_attempt(OFFICIAL_ZIP_URL, attempt, policy=policy, transport=slow))
    assert not attempt.exists()

    def timeout_handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ReadTimeout("synthetic inactivity", request=request)

    with pytest.raises(DownloadError, match="timeout"):
        asyncio.run(
            download_attempt(
                OFFICIAL_ZIP_URL, attempt, transport=httpx.MockTransport(timeout_handler)
            )
        )
    assert not attempt.exists()


@pytest.mark.parametrize(
    "url",
    [
        "http://files.grouplens.org/datasets/movielens/ml-latest-small.zip",
        "https://example.org/datasets/movielens/ml-latest-small.zip",
        "https://user:secret@files.grouplens.org/datasets/movielens/ml-latest-small.zip",
        OFFICIAL_ZIP_URL + "?token=secret",
    ],
)
def test_unsafe_source_url_is_rejected_without_file(tmp_path: Path, url: str) -> None:
    attempt = tmp_path / "unsafe.zip"
    with pytest.raises(DownloadError, match="unsafe_url"):
        asyncio.run(download_attempt(url, attempt))
    assert not attempt.exists()


def test_existing_attempt_is_not_replaced(tmp_path: Path) -> None:
    attempt = tmp_path / "existing.zip"
    attempt.write_bytes(b"pinned")
    with pytest.raises(DownloadError, match="attempt_exists"):
        asyncio.run(download_attempt(OFFICIAL_ZIP_URL, attempt))
    assert attempt.read_bytes() == b"pinned"


def test_download_defaults_match_reviewed_bounds() -> None:
    assert DEFAULT_DOWNLOAD_POLICY == DownloadPolicy(
        connect_timeout=10,
        read_timeout=30,
        total_timeout=120,
        max_redirects=3,
        max_bytes=50 * 1024 * 1024,
    )


def receipt(url: str, path: Path) -> DownloadReceipt:
    payload = path.read_bytes()
    return DownloadReceipt(
        source_url=url,
        resolved_url=url,
        sha256=hashlib.sha256(payload).hexdigest(),
        byte_count=len(payload),
        redirect_count=0,
    )


def source_attempts(tmp_path: Path) -> tuple[Path, DownloadReceipt, Path, DownloadReceipt]:
    archive = make_archive(tmp_path)
    notice = tmp_path / "notice.html"
    notice.write_bytes(b"synthetic source notice for a custody test")
    return (
        archive,
        receipt(OFFICIAL_ZIP_URL, archive),
        notice,
        receipt(OFFICIAL_NOTICE_URL, notice),
    )


def test_synthetic_source_is_audited_and_atomically_published(tmp_path: Path) -> None:
    archive, archive_receipt, notice, notice_receipt = source_attempts(tmp_path)
    manifest = publish_custody_source(
        tmp_path, archive, archive_receipt, notice, notice_receipt, acquisition_utc=1000
    )
    published = tmp_path / DATASET_ID
    assert manifest.audit_status == "passed"
    assert (manifest.movie_count, manifest.rating_count, manifest.acquisition_utc) == (1, 1, 1000)
    assert manifest.archive_hash == archive_receipt.sha256
    assert manifest.notice_hash == notice_receipt.sha256
    assert [(member.path, member.row_count) for member in manifest.members] == [
        ("ml-latest-small/movies.csv", 1),
        ("ml-latest-small/ratings.csv", 1),
    ]
    assert (published / "source.zip").read_bytes() == archive.read_bytes()
    assert (published / "source-notice.html").read_bytes() == notice.read_bytes()
    assert (published / "ml-latest-small" / "movies.csv").is_file()
    assert (published / "manifest.json").is_file()
    assert not list(tmp_path.glob(f".{DATASET_ID}*"))


def test_same_pinned_bytes_are_reused_without_overwrite(tmp_path: Path) -> None:
    attempts = source_attempts(tmp_path)
    first = publish_custody_source(tmp_path, *attempts, acquisition_utc=1000)
    manifest_path = tmp_path / DATASET_ID / "manifest.json"
    first_bytes = manifest_path.read_bytes()
    second = publish_custody_source(tmp_path, *attempts, acquisition_utc=2000)
    assert second == first
    assert manifest_path.read_bytes() == first_bytes


@pytest.mark.parametrize("changed_part", ["archive", "notice"])
def test_changed_pinned_bytes_are_refused_without_replacement(
    tmp_path: Path, changed_part: str
) -> None:
    archive, archive_receipt, notice, notice_receipt = source_attempts(tmp_path)
    publish_custody_source(tmp_path, archive, archive_receipt, notice, notice_receipt)
    published_manifest = tmp_path / DATASET_ID / "manifest.json"
    original = published_manifest.read_bytes()
    if changed_part == "archive":
        changed = make_archive(
            tmp_path,
            {
                "ml-latest-small/movies.csv": b"movieId,title,genres\n1,New,Drama\n",
                "ml-latest-small/ratings.csv": b"userId,movieId,rating,timestamp\n1,1,4.0,100\n",
            },
            name="changed.zip",
        )
        archive, archive_receipt = changed, receipt(OFFICIAL_ZIP_URL, changed)
    else:
        notice.write_bytes(b"changed synthetic notice")
        notice_receipt = receipt(OFFICIAL_NOTICE_URL, notice)
    with pytest.raises(CustodyError, match="source_changed"):
        publish_custody_source(tmp_path, archive, archive_receipt, notice, notice_receipt)
    assert published_manifest.read_bytes() == original


def test_failed_audit_leaves_no_published_or_staging_source(tmp_path: Path) -> None:
    archive = make_archive(
        tmp_path,
        {
            "ml-latest-small/movies.csv": b"movieId,title,genres\n1,Film,Drama\n",
            "ml-latest-small/ratings.csv": b"userId,movieId,rating,timestamp\n1,99,4.0,100\n",
        },
    )
    notice = tmp_path / "notice.html"
    notice.write_bytes(b"synthetic notice")
    with pytest.raises(AuditError, match="missing_movie_reference"):
        publish_custody_source(
            tmp_path,
            archive,
            receipt(OFFICIAL_ZIP_URL, archive),
            notice,
            receipt(OFFICIAL_NOTICE_URL, notice),
        )
    assert not (tmp_path / DATASET_ID).exists()
    assert not list(tmp_path.glob(f".{DATASET_ID}*"))


def test_existing_lock_is_preserved_and_blocks_publication(tmp_path: Path) -> None:
    attempts = source_attempts(tmp_path)
    lock = tmp_path / f".{DATASET_ID}.lock"
    lock.write_text("other attempt", encoding="utf-8")
    with pytest.raises(CustodyError, match="custody_busy"):
        publish_custody_source(tmp_path, *attempts)
    assert lock.read_text(encoding="utf-8") == "other attempt"
    assert not (tmp_path / DATASET_ID).exists()


def test_tampered_pinned_member_is_rejected(tmp_path: Path) -> None:
    attempts = source_attempts(tmp_path)
    publish_custody_source(tmp_path, *attempts)
    movie_path = tmp_path / DATASET_ID / "ml-latest-small" / "movies.csv"
    movie_path.write_bytes(b"tampered")
    with pytest.raises(CustodyError, match="pinned_source_invalid"):
        publish_custody_source(tmp_path, *attempts)


def test_project_directory_cannot_be_custody_root(tmp_path: Path) -> None:
    attempts = source_attempts(tmp_path)
    project_root = Path(__file__).resolve().parents[2]
    with pytest.raises(CustodyError, match="custody_inside_project"):
        publish_custody_source(project_root, *attempts)


def test_data_help_is_explicit_and_has_no_source_side_effects(tmp_path: Path) -> None:
    runner = CliRunner()
    result = runner.invoke(app, ["data", "acquire", "--help"])
    assert result.exit_code == 0
    assert "--custody-root" in result.stdout
    assert "--source" in result.stdout
    assert list(tmp_path.iterdir()) == []


def test_cli_acquire_and_audit_use_mocked_source_and_safe_summary(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    archive, _, notice, _ = source_attempts(tmp_path)
    archive_bytes = archive.read_bytes()
    notice_bytes = notice.read_bytes()
    calls: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        url = str(request.url)
        calls.append(url)
        payload = archive_bytes if url == OFFICIAL_ZIP_URL else notice_bytes
        return httpx.Response(200, stream=BytesStream(payload))

    async def mocked_acquire(root: Path) -> DatasetManifest:
        return await acquire_source(root, transport=httpx.MockTransport(handler))

    monkeypatch.setattr(cli, "acquire_source", mocked_acquire)
    runner = CliRunner()
    acquired = runner.invoke(
        app,
        [
            "data",
            "acquire",
            "--source",
            DATASET_ID,
            "--custody-root",
            str(tmp_path),
            "--json",
        ],
    )
    assert acquired.exit_code == 0, acquired.output
    assert calls == [OFFICIAL_ZIP_URL, OFFICIAL_NOTICE_URL]
    report = json.loads(acquired.stdout)
    assert report["audit_status"] == "passed"
    assert report["rating_count"] == 1
    manifest_path = tmp_path / DATASET_ID / "manifest.json"
    assert report["manifest_path"] == str(manifest_path)

    summary_path = tmp_path / "safe-summary.json"
    audited = runner.invoke(
        app,
        [
            "data",
            "audit",
            "--manifest",
            str(manifest_path),
            "--summary-out",
            str(summary_path),
            "--json",
        ],
    )
    assert audited.exit_code == 0, audited.output
    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    assert summary["summary"]["rating_count"] == 1
    assert "Film" not in audited.stdout
    assert "user_id" not in audited.stdout
    assert summary["summary"]["sparsity"] == 0.0


def test_cli_rejects_bad_source_before_network(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    async def forbidden_acquire(root: Path) -> object:
        raise AssertionError("network path must not run")

    monkeypatch.setattr(cli, "acquire_source", forbidden_acquire)
    result = CliRunner().invoke(
        app,
        ["data", "acquire", "--source", "other", "--custody-root", str(tmp_path), "--json"],
    )
    assert result.exit_code == 2
    assert result.stdout == ""
    assert json.loads(result.stderr)["code"] == "unsupported_source"


def test_cli_audit_does_not_replace_existing_summary(tmp_path: Path) -> None:
    attempts = source_attempts(tmp_path)
    publish_custody_source(tmp_path, *attempts)
    summary_path = tmp_path / "safe-summary.json"
    summary_path.write_text("old", encoding="utf-8")
    result = CliRunner().invoke(
        app,
        [
            "data",
            "audit",
            "--manifest",
            str(tmp_path / DATASET_ID / "manifest.json"),
            "--summary-out",
            str(summary_path),
            "--json",
        ],
    )
    assert result.exit_code == 2
    assert summary_path.read_text(encoding="utf-8") == "old"


def test_cli_audit_does_not_write_inside_pinned_source(tmp_path: Path) -> None:
    attempts = source_attempts(tmp_path)
    publish_custody_source(tmp_path, *attempts)
    pinned = tmp_path / DATASET_ID
    result = CliRunner().invoke(
        app,
        [
            "data",
            "audit",
            "--manifest",
            str(pinned / "manifest.json"),
            "--summary-out",
            str(pinned / "safe-summary.json"),
            "--json",
        ],
    )
    assert result.exit_code == 2
    assert json.loads(result.stderr)["code"] == "invalid_summary_path"
    assert not (pinned / "safe-summary.json").exists()


def test_failed_acquisition_retains_custody_only_failure_record(tmp_path: Path) -> None:
    archive, _, _, _ = source_attempts(tmp_path)

    def handler(request: httpx.Request) -> httpx.Response:
        if str(request.url) == OFFICIAL_ZIP_URL:
            return httpx.Response(200, stream=BytesStream(archive.read_bytes()))
        return httpx.Response(404, stream=BytesStream(b"private response body"))

    with pytest.raises(DownloadError, match="http_status"):
        asyncio.run(acquire_source(tmp_path, transport=httpx.MockTransport(handler)))
    assert not (tmp_path / DATASET_ID).exists()
    attempts = list(tmp_path.glob(f".{DATASET_ID}-download-*"))
    assert len(attempts) == 1
    failure = json.loads((attempts[0] / "failure.json").read_text(encoding="utf-8"))
    assert failure == {"code": "http_status"}
