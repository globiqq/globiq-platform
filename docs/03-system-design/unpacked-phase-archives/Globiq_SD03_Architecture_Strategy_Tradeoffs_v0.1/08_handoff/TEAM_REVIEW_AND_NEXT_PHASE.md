# Team review and SD04 handoff — role-specific
**Status:** `DRAFT / LANE A / RESEARCH ONLY / NO APPROVED ARCHITECTURE OR BUILD`  
**Version/date:** v0.1 / 2026-10-25  
**Baseline:** BA00–BA09 Conditional; SD00–SD02 derived studies; no new rights or business permissions.  
**Selected MVP, technology, service topology:** `NONE`.

**SD04 scope after this research:** compare **logical responsibility structures** consistent with O2 baseline and alternate O3/O4, then evaluate module seams, API boundary hypotheses, and data/state/authorization ownership *without committing to deploys*. Return scope/competence uncertainties to BA/Product.

| Role | Read first | Review responsibility / output | May not claim |
|---|---|---|---|
| Founder/Product | Founder brief + ADR | Approve exploration, supply budget/scoping assumptions | Production acceptance of SP-C/O2 |
| BA / domain owner | Decision framing + options | Confirm inherited invariants HC-01…12 and open authority | Grant legal authority itself |
| Backend/Full Stack | Module boundaries + QAS | Potential module seams, data invariants, boundary tests, failure cases | DB schema or API chosen |
| AI Engineers | O3 + scenario challenges | Legitimate testable AI boundary, evaluation vs rules, prompt injection | Model/agent topology selected |
| Data Analyst / Data Engineering | Data boundaries + rights | Rights/lineage/version and independent oracle study | Dataset entitlement assumed |
| UI/UX | Source truth/status and optional partner journeys | Understand unknown/sent/resolved language and human authorization | SP-C+ onboarding mandatory |
| Testing | Scenario challenges + validation backlog | Negative test oracle and cross-option reproducibility | Fixture output is empirical pass |
| DevOps | Evolution readiness + risks | Workload, tracing/cost/rollback/on-call readiness | Kubernetes/microservices mandatory |
| Security/Legal/Trade SME (consult if team lacks role) | Trust + rights scenarios | Competent rights/authority/effect review | Policy guessed by engineers |

## Operational next steps
1. Founder considers approving SD03 research recommendation (not build).
2. SD04 develops logical partitions with anti-coupling rules and compares O2/O3/O4 through QAS.
3. SD05 deepens data/AI/contract feasibility as scoped studies, includes independent specialist design phase handoffs.
4. SD06 UML runtime/workflow diagrams only after structure/semantics are sufficiently understood and annotated; original 45 program unchanged.
5. Request full Lane B approval separately after applicable BA gate and evidence.
