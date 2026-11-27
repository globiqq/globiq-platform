# 12 — Decision-Spikes and Evidence Required

These are **tasks to execute**, not completed tests. Assign owner and log date/environment/code commit/results before any tech lock.

| Spike | Scope | Pass/exit evidence | Owner | Priority |
|---|---|---|---|---|
| SP-01 | Django/DRF vs FastAPI protected vertical slice | Executable same cases, tenant/object/field auth, version/review transaction, migration and error semantics; signed comparison notes | Founder Backend + Aya | P0 |
| SP-02 | PostgreSQL DDL and tenancy | Transactional version/hold+audit; FK preventing cross-tenant link; RLS alternative including pool/session behavior; concurrency conflict tests | Backend + Aya + Samar | P0 |
| SP-03 | Source object storage | Scoped upload, hash/scan, unauthorized download, signed-URL revocation window, server proxy fallback, restore reference check | Backend + Samar + Aya | P0 |
| SP-04 | Async job delivery | DB outbox/lease vs broker candidate; crash between commit and dispatch; duplicate/out-of-order AI results; queue age and recovery | Backend + Ragab + Samar | P0 |
| SP-05 | AI model/provider adapter | Synthetic-first fixtures and permitted ground truth; candidate provenance, missing evidence, cross-version safety, costs/accuracy; no real-provider egress without rights | Ragab + Aya + rights owner | P0 |
| SP-06 | Auth/session + hold effect-time | Deny admin-only, viewer detail, revoked role, maker self-approval, delayed hold worker, dual-account same-person known conflicts | Backend + Aya | P0 |
| SP-07 | Read path & browse-only volume | Pagination, no catalog claims, synthetic release rollback, p95/p99 per operation | Backend + Mostafa + Aya | P1 |
| SP-08 | Recovery & restore | Restore DB/blob/audit lineage, reversible migrations, compromised last-admin account tabletop; no live emergency recovery without approved operators | Backend + Samar + Aya | P0 |
| SP-09 | Human workload & economics | Measure review minutes, false-alert rates, per qualified case cost (not only OCR per page) | Founder + Ragab + Aya | P1 |

## Release/architecture gates
- **Gate S7-G1:** technical owner signs preferred topology and framework after SP-01 & SP-02.
- **Gate S7-G2:** security/QA review signs tenancy/field auth and revocation after SP-03, SP-06.
- **Gate S7-G3:** durable processing is selected after SP-04; no broker cargo cult.
- **Gate S7-G4:** rights and business gate for real files/provider/retention external (out of stage), do not bypass.
- **Gate S7-G5:** Finding closure/rule-publishing authority approved before enabling protected mutation.
- **Gate S7-G6:** before Stage10 baseline, all P0 design gates have owner, evidence, residual risk or explicit `BLOCKED`.

## Risk release posture
Can proceed with Stage8 theoretical reliability/security design and Stage11 candidate design under documented assumptions. Cannot declare build-ready for customer documents or production without execution/approval gates.
