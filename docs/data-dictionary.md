# Data dictionary and tiny fixture

Status: source schema proposal and hand-authored synthetic example. No real-data audit or
source row count has been performed. `tests/fixtures/tiny/` is not MovieLens data.

## Input columns

| File and column | Meaning and normalization | Boundary |
| --- | --- | --- |
| `movies.csv`: `movieId` | Positive integer source movie ID; never substitute a matrix row index | Unique movie key |
| `movies.csv`: `title` | Nonblank source title | Descriptive metadata, not proof of historic availability |
| `movies.csv`: `genres` | Pipe-delimited genres; `(no genres listed)` becomes an empty set | Retrospective metadata approximation; tags and links are not core features |
| `ratings.csv`: `userId` | Positive integer source user ID | Together with `movieId`, unique in the approved source |
| `ratings.csv`: `movieId` | Rated movie ID | Must reference a movie metadata row |
| `ratings.csv`: `rating` | Finite half-star value from 0.5 through 5.0 | Normalize to integer half-star units 1–10; positive means at least 4.0 (8 units) |
| `ratings.csv`: `timestamp` | Nonnegative integer UTC epoch seconds | At the origin is fitting data; later rows cannot alter the fit |

The T005 `audit_source(movies_path, ratings_path)` parser now checks exact required headers,
missing values, field types, duplicate keys, missing movie references and timestamps. It
returns full normalized records **only to its custody-side caller** and an aggregate
`AuditSummary`. No CLI, real acquisition, phase export or cutoff filtering exists yet.
A valid typed row declaration alone does not establish source-file integrity.

The summary reports movie/rating/user counts, unrated movie count, UTC timestamp range,
rating histogram in integer half-star units, per-user and per-movie activity-count
histograms, possible user–movie pairs and sparsity. Its user population consists of
distinct users appearing in ratings; its movie population includes metadata-only rows.
Sparsity is `1 - rating_count / (rated_user_count * movie_count)` when that denominator
is nonzero, otherwise null. This is missing-observation density, not a measure of dislike.

Audit failures use a safe error code/message. Row number, field and raw bad value are
available only through an explicit `diagnostic` property for custody-side inspection;
ordinary output must never serialize it. Duplicate identical and conflicting keys both
fail. The parser does not silently choose a record or leak detailed offending keys in
its string error. Full audit over a real file must occur in the learner's external
custody context; the coding agent runs only synthetic checks.

## Synthetic fixture design

The committed example has six users (`1`–`6`), eight movies (`10`–`80`), and 27 unique
rating pairs. It uses illustrative origins `T_dev=100` and `T_final=200`:

| Partition | Timestamp rule | Synthetic rows | Purpose |
| --- | --- | ---: | --- |
| Development fit | `timestamp <= 100` | 18 | Catalogue, profiles and scores at 100 |
| Development labels | `100 < timestamp <= 200` | 6 | Later outcomes, never fitted at 100 |
| Protected final illustration | `timestamp > 200` | 3 | Boundary exercise only; excluded from development labels and fit |

At a fixed origin `T`, the historical catalogue `C_T` contains movie IDs with at least
one rating at or before `T`. A user's seen set `S_u(T)` contains **every** such rating,
including low ratings. The shared candidate set is `E_u(T)=C_T-S_u(T)`. A missing rating
is unobserved, not a dislike. `movies.csv` metadata by itself does not admit an item to
the historical catalogue.

The fixture deliberately includes ratings exactly at 100 and 200, movie 70 first rated
at 120, metadata-only movie 80, low-rated seen items, positive-count ties, zero-positive
catalogue items, user 5's empty candidate set and user 6's post-origin-only history.
User 999 is an unknown historical request case, not a source row. `cases.json` records
hand-calculated reference answers and case inputs for later checks. These reference
answers are agent-authored arithmetic, not evidence of a learner prediction or software
output. Any later ranker must be checked against the raw fixture rows independently.

The synthetic `>200` rows are public correctness examples. They do not weaken the rule
that actual final rows stay in external learner custody. Synthetic counts and outcomes
must never be presented as real evaluation evidence.
