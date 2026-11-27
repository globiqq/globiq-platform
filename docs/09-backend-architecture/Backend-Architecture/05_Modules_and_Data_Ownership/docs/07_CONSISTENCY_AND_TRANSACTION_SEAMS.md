# 07 — Consistency, Protected Transactions and Failure Boundaries

**Scope:** Define what must agree; NOT a declaration that a DB, isolation level, broker or event sourcing is selected.

| Protected change | State/decision owner | Same-commit semantics that must not diverge | External/derived work that may lag | Failure safety |
|---|---|---|---|---|
| Invite/activate/suspend/removal | BE-M01 | Membership state, role/grant changes, last-admin invariant, required audit | Email, UI projection | Revalidate on commit; avoid extra active org |
| Recovery approval/execution | BE-M01 | Immutable approved plan, two distinct humans, exact target/admin grant effect + audit | Notification, support ticket | No universal superuser, fail closed when evidence missing |
| Upload version | BE-M04 | New unique version ref, uploader attribution, source fingerprint/ref + required audit | OCR, thumbnail, candidates | No phantom v2 or auto inherited Review |
| Add provenance amendment | BE-M04 | Append claim, immutable references and protected audit | Qualified triage/impact updates | Submission alone does not grant/hold or rewrite |
| Field approval | BE-M06 | Approved exact candidate/field+version snapshot, maker independence/revision, rights/reliance guard, ReviewEvent+audit | Read views | Reject revoked/maker/changed source/hold |
| Confirm link | BE-M07 | Exact two versions + scope + qualified ReviewEvents + independent confirmer + audit | Display projection | Reject ambiguous/partial PO-only link |
| Compare intent/result | BE-M08 | Authorized explicit request, idempotent intent, qualified rule and exact input snapshot + outcome + audit | Finding projection, dashboard | Timeout reconciles; rerun is distinct explicit intent |
| Finding disposition | BE-M09 | Current finding version, qualified action/actor + reason + audit | Notifications | Closure cannot rewrite comparison outcome |
| Protective Hold activation/resolution | BE-M10 | Risk-qualified decision, authoritative hold state + reason/revision + audit | Propagated read views, downstream UI | Protected effects check authoritative hold even if projection late |
| Publish catalog release | BE-M11 | Rights-qualified synthetic snapshot and immutable release ref | CDN/UI browse caches | Reject unqualified dataset or mixed real offer fields |

## Cross-owner atomicity vs orchestration
- *Backend logical consistency* doesn't imply distributed ACID transaction among future services. Stage7 decides whether one transactional core is suitable. For now, keep dependent state changes inside a coherent application operation and enforce owner ports.
- Long-running OCR is outside database transaction. Attempt may be `FAILED`, `UNKNOWN`, `CANCELLED` etc. Candidate status never implies approval; exact naming later.
- `new version → stale prior comparison`: optionally compute freshness directly from input-version/reference at read/effect time; asynchronous materialized stale flags may lag but cannot indicate current safe reliance. No automatic compare.
- `hold → impact`: persist authoritative restriction before/alongside reconciliation signals; never depend on best-effort notification to block an unsafe operation.
- `right revoked → stale cache`: rights check at consequential effect and protected read; do not infer permission from old pre-signed URL or cached Viewer DTO.

## Concurrency cases to probe in Stage6/8/11
1. One user concurrently accepts two organizations in MVP → exactly one active or explicit rejection.
2. Two admins race to remove each other → last active admin cannot be lost.
3. Reviewer opens v1, provenance amendment changes maker list, reviewer clicks Approve → must revalidate revision and identity before commit.
4. v2 appears after v1 link was confirmed → no inherited link/review; old comparison historical and stale where applicable.
5. Compare request retries after network timeout → reconcile same intent ID; do not create another run unless explicit new re-check.
6. Hold activated while comparison is queued/running → no qualified result published under unsafe dependencies.
7. Rights expire between upload and OCR/provider access → block or cancel affected operation without leaking content.
8. Two actors close same Finding → versioned conflict or idempotent outcome preserving reasons.
9. Catalog release built while rights revocation arrives → no publication using now-unqualified source; stale release access policy TBD.

## Decision/invariant direction
Consistent protected changes and required audit are *requirements*. Exact physical transaction scope, transaction manager, async orchestration and retry budget are **Stage7/8/11**, not Stage5 decisions.
