"""Independent boundary examples for source records and manifest declarations."""

import json

import pytest
from pydantic import ValidationError

from recommendation_playground.contracts import (
    DatasetManifest,
    ExportManifest,
    ManifestMember,
    PartitionSummary,
    Snapshot,
    SourceMovie,
    SourceRating,
    SplitManifest,
    canonical_json,
    content_hash,
)

HASH = "a" * 64
MEMBER = {"path": "ratings.jsonl", "sha256": HASH, "row_count": 1}


def export(**changes: object) -> ExportManifest:
    fields = {
        "export_id": "dev-1",
        "role": "development_fit",
        "split_hash": HASH,
        "origin": 100,
        "window_end": 200,
        "metadata_hash": HASH,
        "row_count": 1,
        "min_timestamp": 100,
        "max_timestamp": 100,
        "members": [MEMBER],
    }
    fields.update(changes)
    return ExportManifest.model_validate_json(json.dumps(fields))


@pytest.mark.parametrize("bad_id", [True, "1", 1.0, 0, -1])
def test_source_ids_are_strict_positive_integers(bad_id: object) -> None:
    with pytest.raises(ValidationError):
        SourceRating.model_validate(
            {"user_id": bad_id, "movie_id": 2, "rating_half_stars": 8, "timestamp": 100}
        )


@pytest.mark.parametrize("rating", [True, 0, 11, 4.5, float("nan"), float("inf")])
def test_rating_units_reject_invalid_values(rating: object) -> None:
    with pytest.raises(ValidationError):
        SourceRating.model_validate(
            {"user_id": 1, "movie_id": 2, "rating_half_stars": rating, "timestamp": 100}
        )


def test_movie_normalization_and_frozen_collections() -> None:
    movie = SourceMovie(movie_id=1, title="Example", genres=("(no genres listed)",))
    assert movie.genres == ()
    with pytest.raises(ValidationError):
        movie.title = "changed"
    with pytest.raises(ValidationError):
        SourceMovie(movie_id=1, title=" ", genres=())
    with pytest.raises(ValidationError):
        SourceMovie.model_validate({"movie_id": 1, "title": "Example", "invented": 3})


def test_canonical_bytes_are_independently_specified() -> None:
    movie = SourceMovie(movie_id=7, title="Été", genres=("Drama", "Comedy", "Drama"))
    expected = '{"genres":["Comedy","Drama"],"movie_id":7,"title":"Été"}'
    assert canonical_json(movie) == expected
    # Published SHA-256 of the UTF-8 bytes of an empty JSON object, independent of our helper.
    assert content_hash({}) == "44136fa355b3678a1146ad16f7e8649e94fb4fc21fe77e8310c060f61caaff8a"
    assert SourceMovie.model_validate_json(expected) == movie
    with pytest.raises(ValueError):
        canonical_json({"invalid": float("nan")})


@pytest.mark.parametrize("path", ["/absolute", "../escape", "a/../b", "a//b", "a\\b", "./a"])
def test_manifest_paths_are_normal_relative_paths(path: str) -> None:
    with pytest.raises(ValidationError):
        ManifestMember(path=path, sha256=HASH, row_count=1)


def test_fit_accepts_exact_origin_but_rejects_future() -> None:
    assert export().max_timestamp == 100
    with pytest.raises(ValidationError, match="fit timestamps exceed origin"):
        export(max_timestamp=101)


def test_development_labels_use_open_lower_closed_upper_bound() -> None:
    assert export(role="development_labels", min_timestamp=101, max_timestamp=200)
    for lower, upper in [(100, 150), (101, 201)]:
        with pytest.raises(ValidationError):
            export(role="development_labels", min_timestamp=lower, max_timestamp=upper)


@pytest.mark.parametrize("role", ["final_labels", "final_fit", "unknown"])
def test_exports_reject_other_phases(role: str) -> None:
    with pytest.raises(ValidationError):
        export(role=role)


def test_empty_bounds_and_inconsistent_declarations() -> None:
    assert export(row_count=0, min_timestamp=None, max_timestamp=None)
    for changes in [
        {"row_count": 0},
        {"min_timestamp": None},
        {"min_timestamp": 101, "max_timestamp": 100},
        {"origin": True},
        {"window_end": 100},
        {"schema_version": True},
        {"schema_version": 2},
        {"members": [MEMBER, MEMBER]},
        {"split_hash": "A" * 64},
    ]:
        with pytest.raises(ValidationError):
            export(**changes)


def test_partition_count_cannot_be_negative() -> None:
    # Row-key uniqueness needs actual rows (T005); summaries validate only bounds and counts.
    with pytest.raises(ValidationError):
        PartitionSummary(row_count=-1, min_timestamp=None, max_timestamp=None, sha256=HASH)


def test_split_checks_order_counts_and_all_three_windows() -> None:
    fields = {
        "split_id": "split-1",
        "dataset_hash": HASH,
        "t_dev": 100,
        "t_final": 200,
        "source_row_count": 3,
        "approval_record": "learner-approved-origin-record",
        "policy_version": "1",
        "fit": {"row_count": 1, "min_timestamp": 100, "max_timestamp": 100, "sha256": HASH},
        "development": {"row_count": 1, "min_timestamp": 101, "max_timestamp": 200, "sha256": HASH},
        "final": {"row_count": 1, "min_timestamp": 201, "max_timestamp": 201, "sha256": HASH},
    }
    split = SplitManifest.model_validate_json(json.dumps(fields))
    assert split.fit.max_timestamp == split.t_dev
    for changes in [{"t_final": 100}, {"source_row_count": 4}, {"t_dev": 101}]:
        with pytest.raises(ValidationError):
            SplitManifest.model_validate_json(json.dumps(fields | changes))


def test_snapshot_empty_and_future_fit() -> None:
    fields = {
        "snapshot_id": "snapshot-1",
        "origin": 100,
        "source_kind": "synthetic_fixture",
        "fit_hash": HASH,
        "catalogue_hash": HASH,
        "mapping_hash": HASH,
        "profile_hash": HASH,
        "split_hash": HASH,
        "config_hash": HASH,
        "fit_row_count": 0,
        "catalogue_count": 0,
        "max_fit_timestamp": None,
    }
    assert Snapshot.model_validate_json(json.dumps(fields)).max_fit_timestamp is None
    for changes in [
        {"catalogue_count": 1},
        {"fit_row_count": 1},
        {"fit_row_count": 1, "catalogue_count": 1, "max_fit_timestamp": 101},
    ]:
        with pytest.raises(ValidationError):
            Snapshot.model_validate_json(json.dumps(fields | changes))


def test_dataset_declaration_requires_notice_and_https_source() -> None:
    fields = {
        "dataset_id": "fixture",
        "source_url": "https://example.org/fixture.zip",
        "acquisition_utc": 100,
        "archive_hash": HASH,
        "members": [MEMBER],
        "notice_path": "README.txt",
        "notice_hash": HASH,
        "parser_version": "1",
        "rating_columns": ["userId", "movieId", "rating", "timestamp"],
        "movie_columns": ["movieId", "title", "genres"],
        "rating_count": 1,
        "movie_count": 1,
        "audit_status": "passed",
    }
    assert DatasetManifest.model_validate_json(json.dumps(fields)).rating_count == 1
    for changes in [{"source_url": "http://example.org/a"}, {"notice_hash": "bad"}]:
        with pytest.raises(ValidationError):
            DatasetManifest.model_validate_json(json.dumps(fields | changes))
