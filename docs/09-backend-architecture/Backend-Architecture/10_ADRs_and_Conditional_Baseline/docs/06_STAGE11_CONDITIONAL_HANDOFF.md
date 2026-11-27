# 06 — Stage11 conditional detailed design handoff

## Purpose
Produce a detailed candidate design, not a production lock. Preserve decision status and explicit implementation verification prerequisites.

## Work packages in dependency order
1. **Identity & policy enforcement:** replace `x-user` reference spoof with actual session/auth integration; one active org membership, separate AdminGrant/role, tenant/rights/object/purpose checks; effect-time permission/hold check.
2. **Schema and transactions:** candidate PostgreSQL tables for documents, immutable versions, evidence, provenance amendments, review/link/comparison/findings/holds/audit; FK, uniqueness, indexes, optimistic revisions, tenant boundaries and transaction diagrams. **No RLS presumed secure until tested**.
3. **Public API contract realization:** derive HTTP methods/routes/DTOs from 41 logical operations and 13 schemas; explicit safe Viewer projection, error and idempotency semantics; contract evolution strategy.
4. **AI adapter boundaries:** scoped upload/processing intents; replaceable mock/fake extraction; strict output digests/evidence/attempt; no automatic approval.
5. **Protected transition sequence:** standalone isolation guards on Review/Link/Compare/Hold, immutable audited decisions, stale vs hold vs outcome separation.
6. **Job/storage integration candidates:** transactions/outbox/leases/failure and recovery, private bytes/quarantine access, revocation model.
7. **Catalog publication:** synthetic browse-only releases, provenance labels and denied unqualified publication; never depend on Marketplace to create a trade case.
8. **Security/observability:** negative tests, secrets, redacted telemetry, audit retention planning, incident and restore runbooks.
9. **Validation handback:** actual P0 tests, Django/FastAPI A/B, PostgreSQL/RLS, object store, worker crash, backup/restore, performance and cost.

## Cannot be silently activated
- Real source documents and third-party processing; org-wide reviewer real-customer confidentiality; external data export; commerce rule publication or finding closure; live emergency admin recovery; cloud/provider commitments; SLA/RTO/RPO claims.

## Nonfunctional handoff
Every proposed table, API, queue/event, auth policy or worker has: source decision ID; data rights; state owner; expected failure; audit oracle; negative test; ADR status; unresolved gate. A successful detail design is not a product runtime pass.
