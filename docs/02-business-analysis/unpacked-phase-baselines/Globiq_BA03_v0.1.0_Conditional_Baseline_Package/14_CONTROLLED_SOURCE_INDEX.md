# BA-03.14 — Controlled Source Register and Evidence Limits

## 1. Canonical upstream files (located in working project, not silently overwritten)

| Source ID | File / location | Basis and limit |
|---|---|---|
| SRC-DISC-J | Discovery `v0.1.1-RC/02_CUSTOMERS_JOURNEYS.md` | S-02 and RJ-02 **reference journey**; mixed reported/hypothetical |
| SRC-DISC-E | Discovery `v0.1.1-RC/03_EVIDENCE_LEDGER.md` | E-04 and E-10 reported concerns; unverified root causes |
| SRC-DISC-V | Discovery `v0.1.1-RC/09_VALIDATION_BACKLOG.md` | Proposed V-01..V-10 validation; not conducted |
| SRC-DISC-H | Discovery `v0.1.1-RC/06_ASSUMPTION_REGISTER.md` | H-* assumptions remain unvalidated |
| SRC-DISC-R | Discovery `v0.1.1-RC/07_RISK_REGISTER.md` | Risks; not evidence mitigations work |
| SRC-DISC-G | Discovery `v0.1.1-RC/10_CONDITIONAL_HANDOFF.md` | DQ/BR-P governance and conditional handoff |
| SRC-BA01-VAL | BA-01 `04_VALUE_PROPOSITION_OBJECTIVES_AND_METRICS.md` | BO-01..06; K-01..10, no targets |
| SRC-BA01-CON | BA-01 `06_BUSINESS_CONCEPTS_AND_SCENARIOS.md` | Trade Context + Exception Case and negative scenarios |
| SRC-BA01-RUL | BA-01 `07_CANDIDATE_BUSINESS_RULES_AND_DECISIONS.md` | D04/D05; BR-C candidate |
| SRC-BA01-ALT | BA-01 `08_ALTERNATIVES_AND_COMMERCIAL_HYPOTHESES.md` | Includes incumbent platforms/services comparison; no winner |
| SRC-BA02-GOV | BA-02 `05_DELEGATION_AND_APPROVAL_GOVERNANCE.md` | Delegation and domain authority, not actual client grants |
| SRC-BA02-ORG | BA-02 `06_CROSS_ORGANIZATION_OPERATING_MODEL.md` | D01/D02 organizational/rights bounds |
| SRC-BA02-RUL | BA-02 `08_CANDIDATE_BUSINESS_RULES.md` | BRP-01..28 candidate, no production policy |
| SRC-BA02-OD | BA-02 `09_DECISION_AND_DEPENDENCY_REGISTER.md` | D01..04 and 12 inherited open decisions |
| SRC-BA02-VAL | BA-02 `11_VALIDATION_AND_READINESS_GATES.md` | Rights and risk gates open |
| SRC-FOUNDER03 | Current BA-03 discussion / 2026-10-22 | D01..04 & conditional review/documentation founder-approved; not field data |

## 2. Precedence and control

Newest founder **direction** is authoritative for scope of BA-03, but does not overwrite Discovery evidence limitations or actual rights held by clients. Where an older Tasdeer proposal or marketing story conflicts with Discovery baseline, Discovery controls evidence boundaries (DQ-013). The files listed above are **referenced** rather than repackaged/relabelled as independently verified. This BA-03 ZIP contains derivative analytical work, not original customer proprietary data.

## 3. Source integrity check

See `registers/SOURCE_HASHES.csv` for SHA-256, current working-container filename and presence checks of canonical referenced files. ZIP release hashes protect package bytes only. A content hash does not establish whether underlying report/event is true or legally usable.
