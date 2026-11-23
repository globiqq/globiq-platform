# Domain language, decisions and invariant map
**Status:** `DRAFT / LANE A / CONCEPTUAL ONLY / NOT APPROVED FOR BUILD`  
**Date:** 2026-10-25  
**Selected solution / architecture:** `NONE`  
**Authority:** BA-00…BA-09 baseline original; SD-00 and SD-01 are derived studies, not a new business authority.

## Why this is not a physical Class Diagram
`DOM-*` names are provisional vocabulary references for conversation and conceptual modeling, NOT code class names, database entities, ORM schemas, APIs, cardinalities, domain services, bounded contexts, or aggregates. BA09-06 explicitly permits UML-EX-01 high-level concept map, and explicitly blocks the implementation data model. No universal country/jurisdiction policy model assumed.

## Bounded contexts of *conversation* (not selected microservices)
- **RJ-02 context/evidence/review**: clarify deal reference, document applicability, evidence and uncertainty (HC-01,02,03).
- **RJ-02 responsibility/action**: separate task performer, competent decision, rights/disclosure and execution evidence (HC-04,05,06).
- **RJ-02 follow-through**: corrections, dispute, admin tracking and business outcome truth (HC-07/08).
- **RJ-01 opportunity**: distinct sourcing and RFQ flow with evidence-labelled facts, may optionally lead to execution (HC-11).
- **Cross-cutting governance/experiment**: source provenance, access/derivation and independent oracle (HC-05/10/12).

These categories are **analysis lenses only**, not service/domain boundary commitments. Changes to category placement cannot authorize new functionality.

## Invariants mapped to source
| Invariant | Must remain distinct | Sources | Negative/exception |
|---|---|---|---|
| INV-01 | Existing RJ-02 usable independently from RJ-01 | Discovery 2.4;HC-11 | User has supplier outside Globiq |
| INV-02 | Business actors vs actual platform members | BA02.2;HC-09 | Partner refuses to register |
| INV-03 | Task owner vs commercial approver vs rights owner vs issuer | BA02.3;HC-04/05 | An admin attempts approval |
| INV-04 | Uploader/custodian vs issuer/authenticity vs rights holder | BA06 DA-03;HC-02/05 | Uploaded forged/out-of-scope report |
| INV-05 | Read vs extract vs index vs train vs disclose rights | BA06 DA-03;HC-05 | Licensed for view, not summarization |
| INV-06 | Action eligibility separate from disclosure eligibility | FR-013;HC-05 | Approved change but data not shareable |
| INV-07 | Review observation vs legally/materially qualified case | BA03-CQ-01…06;HC-03 | Missing context despite visible mismatch |
| INV-08 | Sent, delivery evidence, response, official effect | FR-014/15;HC-06 | Timeout after potential send |
| INV-09 | Correction submitted vs independently verified | BA03.5;HC-07 | Changed file not accepted |
| INV-10 | Administrative closure vs business resolution/dispute/censoring | FR-023/027;HC-07 | Case closed at reporting cutoff unresolved |
| INV-11 | AI suggestion vs ground truth and commercial authority | BA06 GT-01;HC-10 | Prompt injection or hallucinated citation |
| INV-12 | Claimed/live price, capacity and availability must state source/time | Discovery RJ-01;HC-11 | Stale listing / unknown shipping rate |

## Lexical guardrails
Avoid terms **Verified Supplier**, **Shipment Released**, **Passed Documents**, **Resolved Trade**, **AI Approved**, **Delivered** unless corresponding bounded evidence, scope, competent authority and time can be demonstrated. Safer terms: `candidate`, `reported`, `checked for specified fields`, `delivery unconfirmed`, `inconclusive`, `admin closed; business unresolved`, `human review required`.

## Multiplicity and ownership deliberately unset
- Does one order map to multiple shipments/lots, or vice versa? Conditional; preserve refs instead of guessing.
- Do multiple parties possess same copy with different rights? Possible; not infer one global owner.
- Can several authorities concurrently approve? Depends on contractual/policy scope; no fixed universal hierarchy.
- Can a case group multiple observations? Conceptual possibility; actual rules and visibility unsettled.

## Evidence passport minimal conceptual dimensions
`Source & named claim; claimed issuer; uploader; custodian; right holder; applicable lot/transaction/stage/period; version; event time; checking method & verifier; permitted operations and derivatives; uncertainty/contradictions.` This is not a database column list.
