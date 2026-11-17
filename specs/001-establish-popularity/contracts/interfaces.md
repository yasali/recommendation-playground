# Proposed external interfaces

The `doctor`, `data acquire` and `data audit` CLI commands now exist. The other commands and
HTTP endpoints below remain proposed until their bounded tasks are implemented. CLI and HTTP
recommendations MUST eventually call the same service and immutable record validators.

## CLI

Public executable: `recommendation-playground`. Every implemented command exposes `--help`.
`--json` produces one structured result on stdout; diagnostics go to stderr, never raw final rows.
Exit 0 success, 2 invalid request/config, 3 source/artifact integrity failure, 4 I/O/unavailable.
Errors carry `code`, safe `message`, and optional `request_id`; no raw exception traceback by default.

| Proposed command | Inputs | Result/side effects |
| --- | --- | --- |
| doctor | optional `--model-manifest PATH` | Read-only runtime/package/artifact checks; never installs, downloads, fits or creates storage |
| data acquire | `--source movielens-small --custody-root PATH` | Learner custody only: explicit download, actual hashes/notices; fail HTTP/size/hash/archive path errors |
| data audit | `--manifest PATH --summary-out PATH` | Full-source audit in custody; sanitized summary; detailed failing rows remain in custody |
| split propose | `--manifest PATH --summary-out PATH` | Structural quantiles and populations only; no frozen split |
| split create | `--manifest PATH --config PATH --export-dir PATH` | Requires concrete learner-approved origins; writes immutable custody split and safe development export |
| split verify | `--manifest PATH` | Verify safe split/export hashes, bounds and counts; no final content |
| fit | `--phase development --method popularity --fit-manifest PATH --config PATH` | New validated model directory; prints actual model manifest path |
| inspect | `--model-manifest PATH --user-id INT --namespace movielens --k INT` | Fit history, exclusions and score contributions; as_of comes from selected snapshot; source kind must match |
| recommend | `--model-manifest PATH --request PATH` | Same strict request contract as HTTP; new result, no exposure/event write |
| evaluate | `--phase development --method popularity --model-manifest PATH --labels-manifest PATH --k INT` | New report directory with metrics and provenance; final phase rejected |

Default k is 10; inspect namespace also accepts synthetic_fixture for fixture bundles. Configs
use JSON; YAML is unnecessary for this feature. All paths shown at runtime identify actual
artifacts, not hardcoded invented hashes. Downloads: HTTPS official source, bounded time/bytes,
reject HTTP failures and archive traversal/symlinks; atomically publish only after validation.
Acquisition defaults: 10-second connection timeout, 30-second read inactivity timeout,
120-second total deadline, 50 MiB compressed archive cap, 250 MiB expanded-total cap,
100 MiB per-member cap and at most 20 members. One attempt, no automatic retry; a learner
retry starts from a fresh temporary download and rechecks the pinned identity. Redirects may
remain HTTPS on files.grouplens.org only (maximum three); reject other destinations. These
are initial engineering limits, not observed dataset sizes. A source exceeding a limit fails
with a safe diagnostic; changing the limit requires a recorded review, not silent relaxation.

## HTTP

Bind 127.0.0.1; `create_app` receives an explicit verified model catalogue. No directory scanning
for newest files, automatic migration or fitting. Missing configuration gives a clear unavailable
state; health checks never repair it. This is a local read-only demo, not authenticated production.

| Endpoint | Contract |
| --- | --- |
| GET /health | 200 when configured bundle(s) verified; 503 otherwise. Return status and schema/model/snapshot IDs, no local secrets/paths |
| POST /recommendations | Strict JSON request below; 200 result for valid requests including empty/cold-user outcomes |

Request fields: `namespace` (movielens or synthetic_fixture), `user_id` positive integer,
`snapshot_id` nonempty opaque identifier, `as_of` integer UTC epoch seconds, `k` integer 1–50
(default 10), `method` literal popularity (default). Booleans, numeric strings, extra fields,
unsupported local namespace and arbitrary times are rejected. Unknown valid user IDs are allowed.

Response fields and invariants follow [data-model.md](../data-model.md). Item score is a positive
rating count, not a probability. The adapter generates a fresh request_id but repeated requests
preserve semantic order/counts/reasons. Result is immutable in the response; persistence/retrieval
and impression ownership belong to the later feedback feature.

Errors: 422 `invalid_request`, `unsupported_method`, `unsupported_namespace` or
`as_of_mismatch`; 404 `snapshot_not_found`; 503 `artifact_unavailable` or `artifact_incompatible`.
Messages must be actionable without disclosing filesystem content. Unknown users are never 404.
No write/event/profile endpoints or CORS exposure are added.
