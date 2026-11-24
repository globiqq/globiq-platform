# SD04 handoff — who needs what (not 10 people reading everything)
**Status:** `DRAFT / LANE A / CONDITIONAL EXPLORATION — NOT APPROVED FOR BUILD`  
**Date:** 2026-10-25 | **Decision:** Founder accepted **O2 as exploration baseline**, **O3 conditional worker study**, **O4 possible future**, NOT a deployment or product-scope authorization.  
**Source:** BA00–09 conditional; SD00–03 exploratory; selected SP-A/B/C/D and MVP `NONE`.

| Role | Recommended first files | Review question and contribution |
|---|---|---|
| Founder/Product Owner | README; `07_review/BOUNDARY_DECISION_LOG_AND_OPEN_GATES.md`; `07_review/OPEN_DECISIONS.csv` | Do module lens + O2 exploration remain suitable despite unselected SP approach? Confirm decision owners, not build. |
| AI Engineers (each) | LM-12 card; `IC-21`; RW-08; `FIT-08/11`; `03_ownership/AUTHORITY_AND_RIGHTS_MODEL.md` | Compare AI vs deterministic baseline, source rights, prompt injection, tool restrictions and independent oracle. No model/agent topology yet. |
| Data Analyst | DOM owner matrix, rights matrix, LM-03, LM-11/12 | Source freshness, lineage, derivatives and whether valid oracle labels exist. |
| Backend/Full-Stack Engineer | All module cards, 26 interactions, contracts, consistency document | Enforce ownership, avoid ORM coupling, define command/query seams and race semantics. No chosen DB or HTTP contract. |
| UI/UX Engineer | RW-01/03/05/06/07 + LM-08/09/10 | Show unknown, sent vs delivered, admin closed vs business resolved, optional partner participation; prevent implied authority. |
| Testing Engineer | `07_review/FITNESS_TEST_CANDIDATES.csv`; runtime walkthroughs; risks | Build future negative/contract test oracles and identify gaps in competent verification. |
| DevOps Engineer | Consistency/failure document; `FIT-10/12/13`; SD03 evolution plan | Propose measured workload/monitoring/recovery evidence before O3/O4; do not presume Kubernetes. |
| Domain/Security/Legal reviewer (consulted as needed) | Rights model, open decisions, HC crosswalk | Validate competence/rights/official source claims; engineering cannot grant them. |

**Review format:** For each flagged finding record source ID, violated invariant, affected LM/IC/diagram, competent owner, proposed amendment and whether it reopens a BA decision. Do not silently overwrite BA source.
