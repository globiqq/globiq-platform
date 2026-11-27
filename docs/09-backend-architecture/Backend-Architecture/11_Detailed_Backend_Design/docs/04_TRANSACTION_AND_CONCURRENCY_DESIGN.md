# 04 — Command transactions, race protection and consistency

## Design contract for all protected commands
1. Resolve trusted identity/session + active membership, stable person equivalence if known, tenant from the server-side resource graph. Never trust role/org/user in request body.
2. Resolve current rights for **operation, purpose, source and derivative** and exact resource. Unknown/expired/revoked => deny/hold affected effect.
3. Validate exact DocumentVersion, scope, maker qualification, review/link/rule/hold revisions and the command's own expected revision.
4. Inside a candidate **single local UoW**: recheck decisive authoritative state under suitable locking/compare-and-swap; persist immutable decision / owner state + required redacted audit + idempotency result/outbox intent where required.
5. Commit (or report `UNKNOWN` and reconcile if client sees ambiguous completion). Notifications/AI external network calls happen **after** transaction, under separate permission checks.
6. Render a rights-scoped response; retry after timeout never bypasses current read authorization.

## Transaction T01 — organization onboarding / membership
- Race: two invitations accepted concurrently into two organizations. Use DB partial unique membership guard `(user_id) WHERE state='ACTIVE'` and conflict mapping; only one may become active.
- Last-admin checks are serialized with AdminGrant revision under org lock/revision; recovery separate with two genuinely independent people and proof, blocked until named operators.
- Admin grant does not imply operational role; REMOVED membership ID never returns ACTIVE.
- Required audit committed with transition. No client-supplied is_admin, member role or org IDs are authorization facts.

## T02 — CommitDocumentVersion (O13)
**Before external processing:** verify synthetic/permitted rights, upload intent owner + case + digest + immutable object existence/quarantine clearance, mark upload intent committed, insert DocumentVersion vN and uploader MakerContribution, required audit + optional extraction outbox intent in one DB unit. Object storage cannot participate atomically; any staged orphan or DB reference to missing bytes is reconciled and cannot be silently treated as valid.

## T03 — ConfirmFieldReview (O21)
```text
BEGIN candidate UoW
  resolve reviewer's active membership/operational Reviewer/rights/security lock
  read exact version + qualified maker/provenance revision + field evidence refs
  verify reviewer stable person not in known/qualified maker set
  obtain authoritative current hold/rights snapshot with revision guard
  enforce expected_provenance_revision and expected_review_revision
  INSERT immutable ReviewEvent with reviewed field set + exact version/scope
  INSERT required DecisionAuditRecord
  record idem outcome in same UoW
COMMIT; on revision race -> 409 / HOLD or re-evaluate
```
Do not hold a DB transaction open over OCR or remote evidence calls. If qualified maker set cannot be established, do NOT substitute uploader only as an exhaustive guarantee.

## T04 — ConfirmVersionScopeLink (O22)
Resolve two exact versions under same authorized case and org; require adequate ReviewEvents for both and explicit shipment/lot/line mapping; actor must be independent from makers of *both* versions. Same qualified Reviewer may confirm both source reviews and link. Lock/recheck review, maker, scope and holds revision at effect time, commit immutable VersionScopeLink + audit + idempotency. Shared PO or case alone never qualifies link.

## T05 — RequestComparison (O23/O24)
Accepted intent is **not** successful comparison. Qualify actor Contributor/Reviewer, exact versions and link, linked ReviewEvents, qualified rule revision, fields/UOM/scope, source rights, no material holds. Persist a version-bound ComparisonIntent; execution stores immutable outcome (`MATCHED` or `POTENTIAL_DISCREPANCY` only if qualified; otherwise `NOT_RUN`/`INCONCLUSIVE` with reason). On new v2, a historical run remains attributed to v1 but not CURRENT. Explicit Re-check is a fresh intent/key, and the latest snapshot must be qualified again.

## T06 — Evidence Amendment / Hold (O31–O35)
Submission appends a claim with rights-bound evidence, never rewrites original maker facts and never auto-unholds. Credible material risk triggers narrow, authoritative protective hold; deterministic system guard for provable conflict + independent human triage remains **D1.31 recommended**, not a new founder approval. Activation/resolution verifies current hold/evidence and dependency revisions and writes mandatory audit; dependent read projections can lag, **protected effects cannot**.

## T07 — Catalog release
Proposed synthetic release stores dataset/release/source references and visible `DEMO` markers. Publishing requires source/derivative disclosure rights + founder/data owner gate **G10-11**. Atomic active-release pointer flip, immutable older release retained, rollback to *previous qualified permitted release only*. No real supplier or stock assertions.

## T08 — Finding closure and commercial rule publish
**No active command/endpoint** for disposition (`O29/O30`) or rule publisher while G10-03/04 unresolved. Design can include append-only candidate record shapes for later authorization review, but cannot implement `Reviewer` closure by assumption.

## Concurrency / failure oracles
| Interleaving | Correct response |
|---|---|
| Page opens before role revocation | Effect-time denial on commit |
| Maker discovered before Review commit | expected provenance revision mismatch; fail/hold |
| Hold activation while comparison computes | current-reliance fails before positive reliance is exposed |
| Link v1 reused for Invoice v2 | deny/new review+link required |
| Same key, same intent retry after commit | same reference if caller may still view; otherwise restricted reply |
| Same key different request | conflict |
| Provider result returns after new version | only original attempt/version eligible to receive it |
| Audit cannot be committed with decision | abort protected effect / reconcile unknown outcome |
| Job delivered twice | idempotent consumer by attempt/digest; no duplicate field approvals |
| Two admins try remove last admin | at least one transaction blocked by last-admin guard |

## Explicit non-choice
No isolation level (`READ COMMITTED` vs `SERIALIZABLE`), row lock granularity, idempotency TTL, ledger retention duration, or distributed exactly-once claim is frozen. The Stage9 PostgreSQL spike must prove chosen scheme under actual concurrent clients.
