# 03 — ADR consolidation, status and traceability

Stage7 contained 8 candidate ADRs and Stage8 contained another 8. Stage9 lists all 16 `PROPOSED_NOT_VERIFIED`, with `product_approved=NO`. Stage10 reorganizes them into 11 canonical cross-cutting ADRs to remove overlap and make review gates clear. Source records are **not** deleted, accepted, or superseded automatically. Canonical ADRs are *provisional synthesis*, not recorded supersessions.

| Canonical | Topic | Source ADR(s) | Status |
|---|---|---|---|
| S10-ADR-01 | Modular core topology | S7-01, S7-08 | Recommended, not validated |
| S10-ADR-02 | Framework | S7-03 | Deferred selection |
| S10-ADR-03 | PostgreSQL and tenant persistence | S7-02 | Recommended, not validated |
| S10-ADR-04 | Protected API and contracts | S7-04, S8-01 | Recommended, not validated |
| S10-ADR-05 | Durable jobs/retries | S7-05, S8-02, S8-06 | Recommended, not validated |
| S10-ADR-06 | Private immutable bytes | S7-06, S8-03 | Recommended, not validated |
| S10-ADR-07 | Review/link/rules | S7-07 | Proposed; commercial policy gated |
| S10-ADR-08 | Authorization and holds | S8-01, S8-07 | Proposed; competent policy gated |
| S10-ADR-09 | Audit/idempotency/telemetry | S8-04, S8-02 | Recommended, not validated |
| S10-ADR-10 | Restore/capacity | S8-05, S8-06 | Recommended, not validated |
| S10-ADR-11 | Synthetic scope/release | S8-08, S7-08 | Scope gated |

Complete 16-to-11 mapping is in `registers/ADR_SOURCE_CROSSWALK.csv`. Each ADR includes context, rejected alternatives, consequence, validation requirements and review triggers. Do not assert this consolidation is signed approval for Stage7/8 ADRs.
