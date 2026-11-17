"""Custody-side archive guards. No network or filesystem writes on import/inspection."""

import asyncio
import hashlib
import io
import re
import stat
import zipfile
from dataclasses import dataclass
from pathlib import Path
from typing import BinaryIO
from urllib.parse import urljoin, urlsplit

import httpx

ARCHIVE_ROOT = "ml-latest-small"
REQUIRED_MEMBERS = frozenset({"movies.csv", "ratings.csv"})
OPTIONAL_MEMBERS = frozenset({"links.csv", "tags.csv", "README.txt"})
ALLOWED_MEMBERS = REQUIRED_MEMBERS | OPTIONAL_MEMBERS
SHA256 = re.compile(r"[0-9a-f]{64}\Z")
CHUNK_SIZE = 1024 * 1024
DOWNLOAD_CHUNK_SIZE = 64 * 1024
OFFICIAL_HOST = "files.grouplens.org"
OFFICIAL_ZIP_URL = "https://files.grouplens.org/datasets/movielens/ml-latest-small.zip"
OFFICIAL_NOTICE_URL = "https://files.grouplens.org/datasets/movielens/ml-latest-small-README.html"
ALLOWED_REMOTE_NAMES = frozenset({"ml-latest-small.zip", "ml-latest-small-README.html"})


@dataclass(frozen=True, slots=True)
class ArchiveLimits:
    max_archive_bytes: int = 50 * 1024 * 1024
    max_expanded_bytes: int = 250 * 1024 * 1024
    max_member_bytes: int = 100 * 1024 * 1024
    max_members: int = 20

    def __post_init__(self) -> None:
        if (
            min(
                self.max_archive_bytes,
                self.max_expanded_bytes,
                self.max_member_bytes,
                self.max_members,
            )
            <= 0
        ):
            raise ValueError("archive limits must be positive")


DEFAULT_LIMITS = ArchiveLimits()


@dataclass(frozen=True, slots=True)
class DownloadPolicy:
    connect_timeout: float = 10.0
    read_timeout: float = 30.0
    total_timeout: float = 120.0
    max_redirects: int = 3
    max_bytes: int = DEFAULT_LIMITS.max_archive_bytes

    def __post_init__(self) -> None:
        if min(self.connect_timeout, self.read_timeout, self.total_timeout) <= 0:
            raise ValueError("download timeouts must be positive")
        if self.max_redirects < 0 or self.max_bytes <= 0:
            raise ValueError("redirect and byte limits must be valid")


DEFAULT_DOWNLOAD_POLICY = DownloadPolicy()


@dataclass(frozen=True, slots=True)
class DownloadReceipt:
    source_url: str
    resolved_url: str
    sha256: str
    byte_count: int
    redirect_count: int


class DownloadError(ValueError):
    """Safe public failure code; no response body or local path is included."""

    def __init__(self, code: str, *, status_code: int | None = None):
        super().__init__(f"source download failed: {code}")
        self.code = code
        self.status_code = status_code


async def download_attempt(
    source_url: str,
    attempt_path: Path,
    *,
    policy: DownloadPolicy = DEFAULT_DOWNLOAD_POLICY,
    transport: httpx.AsyncBaseTransport | None = None,
) -> DownloadReceipt:
    """Write one bounded HTTPS attempt to a previously absent path; never publish it.

    The caller owns a fresh custody-side temporary directory. A failed attempt removes
    only the file this function created. It never retries or replaces a pinned source.
    """

    _validate_remote_url(source_url)
    if attempt_path.exists() or attempt_path.is_symlink():
        raise DownloadError("attempt_exists")
    created = False
    succeeded = False
    try:
        with attempt_path.open("xb") as output:
            created = True
            timeout = httpx.Timeout(
                connect=policy.connect_timeout,
                read=policy.read_timeout,
                write=policy.connect_timeout,
                pool=policy.connect_timeout,
            )
            async with httpx.AsyncClient(
                timeout=timeout,
                follow_redirects=False,
                trust_env=False,
                transport=transport,
            ) as client:
                receipt = await asyncio.wait_for(
                    _stream_one_source(client, source_url, output, policy),
                    timeout=policy.total_timeout,
                )
        succeeded = True
        return receipt
    except (TimeoutError, httpx.TimeoutException) as exc:
        raise DownloadError("timeout") from exc
    except httpx.HTTPError as exc:
        raise DownloadError("http_unavailable") from exc
    except OSError as exc:
        raise DownloadError("attempt_unavailable") from exc
    finally:
        if created and not succeeded:
            try:
                attempt_path.unlink(missing_ok=True)
            except OSError as exc:
                raise DownloadError("attempt_cleanup_failed") from exc


