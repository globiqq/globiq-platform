# SD-00 Gate and Risk Ledger

## Document gate: draft
- [x] Original BA source/BA09 status recorded without claiming production approval.
- [x] Distinguish RJ-01 / RJ-02 and SP-A/B/C/D/C+.
- [x] Candidate diagram catalog with 15 + 15 non-identical primary scenarios.
- [x] Illustrative conceptual sources prepared with no implied integrations or full production FSM.
- [ ] Full semantic review by business, AI, Backend, Data, Security and founder.
- [ ] PlantUML and Mermaid renderer validation (not available locally in this initial pack).
- [ ] Complete 45-diagram production (this pack intentionally provides catalog + seven exploratory seeds only).
- [ ] Signed scoped Lane B approval / rights / customer oracle — NOT EXPECTED FROM SD-00.

## High-consequence issues to track
| Risk | Why it matters | Default behavior |
|---|---|---|
| R-SD-01 Unapproved scope becomes architecture | SP-C or any option accidentally treated as committed | Source labels, proposed ADRs, build gate |
| R-SD-02 Unauthorized cross-company data access | Tenant and rights holder are distinct | Fail closed on unknown entitlement; independent disclosure |
| R-SD-03 AI hallucination or prompt injection | Trade docs may be attacker-influenced | No self-authorized tools; independent evidence baseline |
| R-SD-04 Status collapse | Sent/delivered/responded/verified/resolved conflation | Separate proof/status claims, unknown preserved |
| R-SD-05 Diagram duplication | 15 sequence+15 activity duplicate semantics | Distinct questions/entry/exit; registry review |
| R-SD-06 Premature tech commitments | Early class/component diagrams mistaken for schema/services | Concept model ≠ implementation; defer selected topology |
| R-SD-07 Business evidence credibility | Conditional BA as customer-validated reality | Field validation/competent oracle still pending |
| R-SD-08 Time and effort blind spots | More automation increases burden | Full operational costs and false-alert impact |

## Practical acceptance criteria for each diagram
1. No contradicted source statement, no implied rights/authority.
2. Traceable to specific original BA ids and scope/version.
3. Explicit alternative and maturity status, documented owner.
4. Negative / unknown / failure paths where pertinent.
5. No invented external response, regulation, API integration or AI autonomous act.
6. Editable `.puml` or `.mmd` and human-reviewed rendered view.
7. Cross-diagram state/actor/trigger consistency.
8. Diagram not claimed production-ready without Lane B gate.
