# BA09-06 — UML and Design Exploration Boundary
> **CONTROLLED CONDITIONAL BA-09.** User delegated continuation, final document compilation and release after QA on 2026-10-25. BA-09-D01…D07 are **analytical methods adopted under delegation**, NOT individually founder-voted decisions. BA-01…08 original conditional baselines are UNCHANGED. No customer-validated AS-IS, chosen A/B/C/D, approved TO-BE/MVP, rights, source access, test execution, signed oracles, AI model or architecture/build authorization. All source-stage open decisions, V-01…10, BA07 F-01, BA08 QF-01…11 and CP-01…04 retain their status.

## Formal answer to UML timing
After BA09, **exploratory**, explicitly marked hypothetical UML/business diagrams can be prepared (conceptual domain map, candidate use-case, alternative-specific swimlane, event distinctions, trust/source context and independent AI evaluation sequence). They are not implementation architectures or binding selected system behavior. System Design may proceed with learning/uncertainty reduction on Lane A; Lane B remains blocked pending its own gates.

## Candidate UML views and constraints
| ID | View | Allowed | Prohibited | Source |
| --- | --- | --- | --- | --- |
| UML-EX-01 | Domain vocabulary / high-level concept map | Business need, document, evidence, party, claim, authority and outcome | NO class attributes, DB cardinalities or code entities selected | BA-01;BA-02;BA-04;BA-05 |
| UML-EX-02 | Use-case hypothesis map | Actor goals; manual vs digital alternative interactions | NO actor competence, legal authority or selected functionality inferred | BA-02;BA-03;BA-07 |
| UML-EX-03 | Activity/swimlane candidate (RP-01) | Variant process A/B/C/D with unknown/exception branches | NOT observed AS-IS; NOT selected TO-BE | BA-03;BA-07 |
| UML-EX-04 | Conceptual state distinctions | Review/case, action/disclosure, sent/delivered, close/resolved | NOT implementation lifecycle FSM or uniform company policy | BA-04;BA-05 |
| UML-EX-05 | Candidate system context/trust boundaries | Potential client company, external org, rights owner, evidence class | NOT selected integrations, cloud components or information rights | BA-02;BA-06 |
| UML-EX-06 | AI evaluation conceptual sequence | Independent oracle, data rights, test input, model/non-AI comparison and reviewer | NOT model/agent topology, tool permissions or production action | BA-06;BA-08 |

## Diagram metadata requirement
Every diagram should say `Exploratory / Candidate`, selected alternative = `NONE`, source IDs/versions, open gates and QF/CP where relevant, competence limits, not approved for implementation, owner and date. UML arrow does not confer a business permission, data right or source-of-truth status.

## Candidate design study path
1. Choose research question and likely applicable alternative(s), not production scope. 2. Import source-qualified need/decision/requirement. 3. Mark right/authority/oracle/data dependencies. 4. Generate multiple conceptual variants including process-only comparator. 5. Challenge with AC/UP/NT/FT and measured labor/cost. 6. Record unresolved design decisions and candidate ADRs. 7. Hand back business questions to competent domain authority. 8. Request formal selected scope separately before committed architecture.

## Forbidden diagrams as approval
Do not label deployment, service/data/AI agent architecture, persistent state-machine or screen designs as approved; do not reverse-engineer supposedly global clearance rules, legal responsibilities, customs APIs or all-partner onboarding without validated context.
