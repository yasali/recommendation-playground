"""Custody-side CSV audit. The returned rows are not a development export."""

import csv
import re
from collections import Counter
from collections.abc import Iterator
from dataclasses import dataclass, field
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Literal

from recommendation_playground.contracts import SourceMovie, SourceRating

MOVIE_COLUMNS = ("movieId", "title", "genres")
RATING_COLUMNS = ("userId", "movieId", "rating", "timestamp")
ASCII_INTEGER = re.compile(r"[0-9]+\Z")
ASCII_DECIMAL = re.compile(r"[0-9]+(?:\.[0-9]+)?\Z")
FileKind = Literal["movies", "ratings"]


@dataclass(frozen=True, slots=True)
class AuditDiagnostic:
    """Detailed failing source location; keep in the learner's custody context."""

    file_kind: FileKind
    row_number: int
    field: str
    raw_value: str | None = None


class AuditError(ValueError):
    """String form is safe for ordinary diagnostics; detail is custody-only."""

    def __init__(self, code: str, diagnostic: AuditDiagnostic):
        super().__init__(f"source audit failed: {code}")
        self.code = code
        self.diagnostic = diagnostic


@dataclass(frozen=True, slots=True)
class AuditSummary:
    """Aggregate-only information; no user IDs, movie IDs, titles or individual ratings."""

    movie_count: int
    rating_count: int
    user_count: int
    unrated_movie_count: int
    min_timestamp: int | None
    max_timestamp: int | None
    rating_half_star_histogram: tuple[tuple[int, int], ...]
    user_activity_histogram: tuple[tuple[int, int], ...]
    movie_activity_histogram: tuple[tuple[int, int], ...]
    possible_user_movie_pairs: int
    sparsity: float | None


@dataclass(frozen=True, slots=True)
class AuditedSource:
    """Full records stay in custody; only ``summary`` may enter normal reports."""

    movies: tuple[SourceMovie, ...] = field(repr=False)
    ratings: tuple[SourceRating, ...] = field(repr=False)
    summary: AuditSummary


def audit_source(movies_path: Path, ratings_path: Path) -> AuditedSource:
    """Audit the complete source without choosing a cutoff or exporting phase rows."""

    movies: list[SourceMovie] = []
    movie_ids: set[int] = set()
    for line, cells in _csv_rows(movies_path, MOVIE_COLUMNS, "movies"):
        movie_id = _integer(cells[0], "movies", line, "movieId", positive=True)
        if movie_id in movie_ids:
            raise _error("duplicate_movie", "movies", line, "movieId", cells[0])
        title = cells[1]
        if not title.strip():
            raise _error("invalid_title", "movies", line, "title", title)
        raw_genres = cells[2]
        if raw_genres == "(no genres listed)":
            genres: tuple[str, ...] = ()
        else:
            genres = tuple(raw_genres.split("|"))
            if any(not genre.strip() for genre in genres):
                raise _error("invalid_genres", "movies", line, "genres", raw_genres)
        movies.append(SourceMovie(movie_id=movie_id, title=title, genres=genres))
        movie_ids.add(movie_id)

    ratings: list[SourceRating] = []
    rating_keys: set[tuple[int, int]] = set()
    users: set[int] = set()
    rating_counts: Counter[int] = Counter()
    user_activity: Counter[int] = Counter()
    movie_activity: Counter[int] = Counter()
    min_timestamp: int | None = None
    max_timestamp: int | None = None
    for line, cells in _csv_rows(ratings_path, RATING_COLUMNS, "ratings"):
        user_id = _integer(cells[0], "ratings", line, "userId", positive=True)
        movie_id = _integer(cells[1], "ratings", line, "movieId", positive=True)
        rating_units = _half_star_units(cells[2], line)
        timestamp = _integer(cells[3], "ratings", line, "timestamp", positive=False)
        key = (user_id, movie_id)
        if key in rating_keys:
            raise _error("duplicate_rating", "ratings", line, "userId,movieId", str(key))
        if movie_id not in movie_ids:
            raise _error("missing_movie_reference", "ratings", line, "movieId", cells[1])
        ratings.append(
            SourceRating(
                user_id=user_id,
                movie_id=movie_id,
                rating_half_stars=rating_units,
                timestamp=timestamp,
            )
        )
        rating_keys.add(key)
        users.add(user_id)
        rating_counts[rating_units] += 1
        user_activity[user_id] += 1
        movie_activity[movie_id] += 1
        min_timestamp = timestamp if min_timestamp is None else min(min_timestamp, timestamp)
        max_timestamp = timestamp if max_timestamp is None else max(max_timestamp, timestamp)

    movie_activity_counts = Counter(movie_activity.get(movie_id, 0) for movie_id in movie_ids)
    user_activity_counts = Counter(user_activity.values())
    possible_pairs = len(users) * len(movies)
    summary = AuditSummary(
        movie_count=len(movies),
        rating_count=len(ratings),
        user_count=len(users),
        unrated_movie_count=movie_activity_counts[0],
        min_timestamp=min_timestamp,
        max_timestamp=max_timestamp,
        rating_half_star_histogram=tuple((units, rating_counts[units]) for units in range(1, 11)),
        user_activity_histogram=tuple(sorted(user_activity_counts.items())),
        movie_activity_histogram=tuple(sorted(movie_activity_counts.items())),
        possible_user_movie_pairs=possible_pairs,
        sparsity=(1 - len(ratings) / possible_pairs) if possible_pairs else None,
    )
    return AuditedSource(movies=tuple(movies), ratings=tuple(ratings), summary=summary)


