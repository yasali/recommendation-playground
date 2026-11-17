"""Synthetic archive guards only; no HTTP request or real MovieLens bytes."""

import asyncio
import hashlib
import stat
import warnings
import zipfile
from collections.abc import AsyncIterator
from dataclasses import replace
from pathlib import Path

import httpx
import pytest

from recommendation_playground.data.custody import (
    DEFAULT_DOWNLOAD_POLICY,
    DEFAULT_LIMITS,
    OFFICIAL_ZIP_URL,
    ArchiveLimits,
    CustodyError,
    DownloadError,
    DownloadPolicy,
    download_attempt,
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
