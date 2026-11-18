# Data custody for the historical baseline

Status: proposed workflow for the first real-data acquisition. No real dataset has been
acquired or approved through this document. Review this policy and rehearse phase denial
with synthetic data before any full-data fitting.

T006 checkpoint A provides a read-only ZIP inspector for an already supplied archive.
It validates the archive and member hashes, size caps, required CSV members, path safety,
and an optional pinned SHA-256. It does not fetch, extract, publish, or audit source rows.
Checkpoint B adds a bounded HTTPS downloader that writes only to a new attempt file. It
permits the official host over HTTPS, at most three same-host redirects, a 10-second connect
timeout, 30-second read-inactivity timeout, 120-second overall download deadline and 50 MiB
stream cap. Failed attempts remove their partial file. The downloader is not a publication
command and cannot by itself designate bytes as trusted.

Checkpoint C adds an offline publisher for supplied archive and notice attempt files.
It rejects a custody root inside this project, verifies both download receipts and the
ZIP contents, audits required CSVs, writes hashes/counts and the source notice into a
fresh staging directory, then publishes a manifest last. A repeated identical source
reuses the existing pin; changed bytes or a changed notice are refused. Synthetic tests
exercise this function. No real source has been fetched or published.

Checkpoint D adds `recommendation-playground data acquire --source movielens-small
--custody-root PATH` and `recommendation-playground data audit --manifest PATH
--summary-out PATH`. These commands exist in the application, but the learner must
review the external custody path, source conditions and synthetic checks before
executing real acquisition. `data acquire` uses the fixed official ZIP and README
URLs, records a custody-only failure file for a failed attempt, and does not retry.
`data audit` verifies the pin and writes an aggregate JSON summary to a new path
outside the pinned source. Neither command selects cutoffs, exports development
rows, fits a model or evaluates final labels.

## What belongs where

| Location | May contain | Access in the ordinary development workflow |
| --- | --- | --- |
| This repository | Source code, specifications, source notices or links, small hand-authored synthetic fixtures, sanitized evidence | Coding agent and learner |
| Ignored `data/development/` | Approved fit rows through `T_dev`, development labels in `(T_dev, T_final]`, phase metadata and safe manifests | Development tools, learner and coding agent after export review |
| Learner-selected external evaluator directory | Original archive, extracted full ratings, full audit and row assignments, final rows after `T_final` | Learner-operated preparation/final-evaluation process only; do not open or paste into ordinary coding-agent context |
| Ignored `artifacts/` and `experiments/` | Generated models and development results, with source/phase identities | Development workflow, after validation |

The learner chooses an external evaluator path before acquisition and records it in
local-only custody settings. A path outside this repository is a context and workflow
boundary, not a security boundary against a process with the same filesystem identity.
Ignored files or same-user permissions do not provide strong isolation. Stronger isolation
would require a separately reviewed OS account or verified sandbox.

## Source-use review before acquisition

The [official GroupLens `ml-latest-small` README](https://files.grouplens.org/datasets/movielens/ml-latest-small-README.html)
calls this a development dataset whose bytes may change. Its usage conditions include
acknowledging the dataset in resulting publications, avoiding implied GroupLens or
University of Minnesota endorsement, keeping its conditions on redistribution, and
obtaining GroupLens permission before commercial or revenue-bearing use. The learner
reviews the full current README and decides whether the intended use fits those
conditions. The command retains the notice bytes and their SHA-256; the learner then
checks the acquired notice before treating the source as pinned.

## Source and preparation procedure

1. Review the official small MovieLens source and the bundled README at acquisition time.
   Keep the source URL, bundled notice, use conditions, acquisition timestamp and actual
   byte hashes with the custody manifest. Do not assume a changing download has the same
   bytes or conditions as an earlier run. Do not redistribute dataset rows by default.
   The [GroupLens small-dataset README](https://files.grouplens.org/datasets/movielens/ml-latest-small-README.html)
   identifies this as a development dataset whose published contents may change.
2. Run acquisition and full audit explicitly from the learner-operated preparation path.
   Pin archive and member hashes, required headers, row counts, duplicate keys, references,
   rating scale and timestamp validity. Reject a failed audit; do not silently deduplicate.
3. Use only aggregate structural information to propose global `T_dev` and `T_final`.
   The learner reviews the actual integer UTC cutoffs and inclusivity before freezing a
   split. Tied timestamps remain in the same partition.
4. Export an allowlisted development package with fitting rows at or before `T_dev` and
   development labels after `T_dev` through `T_final`. Preserve hashes and phase roles.
   Do not export original archive bytes, full row assignments, final labels or per-user
   final targets. A safe structural report may contain aggregate counts and integrity
   findings, but no final quality measurements.
5. Normal fitting accepts only a validated `development_fit` export. Development evaluation
   accepts only `development_labels` after recommendations are frozen. It never uses final
   rows to tune a method. A separate frozen final procedure will be designed and reviewed
   later; no final evaluator is authorized by this baseline task.

The coding agent must not inspect the external evaluator directory, original archive,
full ratings or final rows before the appropriate freeze. The learner should share safe
structural reports and commands' diagnostics, not protected row contents. These rules
also apply when diagnosing a failed preparation run.

## Synthetic fixture boundary

`tests/fixtures/tiny/` is invented, committed, and marked `synthetic_fixture`. Its tiny
timestamps are illustrative epoch seconds. It is safe for tests and teaching, but its rows
must never enter MovieLens training, development metrics, profile records or release claims.
Changing a future row in a quarantined copy may change source provenance and labels; it
must not change a fixed-origin fit, catalogue, profile or score.

## Review gate

Before real acquisition, the learner reviews this custody policy and the selected external
path, then runs synthetic denial/output checks supplied by the later preparation task.
Application phase checks demonstrate normal workflow restrictions; they do not prove that
the host OS prevents access to protected data.
