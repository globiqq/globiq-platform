# 10 — Conditional Handoff to Business Analysis / Design

## 10.1 Handoff authorization

**Decision DR-001; DQ-012 APPROVED as direction and conditional handoff only. Formal document baseline acceptance: PENDING.** Provide **RJ-01 & RJ-02** for detailed analysis and provisional design. All field market validation remains pending; the **MVP and production architecture are not approved**. Design team must ask about unapproved behavior rather than treating scenarios as signed requirements.

## 10.2 Handoff matrix

| Domain | Handed to BA | Expected BA output | Not an approved implementation |
|---|---|---|---|
| Customer roles | S-01…S-05 candidates; ecosystem stakeholders | Actors, RACI, economic buyers, permissions | All parties require accounts |
| RJ-01 discovery | Need/search/RFQ/compare/negotiate/approve | Use cases, decisions, exceptional processes, business terms | Live catalog or ranking accuracy |
| RJ-02 execution | Existing deal/evidence/review/notify/inspect/receipt | Processes, event ownership, evidence classes, exception workflows | Automatic tracking/integrated customs submission |
| Document assurance | Completeness vs consistency vs authenticity vs external acceptance | Document types, revisioning, provenance, state definitions | Single generic 'verified' flag |
| Inspection | Conditional independent report; pre/post checks as applicable | Who can attest, why, evidence type, when, expiry, ambiguity | Mandatory inspector account or inspector legal guarantee |
| Multi-firm coordination | Independent and collaborative use hypotheses | Consent/invite/access/withdrawal, fallback/no-response | Always-on multi-party sync |
| Agents | Untrusted inputs, least privilege, human oversight | Safe candidate actions, approval events, rejection & audit | Agent financial/legal autonomy |
| Commercial | No approved BM/price | Requirement impact of billable events and cost reporting | Price display or payment modules automatically |
| Regulatory | Geography-neutral discovery, jurisdiction-specific practice | Jurisdiction/commodity and contract-specific conditional rules | One rule applied globally |

## 10.3 Proposed business questions, not yet requirements

**BR-P-01**: preserve distinct check state, external acceptance state, goods condition state, inspection authenticity state. [DQ-008/09/10; H-53/54/60; R-03/06]  
**BR-P-02**: stage-specific documentary evidence requirements per deal context with explicit cannot-verify. [DQ-009; H-20/21; R-23]  
**BR-P-03**: minimum necessary cross-company access and approvals, including sharing and withdrawal. [DQ-005/07; H-57/65/73; R-01/04/24]  
**BR-P-04**: owner, due event, permitted retry, cancellation, no-response and escalation recorded. [H-22/24/25; R-08/25]  
**BR-P-05**: give source/time, estimated/confirmed/included/excluded status in supplier and offer claims. [H-05/08/49/51/52; R-05/18]  
**BR-P-06**: edits tied to revisions and explicit accountable human approval. [DQ-005; H-18/54/56; R-07/16]  
**BR-P-07**: Inspection reporting uploaded by authorized party does not imply source authenticity, coverage, or final physical condition. [DQ-010; H-66/67/68; R-06/21]  
**BR-P-08**: a participant may use applicable independent functions without partner membership, subject to data rights and actual feasibility. [DQ-006/07; H-64/65; R-10/25]  
**BR-P-09**: meaningful audit of consequential AI/Agent actions and inability to self-authorize restricted actions. [H-56/58/73; R-01/02/07]  
**BR-P-10**: explicitly mark unsupported claims, uncertain screening hits, missing source or stale data. [H-04/50/55; R-05/26]

**Status of all BR-P entries: BA candidate / pending detailed elicitation and approval.** They are **not** official functional requirements as of v0.1.

## 10.4 Requirements Traceability — minimum record format

| Field | Meaning |
|---|---|
| Requirement ID | Stable BR/FR/NFR/UC with revision |
| Statement | Testable, unambiguous sentence, with context |
| Epistemic status | Approved product direction / supported finding / proposed business rule / unknown |
| Source | SRC ID + E/INT evidence IDs and date |
| Hypothesis & risk | H ID, R ID and priority |
| Business decision | DQ/DR ID and approver |
| Process impact | RJ ID, step, roles, optionality, exceptions |
| Artefacts | Activity/Sequence/State diagram IDs, BA/use cases, test scenario IDs |
| Validation gate | Owner, measurable criterion, test result, next review trigger |

**Example complete thread:** E-10 (reported Nafeza/CargoX documentary handling confusion; independent cause unverified) → H-22/H-25 → O-02 → BR-P-04 → RJ-02 exception 'external submission unknown' → candidate UC 'request status' → State 'Awaiting External Acknowledgement' → T-03. A later expert interview can change this chain without invalidating unrelated requirements.

## 10.5 Necessary diagram inventory and boundaries

**Activity diagrams:** AD-01 RJ-01 RFQ and partner discovery + no results/invalid offer, AD-02 RJ-02 document review and human confirmation + incomplete/ambiguous states, AD-03 conditional inspection evidence, AD-04 issue resolution/no-response/escalation.  
**Sequence diagrams:** SD-01 buyer/search/supplier RFQ; SD-02 party->document intake->checks->alert->authorized review; SD-03 inspector report uploaded by party vs issuer verification (only when available); SD-04 cross-party invitation, consent and notification; SD-05 malicious input/unauthorized Agent action blocked.  
**State diagrams:** ST-01 RFQ/offer (draft/sent/replied/expired/cancelled/approved), ST-02 document *internal review* (not supplied/submitted/extracting/inconclusive/pass/discrepancy/revised/withdrawn), ST-03 inspection evidence (not required/requested/submitted/authenticity pending/accepted with scope/rejected/expired), ST-04 task (open/assigned/waiting/escalated/closed/cancelled), ST-05 physical confirmation (not requested/awaiting/attested/disputed/unknown), ST-06 external authority response (not submitted/pending/accepted/rejected/unknown).

These are **candidate diagram inventories**; BA must determine exact legal states, transitions, guards, retries, and timestamps. Avoid simplifying distinct evidential states into one Shipment Verified.

## 10.6 Dependency, responsibility and change control

- Founder/Product approves target/scope and budget; BA refines scenarios/roles/requirements; trade/legal specialists review jurisdiction-specific obligations; Security/Data assess rights and permissions; Engineering selects architecture once inputs are clear; QA formalizes measurable test coverage. These are proposed role assignments, not confirmations from named team members.
- Approval of documentation means decision context was recorded, not that market demand or model performance passed.
- Future interviews or test results must be submitted as Change Request with impacted requirements, diagrams, tests, and release commitments. Record former wording and decision. Change log increment v0.2/v0.3, never overwrite v0.1 silently.

## 10.7 Definition of handoff completion

[ ] Owner reviews the corrected document, signs off its quality as provisional baseline, and accepts conditional nature (separate from DQ-012).  
[ ] Every draft requirement carries evidence and status.  
[ ] Both journeys documented including error, permission, no-response and withdrawal scenarios.  
[ ] Monetary/quality/security claims have no fabricated baselines.  
[ ] Document state and goods state remain separated.  
[ ] Technical dependency and data-license risks explicitly assigned to a test/review.  
[ ] BA/Design version naming and change-control protocol agreed.  
[ ] Field validation backlog and source permissions preserved.

**Exit:** BA may start now; don't claim commercial or technical validation until test evidence exists.
