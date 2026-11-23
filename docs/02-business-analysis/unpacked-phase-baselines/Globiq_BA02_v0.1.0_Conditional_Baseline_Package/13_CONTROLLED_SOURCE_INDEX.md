# BA-02.13 — Controlled Source Index and Evidence Limitations

## Primary controlled files

| Source ID | Canonical source | Use in BA-02 | Limitation |
|---|---|---|---|
| SRC-FOUNDER | Founder BA-02 decisions in project conversation, 2026-10-22 | Approval of BA-02-D01..D04 and conditional BA-02 documentation | Does not grant client legal/technical authority or real-world validation |
| SRC-BA01 | `Globiq_BA01_v0.1.0_Conditional_Baseline/00_README.md` | Controlled upstream BA-01 choices BA-01-D01..D05 | Conditional, not an MVP approval |
| SRC-BA01-S | `.../03_STAKEHOLDERS_AND_ECONOMIC_BUYER.md` | S-02 importer and role hypotheses | Buyer/organizational role unconfirmed |
| SRC-BA01-R | `.../07_CANDIDATE_BUSINESS_RULES_AND_DECISIONS.md` | BR-C-01..20 and authority/closure semantics | Candidate rules only |
| SRC-BA01-V | `.../10_VALIDATION_PLAN_RISKS_AND_GATES.md` | V-01..10, VP-01..10, G-01..08 | No experiments performed |
| SRC-DISC-J | `Globiq_Discovery_v0.1.1_RC/02_CUSTOMERS_JOURNEYS.md` | S-02 and RJ-02 reference journeys | Partially synthetic scenario, not observed end-to-end operations |
| SRC-DISC-E | `.../03_EVIDENCE_LEDGER.md` | E-04/E-10 and other evidence provenance | Reported cases do not establish exact failure roots or frequency |
| SRC-DISC-A | `.../06_ASSUMPTION_REGISTER.md` | H-22/H-24/H-25/H-56/H-57/H-64/H-65/H-73 | Hypotheses awaiting testing |
| SRC-DISC-R | `.../07_RISK_REGISTER.md` | R-01/R-02/R-04/R-07/R-08/R-20/R-21/R-23/R-24/R-25 | Identified risks, not successful mitigations |
| SRC-DISC-V | `.../09_VALIDATION_BACKLOG.md` | V-01/V-04/V-05/V-06/V-07/V-08/V-09/V-10 | Planned activities, not outcomes |
| SRC-DISC-H | `.../10_CONDITIONAL_HANDOFF.md` | BR-P-01..10 and prior guardrails | BA questions rather than signed requirements |
| SRC-BA00 | `Globiq_BA_Phase00_v0.1_Draft/02_BA_CHARTER_AND_GOVERNANCE.md` | Prior governance conventions | Earlier draft, not retrospectively signed |
| SRC-SKILL | `Business-Analysis-Skill.md` | Method/trace/epistemic discipline | Not customer or trade-law evidence |

## Source order and change control

1. Explicit founder discussion authorizes **what to analyze and document**, not conclusions about the market or legal authority of a client.
2. BA-01 approved conditional baseline defines prior analysis boundaries; BA-02 refines but does not modify its stored files.
3. Provisional Discovery helps select hypotheses and risks but must retain reported/synthetic statuses.
4. Actual competent policy, legal, contracting and field stakeholders must validate their own authority and process; their evidence will enter in a new controlled release.

No external laws or technical frameworks are represented as legally controlling the Globiq global platform at this stage; no external URLs necessary to prove founder analysis decisions. See `10_TRACEABILITY_AND_COVERAGE.md` and CSV registry for mappings.
