# BA-01.7 — Business Rule Principles, Materiality & Case Decisions

## 1. Status and use

All `BR-C-xx` below are **candidate business rule formulations** derived from founder-approved *principles* and Discovery BR-P questions, for BA-02/BA-04 review by authorized business/policy owners. They are **not approved global regulations or build-ready system requirements**. Founder-approved principles DQ-005, DQ-008/09/10, BA-01-D04, BA-01-D05 are documented directions; thresholds, issuer verification, obligations, precedence, roles and country rules remain open.

## 2. Candidate rule register

| ID | Candidate rule / invariant | Provenance | Owner and status |
|---|---|---|---|
| BR-C-01 | A proposed material exception assessment shall identify applicable transaction scope, evidence and owning business rule; if rule/authority cannot be established, show review-required, not a definitive classification. | BA-01-D04; H-54; R-16/17/23 | Policy owner/SME TBD; Candidate |
| BR-C-02 | Evidence confidence/verification, business materiality and decision authority shall be distinguishable concepts. | BA-01-D04, BR-P-01 | Policy/Data owner TBD; Candidate |
| BR-C-03 | Document check outcome shall not imply issuer authenticity, cargo condition, banking, customs or legal acceptance. | DQ-008/09/10, BR-P-01/07, R-03/06 | BA/Legal/SME; Candidate |
| BR-C-04 | `Passed` shall mean only no relevant conflict was detected within explicitly named checks, readable fields, and reviewed versions; inconclusive requires its own communicated result. | Discovery synthesis, DQ-009 | Process owner; Candidate |
| BR-C-05 | Results `Passed`, `Discrepancy Found`, and `Unable to Verify` shall be made clear to authorized recipients within permitted scope; applicable physical confirmation may be separately requested, never inferred. | Discovery founder intent; DQ-008/09 | Client authority; delivery mechanism TBD |
| BR-C-06 | Inspection proof must retain issuer claim, scope/lot/time and distinct authenticity state; upload by authorized client is not independent issuer validation. | DQ-010, BR-P-07 | Inspector/domain owner; Candidate |
| BR-C-07 | Independent inspection must not be compulsory for every trade case; it is conditional on applicable legal/contractual/risk-specific requirement or authorized agreement. | DQ-008/10, BR-P-02 | Legal/contract owner; Candidate |
| BR-C-08 | Material changes to commercial terms require their own approved revision/history and proper delegation; AI cannot grant itself authority to approve. | DQ-005, BR-P-06/09 | Client approver; Candidate |
| BR-C-09 | Task assignment, action completion, authorized business decision and resolution outcome are separate. | BA-01-D05, BR-P-04 | Process/policy owner; Candidate |
| BR-C-10 | Administrative closure, escalation or waiting for external party shall not alone constitute evidence of resolved underlying issue. | BA-01-D05 | Authorized case owner; Candidate |
| BR-C-11 | A confirmed case resolution requires appropriately scoped evidence and a competent authorized determination; what suffices is rule/case-dependent and subject to review. | BA-01-D04/D05 | Client policy/contract owner; Candidate |
| BR-C-12 | Reports of external events/status shall carry source and verification qualifier, with `unknown` preserved where direct authentication is absent. | BR-P-04/10, R-05/25 | External/system owner; Candidate |
| BR-C-13 | Inter-organization access/sharing needs a proper right and minimum necessary permissions; uploader status does not automatically grant ownership or publishing rights. | BR-P-03/08, R-01/04/24 | Data controller/legal owner; Candidate |
| BR-C-14 | No-response, timeout, retry, cancellation, withdrawal and escalation must be modeled without fabricating a response or resolution. | BR-P-04, R-08/25 | Process owner; Candidate |
| BR-C-15 | Unknown, contradictory, expired, out-of-scope or unlicensed rules/data must not be represented as current authoritative fact. | BR-P-05/10, R-05/23/26 | Policy/data owner; Candidate |
| BR-C-16 | Independent one-company operation may rely on data that company lawfully holds, with unverified external dependencies made explicit; no universal collaborator account requirement is inferred. | DQ-006/07, BR-P-08, H-64/65 | Product/Data; Candidate |
| BR-C-17 | Consequential automated recommendations/actions require audit of source, rule, permission, proposer, approving human and result as appropriate to their risk. | BR-P-09, R-01/02/07 | Security/Process owner; Candidate |
| BR-C-18 | Documentation obligations are stage/transaction specific; early sourcing/RFQ is not automatically subject to later shipping-document prerequisites. | DQ-009, BR-P-02 | Trade SME; Candidate |
| BR-C-19 | When authority/policy conflicts with applicable mandatory external requirements, no local preference alone authorizes noncompliance; obtain qualified review before a definitive outcome. | BA-01-D04 boundary inference | Legal/policy owner; Candidate |
| BR-C-20 | Case metrics shall not count administratively closed/unresolved cases as confirmed resolved, and must retain open cases when measuring elapsed-time outcome. | BA-01-D05, BO-02/05 | Business analytics owner; Candidate |

