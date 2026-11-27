# 17 — Stage12 Conditional Implementation Planning Handoff

## Goal
Translate Stage11 candidate design into dependency-aware implementation tasks and real validation plan, **not** auto-authorize full build or customer launch.

## Suggested milestones (not calendar commitments)
1. **M0 — Evidence & ADR guard:** fix reference input SHA, choose pilot-free synthetic fixture set, formalize P0 oracles and open policy gates.
2. **M1 — Framework spike:** implement same Review/Link/Auth slice in Django/DRF and FastAPI (SP-01); record code quality, tests and maintainability; decision authority signoff separately.
3. **M2 — PostgreSQL/tenant spike:** real migrations/roles/composite FKs/unique partial index/row locking or optimistic versioning; test pooled isolation and concurrency.
4. **M3 — P0 Golden Path:** authenticated synthetic Case -> immutable Invoice/PL versions -> candidates (fake adapter) -> independent review/link -> explicit compare -> safe Viewer DTO, audit.
5. **M4 — Holds, revisions & replay:** provenance amendment, independent qualification, narrow holds with effect-time gates, version change stale, idempotency and unknown reconciliation.
6. **M5 — Worker & secure object adapter:** private synthetic blob + digest, outbox and crash/retry tests; rights gate blocks real data.
7. **M6 — QA/operations:** automated P0 security tests, static negative tests, worker errors, restore drills, metrics, cost/perf measurements.
8. **M7 — Architecture acceptance gate:** reconcile Stage9 evidence; if passes, record named accepted ADRs; otherwise revise Stage11 candidates. No real-user release without separate rights and product gate.

## Role handoff
- **Backend/Founder:** implementation owner of core + transaction semantics, secure auth and conditional ADR; no assumed customer rights.
- **Ragab AI/Data:** extraction candidates, source-linked fixtures, label/provenance evidence, synthetic dataset licensing.
- **Mostafa Frontend:** typed contract consumer, safe DTO/Status display, no provider direct access.
- **Aya QA:** test evidence for all P0 and negative paths, no report PASS without product environment.
- **Samar DevOps:** secure staging, DB/storage credentials, telemetry and recovery with safe synthetic fixtures.
- **Competent business/rightsholder:** rule publisher, finding closure, real document/derivative permissions and real pilot privacy.

## Stage12 packet definition
Tasks with owner, dependencies, source IDs, implementation touchpoint, acceptance oracle, negative cases, expected failures, rollback/recovery, evidence environment and signoff owner. No calendar/time/cost guesses until actual measured capacity and team commitments.

## Open gates carried unchanged
G10-01..12 remain open from Stage10. `S10-ADR-01..11` are conditional. Product P0 and Postgres/Framework/DR evidence required before architecture acceptance.
