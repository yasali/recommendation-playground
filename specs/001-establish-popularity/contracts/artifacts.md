# Artifact and custody contracts

Proposed formats, schema_version=1; no generated artifacts exist yet.

## Approved development export

A root export manifest references only normalized relative paths inside its export directory.
Readers reject traversal, absolute paths, symlinks and undeclared members. Every consumed member
is hash-verified and schema-validated, not trusted because of a role string.

- `fit/manifest.json` → sorted `ratings.jsonl` (timestamp<=T_dev), `movies.jsonl` for C_T_dev.
- `labels/manifest.json` → development ratings only (T_dev<timestamp<=T_final).
- `split-summary.json` → hashes, cutoffs, inclusive rules and aggregate counts, no final assignments.
- `source-notice.txt` and safe acquisition/audit summaries.

The fit loader accepts only fit manifests and checks every timestamp. Label loader accepts only
development label manifests and verifies both bounds. Fitting and serving accept no label-loader
parameter. Final fit/label roles produce `unsupported_phase`. The external custody archive and
all full source CSVs stay outside this export. An export with a changed hash is invalid.

Normal development can inspect development labels for tuning. Full-data preparation runs in a
separate learner-operated process with explicit custody access; its output is allowlisted.
Source errors involving final rows are recorded in custody, with only codes/counts exported.
The coding agent does not inspect custody files before final freeze, even if host permissions
would technically allow it. This is an explicit context rule, not adversarial isolation.

## Ready model bundle

`manifest.json` references `snapshot.json`, `movies.jsonl`, `profiles.jsonl`, `counts.json`,
`movie-mapping.json` and their hashes. Profiles include fit history only, with contributing rows
available in the separate approved fit export for count inspection. Manifest binds code revision,
source-tree/lock hashes, dataset/split provenance, fit content hash, origin, config, schema and
explanation versions. Ready publication uses a new directory after full validation; never
silently overwrite an existing model ID. Do not deserialize executable pickles.

Any missing file, schema mismatch, negative count, ID/mapping disagreement, post-origin history
or changed digest blocks loading. No partial serving and no implicit retraining/fallback bundle.
An explicitly empty valid snapshot remains loadable and returns an empty response.

## Development report bundle

Write a new run directory containing manifest.json, metrics.json, per-user.jsonl,
slice-metrics.json, violations.json, resources.json and report.md. The manifest names source kind,
phase/origin, all version/hash identities, k, population definitions, config and run status.
Resources are observational and do not participate in deterministic-result comparisons.
A positive violation count makes the run invalid; recommendations are never repaired silently.
Null metrics include a reason (`no_eligible_targets`, `empty_slice`, `empty_catalogue`).
Do not track full generated datasets/models in Git; only explicitly reviewed sanitized summaries.

## Boundary rehearsal

Synthetic-only checks place recognizable final marker IDs in custody inputs. Export inspection
must find none in final-derived records/output; legitimate fit IDs may also exist in future rows.
Check role substitution, changed bytes with old hash, path escape, excessive timestamps and
logging of detailed final errors. Assert no fitting/serving import of label access. These checks
prove the declared application paths, not host-level denial of a general-purpose agent.