async def _stream_one_source(
    client: httpx.AsyncClient,
    source_url: str,
    output: BinaryIO,
    policy: DownloadPolicy,
) -> DownloadReceipt:
    current_url = source_url
    redirects = 0
    size = 0
    digest = hashlib.sha256()
    while True:
        async with client.stream(
            "GET", current_url, headers={"Accept-Encoding": "identity"}
        ) as response:
            if response.status_code in {301, 302, 303, 307, 308}:
                if redirects >= policy.max_redirects:
                    raise DownloadError("too_many_redirects")
                location = response.headers.get("location")
                if not location:
                    raise DownloadError("invalid_redirect")
                current_url = urljoin(current_url, location)
                _validate_remote_url(current_url)
                redirects += 1
                continue
            if response.status_code != 200:
                raise DownloadError("http_status", status_code=response.status_code)
            if response.headers.get("content-encoding", "identity").lower() != "identity":
                raise DownloadError("encoded_response")
            declared_length = response.headers.get("content-length")
            if declared_length is not None:
                if not declared_length.isascii() or not declared_length.isdecimal():
                    raise DownloadError("invalid_length")
                if int(declared_length) > policy.max_bytes:
                    raise DownloadError("download_too_large")
            async for chunk in response.aiter_raw(chunk_size=DOWNLOAD_CHUNK_SIZE):
                size += len(chunk)
                if size > policy.max_bytes:
                    raise DownloadError("download_too_large")
                output.write(chunk)
                digest.update(chunk)
            if declared_length is not None and size != int(declared_length):
                raise DownloadError("length_mismatch")
            return DownloadReceipt(
                source_url=source_url,
                resolved_url=current_url,
                sha256=digest.hexdigest(),
                byte_count=size,
                redirect_count=redirects,
            )


def _validate_remote_url(url: str) -> None:
    parsed = urlsplit(url)
    try:
        port = parsed.port
    except ValueError as exc:
        raise DownloadError("unsafe_url") from exc
    if (
        parsed.scheme != "https"
        or parsed.hostname != OFFICIAL_HOST
        or port not in {None, 443}
        or parsed.username is not None
        or parsed.password is not None
        or parsed.query
        or parsed.fragment
        or parsed.path.rsplit("/", 1)[-1] not in ALLOWED_REMOTE_NAMES
        or parsed.path.rsplit("/", 1)[0] != "/datasets/movielens"
    ):
        raise DownloadError("unsafe_url")


class CustodyError(ValueError):
    """Safe public error; archive paths and row contents are never in the message."""

    def __init__(self, code: str):
        super().__init__(f"custody inspection failed: {code}")
        self.code = code


@dataclass(frozen=True, slots=True)
class ArchiveMember:
    path: str
    sha256: str
    byte_count: int


@dataclass(frozen=True, slots=True)
class ArchiveInspection:
    archive_sha256: str
    archive_byte_count: int
    expanded_byte_count: int
    members: tuple[ArchiveMember, ...]


