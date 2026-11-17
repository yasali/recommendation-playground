"""Independent source-audit examples; no real MovieLens file is opened."""

from pathlib import Path

import pytest

from recommendation_playground.data.audit import AuditedSource, AuditError, audit_source

TINY = Path(__file__).resolve().parents[1] / "fixtures" / "tiny"
MOVIES = "movieId,title,genres\n10,Film,Drama\n20,Other,(no genres listed)\n"
RATINGS = "userId,movieId,rating,timestamp\n1,10,4.0,100\n2,20,0.5,101\n"


def audit_text(tmp_path: Path, *, movies: str = MOVIES, ratings: str = RATINGS) -> AuditedSource:
    movie_path = tmp_path / "movies.csv"
    rating_path = tmp_path / "ratings.csv"
    movie_path.write_text(movies, encoding="utf-8")
    rating_path.write_text(ratings, encoding="utf-8")
    return audit_source(movie_path, rating_path)


def test_tiny_fixture_audit_has_independent_aggregate_expectations() -> None:
    audited = audit_source(TINY / "movies.csv", TINY / "ratings.csv")
    summary = audited.summary
    assert (summary.movie_count, summary.rating_count, summary.user_count) == (8, 27, 6)
    assert (summary.min_timestamp, summary.max_timestamp) == (50, 220)
    assert summary.unrated_movie_count == 1
    assert summary.possible_user_movie_pairs == 48
    assert summary.sparsity == 0.4375
    assert summary.rating_half_star_histogram == (
        (1, 0),
        (2, 4),
        (3, 0),
        (4, 3),
        (5, 0),
        (6, 3),
        (7, 0),
        (8, 9),
        (9, 2),
        (10, 6),
    )
    assert summary.user_activity_histogram == ((2, 1), (4, 1), (5, 3), (6, 1))
    assert summary.movie_activity_histogram == ((0, 1), (2, 1), (3, 1), (4, 3), (5, 2))
    assert next(movie for movie in audited.movies if movie.movie_id == 80).genres == ()
    assert any(rating.movie_id == 70 and rating.timestamp == 120 for rating in audited.ratings)
    boundary = next(
        rating for rating in audited.ratings if rating.user_id == 1 and rating.movie_id == 30
    )
    assert (boundary.rating_half_stars, boundary.timestamp) == (4, 100)


def test_parser_preserves_quoted_title_and_normalizes_genre_set(tmp_path: Path) -> None:
    movies = 'movieId,title,genres\n10,"Film, The",Sci-Fi|Drama|Sci-Fi\n'
    ratings = "userId,movieId,rating,timestamp\n1,10,5.0,0\n"
    audited = audit_text(tmp_path, movies=movies, ratings=ratings)
    assert audited.movies[0].title == "Film, The"
    assert audited.movies[0].genres == ("Drama", "Sci-Fi")
    assert audited.ratings[0].rating_half_stars == 10
    assert audited.summary.sparsity == 0.0


def test_empty_rating_file_has_null_time_and_sparsity(tmp_path: Path) -> None:
    audited = audit_text(tmp_path, ratings="userId,movieId,rating,timestamp\n")
    assert (audited.summary.user_count, audited.summary.rating_count) == (0, 0)
    assert (audited.summary.min_timestamp, audited.summary.max_timestamp) == (None, None)
    assert audited.summary.sparsity is None
    assert audited.summary.movie_activity_histogram == ((0, 2),)


@pytest.mark.parametrize(
    ("movies", "ratings", "code"),
    [
        ("title,movieId,genres\nFilm,10,Drama\n", RATINGS, "invalid_header"),
        (MOVIES, "movieId,userId,rating,timestamp\n10,1,4.0,100\n", "invalid_header"),
        ("movieId,title,genres\n10,Film\n", RATINGS, "malformed_row"),
        (MOVIES, "userId,movieId,rating,timestamp\n1,10,4.0\n", "malformed_row"),
        ("movieId,title,genres\n10,,Drama\n", RATINGS, "missing_value"),
        (MOVIES, "userId,movieId,rating,timestamp\n1,10,,100\n", "missing_value"),
        ("movieId,title,genres\n10,Film,\n", RATINGS, "missing_value"),
        ("movieId,title,genres\n10,Film,Drama|\n", RATINGS, "invalid_genres"),
        ("movieId,title,genres\n10,Film,Drama\x00\n", RATINGS, "malformed_row"),
        ('movieId,title,genres\n10,"Unclosed,Drama\n', RATINGS, "malformed_csv"),
        ("movieId,title,genres\n10,   ,Drama\n", RATINGS, "invalid_title"),
        ("movieId,title,genres\n10,Film,Drama\n10,Another,Comedy\n", RATINGS, "duplicate_movie"),
        (
            MOVIES,
            "userId,movieId,rating,timestamp\n1,10,4.0,100\n1,10,5.0,101\n",
            "duplicate_rating",
        ),
        (MOVIES, "userId,movieId,rating,timestamp\n1,99,4.0,100\n", "missing_movie_reference"),
        ("movieId,title,genres\n0,Film,Drama\n", RATINGS, "invalid_movie_id"),
        (MOVIES, "userId,movieId,rating,timestamp\n0,10,4.0,100\n", "invalid_user_id"),
        (MOVIES, "userId,movieId,rating,timestamp\n1,-10,4.0,100\n", "invalid_movie_id"),
        (MOVIES, "userId,movieId,rating,timestamp\n1,10,4.0,-1\n", "invalid_timestamp"),
        (MOVIES, "userId,movieId,rating,timestamp\n1,10,4.0,1.5\n", "invalid_timestamp"),
        (MOVIES, "userId,movieId,rating,timestamp\n1,10,4.2,100\n", "invalid_rating"),
        (MOVIES, "userId,movieId,rating,timestamp\n1,10,NaN,100\n", "invalid_rating"),
        (MOVIES, "userId,movieId,rating,timestamp\n1,10,0.0,100\n", "invalid_rating"),
        (MOVIES, "userId,movieId,rating,timestamp\n1,10,5.5,100\n", "invalid_rating"),
    ],
)
def test_invalid_source_is_rejected_with_safe_error(
    tmp_path: Path, movies: str, ratings: str, code: str
) -> None:
    with pytest.raises(AuditError) as caught:
        audit_text(tmp_path, movies=movies, ratings=ratings)
    assert caught.value.code == code
    assert str(caught.value) == f"source audit failed: {code}"
    assert caught.value.diagnostic.file_kind in {"movies", "ratings"}


def test_duplicate_same_value_is_also_rejected(tmp_path: Path) -> None:
    ratings = RATINGS + "1,10,4.0,100\n"
    with pytest.raises(AuditError, match="duplicate_rating"):
        audit_text(tmp_path, ratings=ratings)


def test_unavailable_source_does_not_echo_path(tmp_path: Path) -> None:
    missing = tmp_path / "private-source.csv"
    with pytest.raises(AuditError) as caught:
        audit_source(missing, missing)
    assert caught.value.code == "source_unavailable"
    assert "private-source.csv" not in str(caught.value)


def test_detailed_bad_value_requires_explicit_custody_access(tmp_path: Path) -> None:
    with pytest.raises(AuditError) as caught:
        audit_text(tmp_path, ratings="userId,movieId,rating,timestamp\n1,10,4.2,100\n")
    assert caught.value.diagnostic.raw_value == "4.2"
    assert "4.2" not in str(caught.value)