def _csv_rows(
    path: Path, expected_columns: tuple[str, ...], kind: FileKind
) -> Iterator[tuple[int, list[str]]]:
    try:
        with path.open("r", encoding="utf-8", newline="") as stream:
            reader = csv.reader(stream, strict=True)
            header = next(reader, None)
            if header != list(expected_columns):
                raise _error("invalid_header", kind, 1, "header", repr(header))
            for cells in reader:
                line = reader.line_num
                if len(cells) != len(expected_columns):
                    raise _error("malformed_row", kind, line, "row", repr(cells))
                for column, value in zip(expected_columns, cells, strict=True):
                    if value == "":
                        raise _error("missing_value", kind, line, column, value)
                    if "\x00" in value:
                        raise _error("malformed_row", kind, line, column, value)
                yield line, cells
    except UnicodeError as exc:
        raise _error("invalid_encoding", kind, 0, "file") from exc
    except csv.Error as exc:
        raise _error("malformed_csv", kind, 0, "file") from exc
    except OSError as exc:
        raise _error("source_unavailable", kind, 0, "file") from exc


def _integer(value: str, kind: FileKind, line: int, name: str, *, positive: bool) -> int:
    code = "invalid_" + (
        "movie_id" if name == "movieId" else "user_id" if name == "userId" else "timestamp"
    )
    if ASCII_INTEGER.fullmatch(value) is None:
        raise _error(code, kind, line, name, value)
    try:
        result = int(value)
    except ValueError as exc:
        raise _error(code, kind, line, name, value) from exc
    if (positive and result <= 0) or (not positive and result < 0):
        raise _error(code, kind, line, name, value)
    return result


def _half_star_units(value: str, line: int) -> int:
    if len(value) > 128 or ASCII_DECIMAL.fullmatch(value) is None:
        raise _error("invalid_rating", "ratings", line, "rating", value)
    try:
        doubled = Decimal(value) * 2
    except InvalidOperation as exc:
        raise _error("invalid_rating", "ratings", line, "rating", value) from exc
    if doubled != doubled.to_integral_value() or not 1 <= doubled <= 10:
        raise _error("invalid_rating", "ratings", line, "rating", value)
    return int(doubled)


def _error(
    code: str, kind: FileKind, line: int, field_name: str, raw_value: str | None = None
) -> AuditError:
    return AuditError(
        code,
        AuditDiagnostic(file_kind=kind, row_number=line, field=field_name, raw_value=raw_value),
    )
