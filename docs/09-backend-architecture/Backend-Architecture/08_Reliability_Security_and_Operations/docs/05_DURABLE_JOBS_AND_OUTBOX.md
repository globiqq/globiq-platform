# 05 — Durable Extraction Intent, Transactional Outbox and Worker Leases

## Proposed minimum: no mandatory broker from day 1
An authorized `CommitDocumentVersion` and `RequestExtraction` record a persisted intent referencing exact version/digest, allowed purpose, rights-check reference, schema/pipeline profile and idempotency identity. Durable work is dispatched separately. Stage7 selected a **DB-backed outbox/job spike**, not a final queue/vendor.

## Local transaction and remote boundaries
1. Backend validates current principal/tenant/data rights/version and planned intent.
2. DB transaction writes pending domain intent + required audit + outbox (where they share the same transaction boundary).
3. Dispatcher claims pending row via lease/fencing; service identity scoped to job and permitted object; recheck rights at **dispatch and protected effect**.
4. Worker loads only allowed input, extracts candidates; output includes attempt ID, version ID, input digest, pipeline version, evidence state, error/unknown.
5. Backend rejects mismatched attempt/version/digest, stale or replayed result; stores candidate data only, never human approval.
6. Acknowledgement after durable commit; crashes cause safe redelivery and deduplication. Reconciler detects stuck intent, expired lease and poison job; quarantine after a **TBD bounded retry**; no silent drop.

## Dangerous windows and resolution
| Window | Risk | Reconciliation |
|---|---|---|
| Commit version before blob validation | DB points to missing/corrupt bytes | Stage object and check checksum before exposure; integrity reconciler quarantines missing blobs |
| Domain write commits before dispatch | Lost job | Outbox scanner dispatches committed unsent intents |
| Worker executes then crashes before ACK | Duplicate processing | Attempt key/digest dedup; result accepted once for same intent |
| Provider accepts then caller times out | Unknown remote work/cost | Provider status if supported; do not auto-double-send blindly |
| User loses permission while queued | Stale authorization | Recheck at dispatch and effect; hold or cancel unpermitted work |
| Invoice v2 arrives before v1 result | Old AI result poisons v2 | Strict version/digest/attempt checks; no cross-version write |
| Hold becomes active while result in flight | Candidate may be captured, but review cannot use unqualified version | Current reliance guard at protected decision time |

## Outbox/Job candidate conceptual states
`PENDING -> CLAIMED -> RUNNING -> CANDIDATES_RECORDED` with alternative `RETRY_SCHEDULED`, `BLOCKED_RIGHTS`, `FAILED_TERMINAL`, `OUTCOME_UNKNOWN`, `QUARANTINED`. Status names are candidate, **not finalized DB enums**.

## Non-goals
- No exactly-once remote processing claim. **Exactly-once business effect** is approximated only by local unique logical intent and DB consistency; external work is at-least-once or provider dependent.
- No separate AI agent approval authority, no auto-comparison after extraction, no required microservices or Redis/Celery/Kafka until spike evidence.
