# 04 — Timeouts, Deadlines, Retry Budgets, Idempotency

## Design decisions (proposed, no numeric values invented)
- Every protected command has one end-to-end deadline policy and bounded DB/IO budgets. `timeout ≠ cancellation ≠ remote rollback`.
- Commands capable of irreversible changes use **idempotency identity**: authenticated actor + org + logical action + canonical payload digest + exact version/scope + unique client intent; server enforces key uniqueness in that scope. Same key/different payload is rejected (`IDEMPOTENCY_KEY_REUSED`).
- Repeated identical request after lost response reads committed intent/outcome, does not re-approve, duplicate comparison or resend external action.
- A **new explicit Re-check** uses a **new intent** and produces distinct run after all guards; not conflated with retry.
- Recheck active Membership, resource, rights, provenance, source revision, holds and policy at **effect time**. Cached authorization from enqueue time is insufficient.
- Retries: transient, idempotent and in-budget only. Use capped exponential backoff + jitter, respect `Retry-After`, and cap per-tenant and global retry budgets; **specific counts/delays TBD** after provider contract and tests.
- Business-policy denials, schema errors, hard conflicts, forbidden data and unsupported capability are **no-retry** until human/input/policy changes.
- Remote timeout after possibly performed effect => `UNKNOWN` with status inquiry/reconciliation where supported. If provider cannot answer and retry is unsafe, human escalation; never claim the remote attempt failed.
- Cancellation stops eligible local waiting/unsent work; it does not undo a committed DB transaction or remote accepted request. Preserve history and recover.

## Example outcome flow
```text
Client intent K -> Backend validates -> DB commits Review R1 + mandatory audit -> Response lost
Client retries K (same exact intent) -> Lookup committed result R1 -> Return one outcome
Client retries K (different fields/role/scope) -> Reject key reuse
Later authorized action 'Re-check' with intent K2 -> New run C2 (if qualified)
```

## Retry matrix
| Surface | Retry? | Extra condition |
|---|---|---|
| Auth/Rights/Hold deny | NO | Do not launder through a service account |
| Invalid schema/document type | NO | Needs corrected input or qualified subtype |
| DB deadlock before known commit | MAYBE | DB idempotency reconciliation and whole deadline budget |
| DB commit timeout / lost response | RECONCILE FIRST | Must not assume rollback |
| Immutable object upload attempt | MAYBE | Staging object ref+digest+bounded attempts, no duplicate final versions |
| OCR worker transient crash | MAYBE | Durable intent, lease/attempt, fresh rights + version guard |
| Provider HTTP 429 | MAYBE | Quota, Retry-After, allowed egress, spend cap |
| Provider timeout remote unknown | HOLD/RECONCILE | Request status or safe idempotent provider key if supported |
| Qualified comparison rule violation | NO | Return domain state; never rewrite rule |
| Audit commit failure | NO protected mutation | Recover DB/audit; do not downgrade to best-effort |

## Workload knobs required (not values)
`api_deadline_ms`, `db_statement_timeout_ms`, `upload_bytes_cap`, `max_parallel_review_commits`, `ocr_job_time_budget`, `max_worker_concurrency`, `retry_attempt_budget`, `provider_quota`, `queue_age_action_threshold`, `cost_budget` — each requires owner/measurement and coherent total budget.
