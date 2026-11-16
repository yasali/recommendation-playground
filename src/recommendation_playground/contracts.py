"""Immutable declaration contracts; they do not read files or prove artifact integrity."""

import hashlib
import json
from typing import Annotated, Literal, Self
from urllib.parse import urlsplit

from pydantic import AfterValidator, BaseModel, ConfigDict, Field, model_validator

PositiveId = Annotated[int, Field(strict=True, gt=0)]
NonNegative = Annotated[int, Field(strict=True, ge=0)]
SchemaVersion = Annotated[int, Field(strict=True, ge=1, le=1)]
Sha256 = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]


def _nonblank(value: str) -> str:
    if not value.strip():
        raise ValueError("text must not be blank")
    return value


NonBlank = Annotated[str, AfterValidator(_nonblank)]


def _relative_path(value: str) -> str:
    if "\\" in value or "\x00" in value or any(p in ("", ".", "..") for p in value.split("/")):
        raise ValueError("path must be normalized and relative")
    if ":" in value:
        raise ValueError("path must not contain a drive or scheme")
    return value


RelativePath = Annotated[NonBlank, AfterValidator(_relative_path)]


class Record(BaseModel):
    """Use immutable nested records/tuples; frozen alone does not freeze dicts/lists."""

    model_config = ConfigDict(
        strict=True, frozen=True, extra="forbid", allow_inf_nan=False, validate_default=True
    )


def canonical_json(value: Record | dict[str, object]) -> str:
    payload = value.model_dump(mode="json") if isinstance(value, Record) else value
    return json.dumps(
        payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False
    )


def content_hash(value: Record | dict[str, object]) -> str:
    return hashlib.sha256(canonical_json(value).encode("utf-8")).hexdigest()


class SourceMovie(Record):
    movie_id: PositiveId
    title: NonBlank
    genres: tuple[NonBlank, ...] = ()

    @model_validator(mode="after")
    def normalize_genres(self) -> Self:
        normalized = tuple(sorted(set(self.genres) - {"(no genres listed)"}))
        object.__setattr__(self, "genres", normalized)
        return self


class SourceRating(Record):
    user_id: PositiveId
    movie_id: PositiveId
    rating_half_stars: Annotated[int, Field(strict=True, ge=1, le=10)]
    timestamp: NonNegative


class ManifestMember(Record):
    path: RelativePath
    sha256: Sha256
    row_count: NonNegative


def _unique_members(members: tuple[ManifestMember, ...]) -> None:
    paths = tuple(member.path for member in members)
    if paths != tuple(sorted(set(paths))):
        raise ValueError("members must have unique paths sorted ascending")


class DatasetManifest(Record):
    """Custody-side acquisition declaration; not a sanitized development report."""

    schema_version: SchemaVersion = 1
    dataset_id: NonBlank
    source_url: NonBlank
    acquisition_utc: NonNegative
    archive_hash: Sha256
    members: tuple[ManifestMember, ...]
    notice_path: RelativePath
    notice_hash: Sha256
    parser_version: NonBlank
    rating_columns: tuple[NonBlank, ...]
    movie_columns: tuple[NonBlank, ...]
    rating_count: NonNegative
    movie_count: NonNegative
    audit_status: Literal["pending", "passed", "failed"]

    @model_validator(mode="after")
    def validate_declaration(self) -> Self:
        source = urlsplit(self.source_url)
        if source.scheme != "https" or not source.hostname or source.username or source.password:
            raise ValueError("source must be an HTTPS URL without credentials")
        _unique_members(self.members)
        return self


class PartitionSummary(Record):
    row_count: NonNegative
    min_timestamp: NonNegative | None
    max_timestamp: NonNegative | None
    sha256: Sha256

    @model_validator(mode="after")
    def validate_bounds(self) -> Self:
        _bounds(self.row_count, self.min_timestamp, self.max_timestamp)
        return self