## 3. Decision analysis: context-sensitive materiality

**Inputs to investigate (not always all known):** affected obligation, goods/lot/shipment scope, applicable stage, version/amendment history, relevant evidence origin and freshness, validated mandatory requirement if applicable, agreed organizational policy, delegation/approval evidence.

| Decision condition | Business candidate outcome | Must not infer |
|---|---|---|
| Discrepancy, applicable authoritative rule, sufficient evidence, authorized evaluator | Qualified exception under documented scope, with proper next action | Globiq adjudicates legal liability |
| Raw difference but unclear comparison basis (units, lot, amendment) | Potential discrepancy; request context/review | Confirmed material breach |
| Evidence unreadable/missing/out of scope | Inconclusive / unable to verify; identify missing evidence | Passed |
| Applicability/precedence unclear or disputed | Needs Policy/Expert Review; preserve conflicting claims | Universal priority rules invented by software |
| Legitimate authorized amendment sufficiently establishes difference | Record justified difference in bounded scope | Treat initial mismatch as permanent error |
| No mismatch in covered fields | Scoped `No discrepancy detected` outcome | All goods/documents/statuses verified |

**No quantitative materiality thresholds, sanction rules, document universals or legal priority order adopted.** Business Policy & Authority Governance is cross-cutting; specialist review is needed when stakes or regulation warrant.

## 4. Decision analysis: action vs exception

| Task/action result | Evidence of business disposition | Case interpretation |
|---|---|---|
| Staff sends permitted correction request | Supplier hasn't responded | Action completed; case awaiting outside action |
| Supplier submits revision | Revision not authorized/checked | Evidence received; case not yet resolved |
| Authorized party accepts contract-compliant variance | Policy/authority and evidence recorded | Potential resolved-by-authorized-acceptance subject to contract context |
| Manager orders archived record with dispute continuing | Administrative reason/authority recorded | Closed administratively, underlying dispute unresolved |
| Authenticated external approval arrives | Correct authority, scope and time match | May support an external-state assertion only in that scope |

**No automatic transition from `Task Completed` to `Case Resolved`.** Final operational states and reopening rules reserved for BA-04.

## 5. Rule conflict / unknown handling workflow

1. Record each purported source with provenance, version, jurisdiction/product/transaction scope and effective period.
2. Determine whether a competent policy/contract/legal owner and evidence exist for its applicability.
3. If conflict material, hold definitive assessment and escalate to the proper human decision authority.
4. Record conclusion, boundaries, responsible approver, date and effect on affected cases, and re-evaluate linked outcomes if later evidence changes.

This is an **analysis governance pattern**, not legal advice or a general rule hierarchy.

## 6. Deferred policy questions for BA-02/04

Approver delegation; numeric severity bands; which exception types permit auto-triage; who can administratively close an unresolved case; re-open conditions; physical acceptance/claims policy; third-party attestation legal effect; external regulator status proof; sharing consent/withdrawal; retention; cross-country/commodity rule precedence; ability to send formal supplier/customer communications; escalation time/threshold. No implementation team may fill these gaps by assumption.
