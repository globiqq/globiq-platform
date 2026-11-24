# BA-05.3 — Requirements Taxonomy, Quality & Governance

> **Control statement:** Founder-approved conditional ANALYTICAL baseline. All STQ/FR/QR, AC/UP and owner fields are candidates. No customer source/policy grant or field AS-IS validated, and no TO-BE, MVP, architecture, product backlog, technology, numerical targets or consequential automation approved. G-03 remains OPEN.

## Requirement classification and permissible interpretation
| Type | Question | Gate |
| --- | --- | --- |
| BRQ/BN | Business need and objective | Solution-neutral; retained candidate BN-01..08, BA01 BO-01..06 |
| STQ | Stakeholder need | Role, outcome and scope — never screen/portal mandate |
| FR | Functional behavior candidate | Only when chosen alternative makes such behavior relevant |
| QR | Quality requirement candidate | Truthfulness, authorization, rights, usability, auditability; targets TBD |
| TR | Transition requirement | Not specified before verified AS-IS and alternative selection |
| Rule reference | BA04-RC and competent sources | No transmutation of candidate policies to requirements |

## Verification and validation are different
`Track A`: Is the proposed behavior and invariant clearly stated and verified by a competent, scope-specific Test Oracle against positive, negative, unknown and conflicting cases?
`Track B`: Do actual S-02 stakeholders need it? Does a chosen alternative improve net effort/authorized outcomes against plausible comparators, with rights, false alerts, onboarding and economic-buyer costs included? Passing one track never passes the other.

## Requirement quality checklist
1. Necessary and source-attributed; no invented interview or performance evidence.
2. One principal outcome per statement; cross-referenced shared constraints rather than duplicate implementation commitments.
3. Explicit trigger/preconditions, applicable scope, authority, normal and refusal/unknown outcomes.
4. Verifiable scenario, evidence, independent competent oracle and unexecuted/approved status.
5. Alternative-bound FR/QR; platform functionality not inferred for process-only Alternative A.
6. Approval track separated: source approval, evidence level, requirement quality, customer signoff, implementation selection.
7. Changes to inherited policy or KPI require versioned competent review, not analyst reinterpretation.

## Lifecycle labels
`CANDIDATE` → `DESK-VERIFIED DRAFT` (not customer validated) → `CLIENT-VALIDATED NEED` (if evidence) → `ALTERNATIVE-CONDITIONED PROPOSED SPEC` → `APPROVED FOR DEFINED BUILD` only with scope/rights/owner/QA signoff. This sequence is a **suggested governance model**, not a state machine or current completed transitions.

## Minimum candidate record
ID, type, source and status, stakeholder and claimed need, conditional applicability, statement, decision/rule links, prohibitions, unknown/conflict, oracle and test, value-validation link, open dependencies, owner and approval, version history. Dataset is in `registers/REQUIREMENT_REGISTER.csv`.
