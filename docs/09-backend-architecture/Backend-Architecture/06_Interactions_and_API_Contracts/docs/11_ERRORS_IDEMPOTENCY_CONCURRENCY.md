# 11 — Error Semantics, Idempotency, Unknown Outcomes & Concurrency

See machine-readable `registers/STAGE6_ERROR_TAXONOMY.csv`. These are **logical candidate error codes**; no HTTP status mapping or transport envelope is frozen.

## Safe error body candidate
```json
{"error":{"code":"REVIEW_REQUIRED","message":"A qualified review is required.","request_id":"req-syn-1"}}
```
- Errors for hidden/foreign objects may use generic absent wording; `AUTHZ_DENIED` should not expose case title, organization, document type or existence.
- Separate business no-run states from authorization/transport/AI failures: `NOT_RUN` is not a network timeout; `INCONCLUSIVE` isn't lack of permission; `QUALIFICATION_HELD` doesn't mean the historical result disappeared.

## Intent and idempotency
- Server binds key to authenticated person, effective tenant, operation/action, target resource, purpose and canonical request digest.
- Duplicate same intent/key/scope: return prior committed result **if caller still authorized to read that response**, otherwise safe restricted state. If commit outcome unknown, reconcile before retry.
- Same key with changed payload/scope ⇒ conflict. New explicit Re-check needs a **new** intent and key.
- Async producer response dedup by server-created attempt/nonce and content digest. Late results never attach to another DocumentVersion.
- Timeout alone is not proof of failure; use `UNKNOWN` and lookup/reconcile. Retry budgets/intervals Stage8 after actual workloads.

## Concurrency matrix
| Race | Required contract behavior |
|---|---|
| Invoice v2 arrives while v1 comparison runs | Preserve v1 input attribution; do not publish false-current reliance. |
| Reviewer clicks Approve after new maker amendment | Effect-time maker/provenance revision guard; reject/hold stale click. |
| Role revoked between FE form load and submit | Current authorization enforced, not signed from form. |
| Two admins remove one another | Preserve last-admin constraint atomically. |
| Rights revoked while AI job awaits processing | Do not permit new provider access; cancel/revoke handle when feasible. |
| Two actors close Finding | Until authority approved, closure disabled; later revision/idempotency guard. |
| Hold committed but dependent read projection delayed | Authoritative guard still blocks consequential reliance. |
| Duplicate catalog release proposal | Stable immutable release/digest, no double publish. |

## Asynchronous semantics (no broker selected)
`ACCEPTED` means request durably accepted into an allowed attempt, not finished; `RUNNING`, `COMPLETED`, `FAILED`, `UNKNOWN`, `CANCELLED` may be used as candidate processing states. `COMPLETED` never means field review approved. A protected command's final positive outcome must be tied to commit; `UNKNOWN` is available for incomplete acknowledgement/reconciliation.

## Client retry guidance candidate
- `VALIDATION_FAILED`, `AUTHZ_DENIED`, `SOURCE_NOT_PERMITTED`, `RULE_NOT_QUALIFIED`: no blind retry.
- `VERSION_CONFLICT`: refetch permitted resource and have human reconsider; preserve original user intent.
- `RATE_LIMITED`/transient external: retry only inside measured and policy-approved budget; no automatic consequential recheck.
- `DEPENDENCY_UNKNOWN`: read status/reconcile same intent; never initiate a fresh comparison silently.
