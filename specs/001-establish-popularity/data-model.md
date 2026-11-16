# Data model — historical baseline

All records are proposed immutable typed boundaries. Reject unknown fields, NaN/Infinity and
Boolean values where integer IDs/k/timestamps are required. Hashes are lowercase SHA-256.
Canonical JSON uses UTF-8, sorted object keys, compact separators, no nonfinite numbers; arrays
with set semantics have documented ascending-ID order. Runtime UUID/timestamps are provenance,
not deterministic model-content identity.

| Entity | Fields and relationships | Invariants |
| --- | --- | --- |
| SourceMovie | movie_id, title, genres | Positive ID, unique; nonempty title; `(no genres listed)` becomes empty genre list |
| SourceRating | user_id, movie_id, rating_half_stars, timestamp | Positive IDs; half-stars integer 1–10; nonnegative UTC seconds; unique user/movie key; movie exists |
| DatasetManifest | dataset_id, source_url, acquisition_utc, archive_hash, member hashes, notice hash/location, parser_version, schema, row_counts, audit_status | Actual acquisition evidence; full member locations custody-only; safe copy has no final rows |
| SplitManifest | split_id, dataset_hash, origins, inclusive policy, quantile algorithm, row-count/hash per partition, approval_record, policy_version | T_dev<T_final; disjoint complete partitions; full row assignments stay in custody; immutable after approval |
| ExportManifest | export_id, role, split_hash, relative member paths/hashes/counts, nullable min/max timestamps (empty partition only), origin, metadata_hash, schema_version | Roles `development_fit` or `development_labels`; reject path escape/symlink, mismatched bounds/hash; final role never accepted here |
| Snapshot | snapshot_id, origin, source_kind, fit_hash, catalogue_hash, mapping_hash, profile_hash, max_fit_timestamp, split/config identity | Nonempty fit: max_fit_timestamp<=origin; empty fit: null max; catalogue exactly unique fit movie IDs; metadata restricted to catalogue |
| MovieMapping | ordered_movie_ids, reverse movie_id→row mapping, mapping_version/hash | Unique IDs sorted ascending; both directions bijective; indices start at zero, never substitute for movie IDs |
| HistoricalProfile | namespace, user_id, snapshot_id, seen_ids, positive_ids, rating_count | `movielens` or `synthetic_fixture`; seen from fit only; positive subset of seen; unknown ID has empty history |
| PopularityArtifact | model_id, snapshot_id, counts by movie_id, threshold_half_stars=8, mapping/config/explanation identity | Count every positive fit observation once; all catalogue IDs present with nonnegative integer counts |
| RecommendationRequest | namespace, user_id, snapshot_id, as_of, k=10, method=popularity | k 1–50; exact origin; matching source namespace; no arbitrary filesystem paths |
| RecommendationItem | movie_id, title, rank, score, score_kind, reason_code, reason_facts | score_kind=positive_rating_count; score integer>=0; facts contain actual count/snapshot; contiguous rank |
| RecommendationResult | request_id, mode, origin, snapshot/model/config identities, profile_hash, release_id=null, eligible/seen counts, profile_status, fallback_reason, partial_reason, items, timing | Finite timing; uniqueness/eligibility/order validated; mode=historical_demo or synthetic_fixture; no implied exposure |
| EvaluationRun | run_id, source_kind, phase=development, k, identities, cohort counts, metrics, per-user path, resources, violations, status | Synthetic and real separate; null metric plus reason on zero denominator; no final evaluation role |
| PerUserEvaluation | user_id, history counts/slices, ordered_ids, candidate_count, eligible_targets, excluded_target_counts, hits, recall, ndcg, fallback | Development labels only; targets distinct; zero-target user has null quality; retain coverage population membership |

## State transitions

- Acquisition: absent → temporary download → checksum/header audit → pinned source, or rejected.
  Failures retain a diagnostic record in custody but publish no trusted export. Existing pinned
  bytes are never silently replaced. Repeated acquisition must match the selected dataset hash.
- Split: proposed structural report → learner-approved concrete origins → frozen manifest/export.
  A changed approved protocol gets a new identity, never overwrites a frozen split.
- Model: temporary build → hashes/schema/time/mapping validation → immutable ready bundle.
  No active-release promotion in this feature. Consumers load a named ready bundle only.
- Evaluation: started → recommendations recorded → development targets joined → validated report,
  or failed/invalid with reasons. Incomplete runs cannot masquerade as completed results.
- Learning: predicted → command reported → output inspected → learner explanation recorded;
  guided/independent/unassessed are separate from implementation status.

## Population definitions

At T, catalogue C is fit-observed movies; seen S contains all user fit ratings; eligible E=C−S.
Relevant targets R are distinct development-window ratings >=4 intersected with E. A positive
outside C is unavailable; a positive in C and S is already seen (mutually exclusive counts).
Quality users have |R|>0. Coverage population includes every user active in development labels;
also publish coverage for quality users. History slices are 0, 1–4, >=5 fit ratings; no-positive
is an overlapping diagnostic. A user appearing only after T has zero fit history.

Unknown profile fallback is `unknown_user`; known with no positives is `no_positive_history`.
Known with positives has null fallback; popularity remains non-personalized for all. Partial
reason precedence: `empty_catalogue`, then `no_eligible_candidates`, then `fewer_than_k`, else null.
A cold-user fallback may coexist with a partial reason.

Profile identity is the snapshot-bound profile content hash. `release_id` is explicitly null in
this feature because no release promotion exists; model/snapshot identity remains mandatory.
Empty-partition and empty-coverage rules are defined in contracts/artifacts.md.

## T003 concrete declaration representation

Source/manifest/snapshot records now use frozen Pydantic models and immutable nested tuples.
Epoch fields, including acquisition_utc, are nonnegative integer UTC seconds. Dataset schema is
represented by rating_columns/movie_columns plus schema_version; source CSV parsing/required
header checks remain T005. SourceMovie normalizes missing genres to empty and genre sets to
sorted unique tuples. Member declarations are unique and sorted by normalized relative path.

ExportManifest includes origin and window_end (the development window's upper boundary), plus
row_count/min_timestamp/max_timestamp. Snapshot adds fit_row_count/catalogue_count so empty/null
bounds are testable. Split summaries include per-partition content hashes and source_row_count;
counts must sum, but actual row disjointness/completeness remains T007 verification. Full source
and split declarations are custody-side; sanitization remains a separate export responsibility.

Hashes and member row counts are declarations only until loaders inspect actual bytes/rows.
Lexical path validation cannot detect symlinks. Records do not perform filesystem/network I/O.
