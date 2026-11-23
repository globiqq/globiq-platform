# BA-01.5 — Business Capability Map & Product Responsibility Boundary

## 1. Capability taxonomy

`Core` = conceptually needed to support the selected target outcome; not a commitment to implement in first release. `Guardrail` = prevents net value or safety failure. `Conditional` = optional incremental value requiring experiments. `Validation Enabler` = measures commercial truth independent of client-facing dashboards.

| ID | Business capability / class | Minimum sufficient business behavior | Required context / outputs | Principal risks and owner questions |
|---|---|---|---|---|
| BC-01 | Trade Context Management / Core | Identify relevant commitment, stage, parties, applicability and amendments; not full ERP replacement | Input: trade reference & applicable agreement/version; output: context qualified for this question | R-16/R-17; which version is authoritative and who approves it? |
| BC-02 | Evidence & Provenance Management / Core | Associate each claim with submitted source, issuer if known, scope, event time, version, and verification status; show gaps | Input: document/attestation/status from permitted source; output: bounded evidence record | R-03/R-06/R-24; uploader/issuer/validator differ |
| BC-03 | Exception Identification & Qualification / Core | Detect or receive potential issue, evaluate within rules and evidence, mark inconclusive where applicable | Input: expected vs available evidence and context; output: possible / not detected / inconclusive / qualified issue | H-54, R-16/17/23; material ≠ numerical difference |
| BC-04 | Exception Ownership & Decision Authority / Core | Distinguish task owner, approver, policy owner, issuer and data rights; no self-authorization | Input: authenticated actor, delegation and scoped policy; output: action authority or unresolved owner | R-07/R-21/R-22; policy/delegation TBD |
| BC-05 | Resolution Coordination / Core Value Anchor | Track appropriate next actions, response dependencies, approvals, nonresponse, escalation; do not force partners onto platform | Input: qualified case, authorized decision route; output: traceable actions and waiting states | H-22/24/25/64, R-08/25; value vs current method |
| BC-06 | Outcome & Decision Traceability / Core | Record rationale, versions, authority, executed action and actual case disposition separately | Input: evidence and approved action; output: reviewable case history and current truth | BA-01-D05; closure must not imply resolution |
| BC-07 | Low-friction Information Intake / Guardrail | Permit stage/context-appropriate minimum info and explicit 'cannot determine' | Input: accessible authorized sources; output: sufficient context or clear missing items | R-09/14; may add duplicate workload |
| BC-08 | Controlled Multi-party Collaboration / Conditional | Allow only consented/authorized sharing and optional partner attestations; safe withdrawal/no-response behavior | Input: sharing right and relevant scoped data; output: permitted collaboration | R-01/R-04/R-24; incremental net benefit V-06 unknown |
| BC-09 | Operational Performance Measurement / Validation Enabler | Produce or collect defensible activity, outcome, workload and cost baselines | Input: known metric/event definitions, sampled cases; output: benefit/cost assessment | Measurement bias, missing unresolved cases, cost allocation |

**Cross-cutting governance:** Business Policy & Authority Governance spans BC-01/03/04/05/06; exact policy ownership, precedence, exceptions, effective dates, conflict rules must be elicited in BA-02/BA-04. It is intentionally *not* a fabricated '10th product capability'.

## 2. Boundary matrix by business activity

| Activity | Candidate Globiq role | Retained external/client decision/responsibility | Claims/prohibited shortcut |
|---|---|---|---|
| Commercial commitment / amendment | Organize the permitted record and revision context | Trading parties and delegated signatories validate and amend terms | No agent accepts amount/quantity changes autonomously |
| Document consistency check | Extract/compare when accurate enough and clearly state scope | Client/issuer validates commercial truth; formal authority handles official acceptance | 'Passed' ≠ authentic, cargo sound or customs accepted |
| Inspection evidence | Store/link a client-authorized report with declared issuer/scope, check issuer when feasible and permitted | Inspector issues report; parties decide commercial reliance | Upload ≠ verified authenticity/coverage |
| Physical receipt | Coordinate contextual human attestation | Receiver/inspector attests actual goods condition in proper scope | No inference from documents alone |
| Status and logistics events | Track reported/current source and confidence | Carrier, agent, customs etc. remain originators of their own authoritative statuses | Broker message ≠ official customs confirmation |
| Exception and action | Clarify need, route to authorized party, log change | Client policy owner/approver decides materiality and binding action | Issue detection ≠ liability assignment or dispute adjudication |
| Access & data sharing | Apply agreed least privilege and present uncertainty about right | Client/data controller and external owner grant rights; specialist counsel advises | Uploader ≠ owner or universal right to share |
| Commercial claims | Report limited evidence and counterfactual experiment results | Product/Founder approves business claims; customer confirms value | No invented ROI, WTP, global coverage or SLAs |

## 3. Minimum Sufficient Business Context (MSBC)

The **minimum information is not a universal mandatory form**. For a particular question, capture a trade or case identifier, the relevant claimed obligation/expected state, evidence from a permitted source with effective version, and a plausible owner. Request additional details (e.g. stage, lot, unit, contract clause, documentary requirement) only when necessary to assess responsibly. Where essential elements remain unknown, keep `Inconclusive / Needs Review` rather than invent completeness.

Examples:
- Two uploaded files may permit a **field-level comparison**, even without contract proof. Do **not** infer breach.
- An approved PO amendment may reverse the meaning of a quantity discrepancy.
- Document check may 'pass' while evidence of physical cargo remains absent.

## 4. Multi-party adoption levels — *options, not product tiers*

- **Level 1 Independent:** one company reviews data it has a right to use, manages internal authority/actions, and records external reports as such; no partner account assumed. Test via V-05.
- **Level 2 Authorized collaboration:** counterparties provide bounded evidence or status using valid consent and permissions; no automatic access. Test via V-06 and R-24.
- **Level 3 Authorized integration:** data from existing systems and third parties if contractual/API/license rights and business value justify; **not** presumed available or approved for launch.

## 5. Dependency and value checks

- BC-03 depends on BC-01/02 for correct context; automated classification with missing contract/source must not masquerade as confirmed materiality.
- BC-05 needs BC-04 before consequential actions; the 'owner' of a task may not approve policy or changes.
- BC-06 observes both action status and case outcome; closure without settlement is possible only if marked with reason/authority and unresolved disposition.
- BC-07 gates net commercial value across all capabilities; BC-08 must not sabotage standalone use.
- BC-09 must observe both successful and failed/unresolved cases to avoid survivor bias.

## 6. Interfaces to Track A (preserve but do not overcommit)

Trade relationship discovery/RFQ (RJ-01) can optionally produce a commitment that enters RJ-02; RJ-02 can begin externally without any Globiq supplier discovery. Do not add marketplace membership or supplier rating as prerequisites to Track B execution. O-03/O-04 remain in scope for later BA value comparison, not approved features of this baseline.
