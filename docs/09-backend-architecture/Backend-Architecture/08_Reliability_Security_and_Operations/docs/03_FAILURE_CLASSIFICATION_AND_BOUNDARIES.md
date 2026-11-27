# 03 — Failure Taxonomy and Safe Behavior by Boundary

## Classification — distinguish before retry
| Class | Observable situation | Status interpretation | Default action |
|---|---|---|---|
| F01 deterministic validation | Invalid unit/field/schema | Definitive rejection | Correct input, do not retry blindly |
| F02 authz/tenant/rights | Forbidden or no acceptable proof | Denied/Held | Fail closed; no fallback to admin/worker token |
| F03 stale revision/hold | DocumentVersion changed, membership revoked, hold activated | Conflict / not eligible | Re-fetch authorized revision and re-evaluate by qualified actor |
| F04 DB transient | Connection reset/deadlock/lock timeout | May be unknown after attempted commit | Check authoritative commit/idempotency before retry |
| F05 DB durable unavailability | No authoritative policy or audit state | Cannot prove protected eligibility | Block effects, safe degraded reads only if independently authorized |
| F06 object upload partial | Blob persisted but version metadata not committed | Orphan/uncertain | Quarantine + reconciler; never attach to another version |
| F07 blob missing/mismatch | DB reference exists, blob absent/hash mismatch | Integrity incident | Hold dependent processing, restore/reconcile, no invented evidence |
| F08 worker crash | Claimed job but no final result | Unknown processing | Lease expiry + idempotent reschedule after rights recheck |
| F09 duplicate/out-of-order result | Old extraction attempt returns after newer version | Stale candidate | Reject or record ignored; never overwrite current qualified fields |
| F10 provider 429/quota | Rate-limited upstream | Retry only if rights, budget and deadline allow | Capped delay with Retry-After, defer and alert backlog |
| F11 provider timeout | Remote may have processed request | `REMOTE_OUTCOME_UNKNOWN` | Query provider if supported; avoid blind duplicate/billing |
| F12 malformed/hostile AI output | Violates schema, hidden instructions, claimed APPROVED | Invalid candidate, not business authority | Quarantine, reject, redact; never execute model-requested tool |
| F13 cache/replica lag | UI looks CURRENT despite new Hold | Stale projection | Authoritative effect-time read or deny; refresh views asynchronously |
| F14 log/audit unavailable | Mandatory audit cannot commit | Protected mutation forbidden | Fail closed; diagnostics only minimal and safe |
| F15 backup/restore inconsistency | DB records and objects restored to different points | Unqualified reconstructed lineage | Hold dependent operations, verify hashes and revisions |
| F16 overloaded service | High API latency, queue depth, worker saturation | Resource pressure | Load-shed low priority, bounded concurrency, tenant fairness |
| F17 secret/session compromise | Stolen token/credential | Security incident | Revoke/rotate, contain, investigate protected effects |
| F18 policy/rule unknown | Not approved comparator/finding closer/recovery actors | Not qualified | Block high-impact mutation; no silent default allow |

## Required per-failure record
Every surfaced incident/technical failure candidate identifies: boundary, initiator, exact immutable resource/version scope, current rights evidence (as a reference), unique intent/attempt, user-safe code, known/unknown outcome, retry eligibility, recovery owner and minimum redacted observability.

## Policy invariants that outrank availability
1. Deny cross-tenant and unauthorized disclosure even during cache/DB outage; never serve private documents from public static fallback.
2. Do not turn a Retry into another ReviewEvent or ComparisonRun for the same intent.
3. Do not equate `timeout`, `cancelled` or `provider accepted` with `not executed` or `business completed`.
4. A queued valid authorization is not persistent permission after role/rights/hold change.
5. AI model failure cannot turn `NOT_RUN` or `UNKNOWN` into `MATCHED`.
6. Preserve source and human decision history through holds, v2 and restore.
