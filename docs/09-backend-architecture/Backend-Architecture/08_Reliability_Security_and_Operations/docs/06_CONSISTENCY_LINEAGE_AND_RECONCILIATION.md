# 06 — Transaction Boundaries, Holds, Immutability, Reconciliation

## Protected command boundary
At commit/effect time check: identity, active Membership, organization, operation role, case/version/resource, processing and disclosure rights, maker-checker independence, qualified link/rule where relevant, authoritative holds and expected revision. Write protected transition + mandatory audit atomically **if co-located in same DB**. External blob/provider/message not inside DB transaction; design compensations or reconciliation, never assume distributed ACID.

## Races to defeat
- **Review approval vs maker evidence:** if provenance revision/hold changed since reviewer opened form, deny old effect; re-assess.
- **Link confirmation vs Invoice v2:** exact immutable version/scope references, no inheritance; old link historical, dependent result marked STALE when appropriate.
- **Compare vs protective hold:** recheck authoritative current reliance at commit; asynchronously updated read projection is NOT the gate.
- **Role revoke vs queued worker:** current rights and actor/service delegation validated before effect; orphaned outdated job blocked.
- **Two parallel review approvals:** optimistic version/lock and uniqueness; don't produce duplicate ReviewEvents for one logical approval intent.
- **User client retry after response lost:** idempotency result lookup; new command requires a new intent.
- **Hold resolution vs new amendment:** assessment revision check; if changed, deny stale resolution and reopen evaluation.
- **Publish catalog v2 vs rollback v1:** atomic pointer/current published release change; no partial mixture, last permissible release only.

## Historical truth vs current reliance
Keep immutable exact-source bytes/checksum, DocumentVersion, ReviewEvent, LinkConfirmation, ComparisonRun and Outcome, Finding disposition history. Independently calculate `freshness` and `qualification/reliance`; a current `HELD` or `STALE` never rewrites historical `MATCHED/POTENTIAL_DISCREPANCY`.

## Reconciliation jobs (owner + invariant)
1. `upload_orphan_reconciler` (Document Owner): staging blobs uncommitted/quarantined; never attach to wrong version; deletion only with ownership/retention proof.
2. `outbox_reconciler` (Job Owner): committed intent without dispatch; requeue if eligible, account for retry budget.
3. `job_lease_reconciler` (Job Owner): claimed expired/worker crash; distinguish remote unknown from safe requeue.
4. `blob_lineage_verifier` (Document Owner + DevOps): DB version ref -> exact content digest; quarantine mismatches.
5. `hold_dependency_rebuilder` (Reliance Owner): authoritative holds + version graph -> derived projections; no false CURRENT exposure.
6. `catalog_release_verifier` (Catalog Owner): published pointer only to qualified release with truthful `origin_class` and rights.
7. `audit_sequence_checker` (Audit Owner): protected event reference/transaction and immutable lineage, with restricted evidence and alert.

Every reconciler is **idempotent, tenant-scoped, audited where changing protected state, rate-limited and observable**. A reconciler cannot create a new approval, grant or external action in the name of a human without a qualified authorization event.
