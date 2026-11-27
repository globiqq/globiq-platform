# 09 — Supersession, sign-off and review protocol

1. **Proposal:** Any change names upstream decision IDs (D1/Stage4–Stage8/S10 ADR), reason, evidence class and authority owner.
2. **Impact analysis:** Examine rights, tenant isolation, data lineage, 32 invariants, 41 ops, 16 seams, front/AI contracts, QA and release controls. No retroactive rewrite of ReviewEvent history.
3. **Evidence:** Attach code commit/target environment/test oracles/negative suite/measurements. Source hash and decision date preserved.
4. **Decision:** Independent technical reviewer plus founder/competent business rightsholder where business policy or customer rights changes. Architecture proposer alone cannot grant commercial authority.
5. **Supersession:** Mark old ADR with new reference; never delete old rationale or change status silently. Version contract/schema changes and migrations with rollback strategy.
6. **Release:** Separate `ARCHITECTURE_ACCEPTED` from `BUILD_READY` and `CUSTOMER_RELEASE_AUTHORIZED` in written gates.

## Formal signoff skeleton — intentionally blank
- Proposed baseline ID: `S10-v0.1`.
- Backend owner: `PENDING`.
- QA evidence reviewer: `PENDING`.
- AI/Data, Frontend, DevOps reviewers: `PENDING`.
- Rights/domain authority where relevant: `PENDING`.
- Founder approval + date: `PENDING`.
- Actual product tests: `NOT_EXECUTED`.
- Decision: **`NOT_ACCEPTED`**.