def _bounds(count: int, lower: int | None, upper: int | None) -> None:
    if count == 0:
        if lower is not None or upper is not None:
            raise ValueError("empty partition requires null bounds")
    elif lower is None or upper is None or lower > upper:
        raise ValueError("nonempty partition requires ordered timestamp bounds")


class SplitManifest(Record):
    """Custody summary only; row disjointness/completeness need later data verification."""

    schema_version: SchemaVersion = 1
    split_id: NonBlank
    dataset_hash: Sha256
    t_dev: NonNegative
    t_final: NonNegative
    source_row_count: NonNegative
    approval_record: NonBlank
    policy_version: NonBlank
    cutoff_policy: Literal["fit_inclusive"] = "fit_inclusive"
    quantile_algorithm: Literal["nearest_rank"] = "nearest_rank"
    fit: PartitionSummary
    development: PartitionSummary
    final: PartitionSummary

    @model_validator(mode="after")
    def validate_windows(self) -> Self:
        if self.t_dev >= self.t_final:
            raise ValueError("development origin must precede final origin")
        total = sum(p.row_count for p in (self.fit, self.development, self.final))
        if self.source_row_count != total:
            raise ValueError("partition counts must sum to source row count")
        if self.fit.max_timestamp is not None and self.fit.max_timestamp > self.t_dev:
            raise ValueError("fit timestamps exceed origin")
        if self.development.min_timestamp is not None:
            if self.development.min_timestamp <= self.t_dev:
                raise ValueError("development labels must follow development origin")
        if self.development.max_timestamp is not None:
            if self.development.max_timestamp > self.t_final:
                raise ValueError("development labels exceed final origin")
        if self.final.min_timestamp is not None and self.final.min_timestamp <= self.t_final:
            raise ValueError("final labels must follow final origin")
        return self


class ExportManifest(Record):
    schema_version: SchemaVersion = 1
    export_id: NonBlank
    role: Literal["development_fit", "development_labels"]
    split_hash: Sha256
    origin: NonNegative
    window_end: NonNegative
    metadata_hash: Sha256
    row_count: NonNegative
    min_timestamp: NonNegative | None
    max_timestamp: NonNegative | None
    members: tuple[ManifestMember, ...]

    @model_validator(mode="after")
    def validate_phase(self) -> Self:
        _bounds(self.row_count, self.min_timestamp, self.max_timestamp)
        _unique_members(self.members)
        if self.origin >= self.window_end:
            raise ValueError("origin must precede development window end")
        if self.role == "development_fit":
            if self.max_timestamp is not None and self.max_timestamp > self.origin:
                raise ValueError("fit timestamps exceed origin")
        else:
            if self.min_timestamp is not None and self.min_timestamp <= self.origin:
                raise ValueError("development labels must follow origin")
            if self.max_timestamp is not None and self.max_timestamp > self.window_end:
                raise ValueError("development labels exceed window end")
        return self


class Snapshot(Record):
    schema_version: SchemaVersion = 1
    snapshot_id: NonBlank
    origin: NonNegative
    source_kind: Literal["movielens", "synthetic_fixture"]
    fit_hash: Sha256
    catalogue_hash: Sha256
    mapping_hash: Sha256
    profile_hash: Sha256
    split_hash: Sha256
    config_hash: Sha256
    fit_row_count: NonNegative
    catalogue_count: NonNegative
    max_fit_timestamp: NonNegative | None

    @model_validator(mode="after")
    def validate_fit(self) -> Self:
        if self.fit_row_count == 0:
            if self.max_fit_timestamp is not None or self.catalogue_count != 0:
                raise ValueError("empty fit requires null max and empty catalogue")
        else:
            if self.max_fit_timestamp is None or self.max_fit_timestamp > self.origin:
                raise ValueError("nonempty fit requires a maximum at or before origin")
            if not 1 <= self.catalogue_count <= self.fit_row_count:
                raise ValueError("catalogue size must be between one and fit row count")
        return self