def inspect_archive(
    archive_path: Path,
    *,
    expected_sha256: str | None = None,
    limits: ArchiveLimits = DEFAULT_LIMITS,
) -> ArchiveInspection:
    """Hash and stream-check a ZIP before any extraction or publication.

    A pinned-hash mismatch rejects the new bytes without modifying a published source.
    The caller must repeat this inspection on its own fresh download attempt.
    """

    if expected_sha256 is not None and SHA256.fullmatch(expected_sha256) is None:
        raise CustodyError("invalid_pinned_hash")
    if archive_path.is_symlink():
        raise CustodyError("unsafe_source_path")
    try:
        archive_size = archive_path.stat().st_size
        if archive_size > limits.max_archive_bytes:
            raise CustodyError("archive_too_large")
        archive_bytes = bytearray()
        with archive_path.open("rb") as stream:
            while chunk := stream.read(CHUNK_SIZE):
                archive_bytes.extend(chunk)
                if len(archive_bytes) > limits.max_archive_bytes:
                    raise CustodyError("archive_too_large")
    except OSError as exc:
        raise CustodyError("source_unavailable") from exc
    archive_sha256 = hashlib.sha256(archive_bytes).hexdigest()
    if expected_sha256 is not None and archive_sha256 != expected_sha256:
        raise CustodyError("source_changed")

    try:
        with zipfile.ZipFile(io.BytesIO(archive_bytes)) as archive:
            infos = archive.infolist()
            if len(infos) > limits.max_members:
                raise CustodyError("too_many_members")
            seen_paths: set[str] = set()
            files: list[ArchiveMember] = []
            expanded = 0
            for info in infos:
                member_path = _validated_member_path(info)
                if member_path in seen_paths:
                    raise CustodyError("duplicate_member")
                seen_paths.add(member_path)
                if info.is_dir():
                    continue
                if info.file_size > limits.max_member_bytes:
                    raise CustodyError("member_too_large")
                if expanded + info.file_size > limits.max_expanded_bytes:
                    raise CustodyError("expanded_too_large")
                member_hash = hashlib.sha256()
                actual_size = 0
                with archive.open(info) as source:
                    while chunk := source.read(CHUNK_SIZE):
                        actual_size += len(chunk)
                        expanded += len(chunk)
                        if actual_size > limits.max_member_bytes:
                            raise CustodyError("member_too_large")
                        if expanded > limits.max_expanded_bytes:
                            raise CustodyError("expanded_too_large")
                        member_hash.update(chunk)
                if actual_size != info.file_size:
                    raise CustodyError("invalid_archive")
                files.append(
                    ArchiveMember(
                        path=member_path,
                        sha256=member_hash.hexdigest(),
                        byte_count=actual_size,
                    )
                )
            present = {member.path.rsplit("/", 1)[-1] for member in files}
            if not REQUIRED_MEMBERS <= present:
                raise CustodyError("missing_required_member")
            return ArchiveInspection(
                archive_sha256=archive_sha256,
                archive_byte_count=len(archive_bytes),
                expanded_byte_count=expanded,
                members=tuple(sorted(files, key=lambda member: member.path)),
            )
    except (zipfile.BadZipFile, zipfile.LargeZipFile, RuntimeError, EOFError) as exc:
        raise CustodyError("invalid_archive") from exc


def _validated_member_path(info: zipfile.ZipInfo) -> str:
    raw = info.filename
    if "\\" in raw or "\x00" in raw or raw.startswith("/"):
        raise CustodyError("unsafe_member")
    parts = raw.removesuffix("/").split("/")
    if any(part in {"", ".", ".."} for part in parts) or parts[0] != ARCHIVE_ROOT:
        raise CustodyError("unsafe_member")
    mode = stat.S_IFMT(info.external_attr >> 16)
    if mode not in {0, stat.S_IFREG, stat.S_IFDIR}:
        raise CustodyError("unsafe_member")
    if info.flag_bits & 0x1:
        raise CustodyError("encrypted_member")
    if info.compress_type not in {zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED}:
        raise CustodyError("unsupported_compression")
    if info.is_dir():
        if len(parts) != 1 or mode == stat.S_IFREG:
            raise CustodyError("unsafe_member")
    elif len(parts) != 2 or parts[1] not in ALLOWED_MEMBERS or mode == stat.S_IFDIR:
        raise CustodyError("unexpected_member")
    return "/".join(parts)
