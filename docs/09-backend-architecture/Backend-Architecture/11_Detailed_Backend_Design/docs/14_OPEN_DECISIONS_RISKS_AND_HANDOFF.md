# 14 — Open gates, consequences, safe defaults

## Hard business-policy gates — no silent implementation
- **G10-01:** real source documents and external AI egress rights => block processing real customer bytes.
- **G10-02:** org-wide Reviewer confidentiality for actual customers => synthetic-only current permission assumption.
- **G10-03:** comparison rule publisher/qualification actor => block actual rule publication; can use explicit synthetic test fixture only.
- **G10-04:** who may close findings and what evidence suffices => no authoritative finding disposition endpoint.
- **G10-05:** two distinct independently qualified emergency recovery operators and representation proof => no real recovery execution.
- **G10-11:** catalog source/derivative publication rights => no public unqualified catalog.
- **G10-12:** non-synthetic export/disclosure rights => block external export.

## Runtime/technology gates
- **G10-06:** actual backend P0 tests incl Maker–Checker/tenant/cross-version/holds/audit.
- **G10-07:** Django/DRF vs FastAPI fair SP-01 + PostgreSQL/RLS tenant tests.
- **G10-08:** private object access/revocation and coordinated restore test.
- **G10-09:** evidence-quality OCR + worker crash/unknown outcome.
- **G10-10:** representative load, capacity, cost, SLO, backup objectives and budget.

## Risk classification
1. **Highest impact:** false qualification under stale roles/holds or self-maker review; mitigate commit-time guard+P0 negative tests.
2. **Highest exposure:** cross-tenant or derived-data leakage; mitigate server-authorized refs+DTO allowlists+defense in depth.
3. **Data integrity:** v1→v2 inheritance or hidden missing PDF; immutable refs+digest/restore reconciliation.
4. **Process integrity:** idempotency replay or duplicate outbox; intent binding + revision + unknown reconciliation.
5. **Business risk:** unapproved Finding closure/Rule publication/real data processing; strict feature gate.
6. **Operational risk:** framework/DB/queue selected without real P0/load/DR evidence; ADR conditional.

## Stage11 completion versus acceptance
**Prepared:** logical-to-detailed trace, candidate SQL/ports/HTTP, edge cases, runtime test plan and Stage12 handoff. **Not met:** accepted final ADRs, deployed API, real migrations, security and restore test evidence, real customer data rights, user founder formal signoff. Stage11 can hand off a conditional plan without claiming it is Build-Ready or Release-Authorized.

## Decision by exception
Proceed without requesting founder approval for code organization, DTO separation, safe denial, idempotency shape and documentation. Escalate only policy change, actual vendor/region/budget tradeoff, real-data rights, commercial rule authority, finding closure, reviewer access for real customers, emergency recovery staff, or final architecture signoff. Formal approval lines are deliberately blank.
