"""Custody-side archive guards. No network or filesystem writes on import/inspection."""

import hashlib
import io
import re
import stat
import zipfile
from dataclasses import dataclass
from pathlib import Path

ARCHIVE_ROOT = "ml-latest-small"
REQUIRED_MEMBERS = frozenset({"movies.csv", "ratings.csv"})
OPTIONAL_MEMBERS = frozenset({"links.csv", "tags.csv", "README.txt"})
ALLOWED_MEMBERS = REQUIRED_MEMBERS | OPTIONAL_MEMBERS
SHA256 = re.compile(r"[0-9a-f]{64}\Z")
CHUNK_SIZE = 1024 * 1024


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
