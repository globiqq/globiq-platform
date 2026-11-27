# 14 — Test design, ownership and handoff

## Coverage (design only)
- **52 test candidates**, all `NOT_RUN`; `32 invariant-linked tests` + `20 additional negative/integration challenges`.
- **36 entity concepts**, **29 relationship statements**, **14 access patterns**, **16 risk entries**.
- See `registers/STAGE4_TEST_CANDIDATES.csv` and `registers/STAGE4_INVARIANTS.csv` for every oracle/reference.

## Reviewer responsibilities
| Role | Review expected | Not allowed to silently assume |
|---|---|---|
| Founder / Backend | Domain identity, reference integrity, effect-time guards, data owners, consistency candidates | Signed-off physical schema, implemented auth or production SLA |
| Ragab / AI Data | Candidate fields, evidence locators, provenance capture, trade-flow-to-fictional dataset, per-family qualification tests | Authority to approve human decisions or share real docs |
| Mostafa / Frontend | Distinct status axes, Viewer-safe DTO shape, explicit version and stale/hold presentation | Hiding a field in CSS equals access control |
| Aya / QA | Execute synthetic fixtures, tenant/maker/rights tests, revision propagation, provenance negative tests | Tests pass because a CSV exists |
| Samar / DevOps | Safe local/staging boundaries, storage/log hygiene, secrets, restoreability, observability needs | Authority to grant data rights or approve compliance |

## Stage 5 handoff checklist
- [x] Logical candidate entities and source owners described.
- [x] Cardinalities and uncertainties explicit.
- [x] Cross-cutting invariants, histories and source rights defined.
- [x] Read/write patterns and consistency candidates identified.
- [x] Multi-axis status model separated.
- [x] API and module responsibility questions enumerated.
- [ ] Actual test executions / test oracle signed off — NOT RUN.
- [ ] Qualified real customer rights and confidentiality — OPEN.
- [ ] Database/ORM/index and deployment selected — deliberately deferred.
- [ ] Physical migrations and running backend — not part of Stage 4.

## Stage 5 decomposition questions
- Which responsibility owns `Membership/AdminGrant`, `TradeCase/DocumentVersion`, `Evidence/Rights`, `FieldReview`, `Link/Comparison`, `Finding`, `CatalogRelease` state?
- Can modules store references and invoke authorization without cross-module foreign writes?
- Which transitions need local consistency and which can use safe eventual read projections?
- Which AI/Data candidate contracts are synchronous vs potentially slow, without choosing a broker yet?
- Which read models have independent field-level disclosure profiles and retention rights?
