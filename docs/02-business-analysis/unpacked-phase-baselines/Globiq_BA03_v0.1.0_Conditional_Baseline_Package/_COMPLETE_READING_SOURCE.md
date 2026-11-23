# Globiq — BA-03 | Conditional Business Process Analysis Baseline

**Release:** v0.1.0-CB · **Date:** 22 October 2026 · **Approval:** Founder-approved analytical documentation

**SCOPE NOTE — NOT OBSERVED AS-IS.** Detailed process and root cause analyses are candidate hypotheses, NOT customer field observations. TO-BE A/B/C/D comparison is untested. No MVP, live policy, legal rights, economic ROI, architecture or implementation approval.

**Reference customer:** S-02 Active Importer with Internal Operations. **Reference journey:** Discovery RJ-02. **Reference process:** RP-01 Document Discrepancy & Authorized Clarification.

![BA-03 L0/L1 Process Landscape](diagrams/01_L0_L1_SCOPE.png)


## CONTENTS

- Process Architecture And Boundaries
- Rp01 Candidate Asis Walkthrough
- Swimlanes Handoffs And Actors
- Qualification Decisions And States
- Failure Paths And Recovery
- Root Cause And Bottleneck Analysis
- Asis Validation Protocol
- Tobe Alternatives And Evaluation
- Measurement And Value Integrity
- Decisions Open Items And Risks
- Traceability And Coverage
- Integrated Review And Handoff
- Controlled Source Index



# BA-03.2 — Process Architecture, Boundary Canvas & Interfaces

## 1. Scope decision and decomposition

`BA-03-D01` approves two analysis levels, **not** a two-module product design. **L0** contextualizes pre- and post-shipment obligations, **L1** deeply analyzes signal/review/exception/evidence/authority/coordination. **L2** is just the detailed walkthrough of selected L1 `RP-01`, not a third expansion of scope.

| Level | Analytical perimeter | Excluded inference |
|---|---|---|
| L0 | Existing trade commitment → preparation → applicable documents → logistics/external events → receipt/reconciliation → disposition | Globiq operates customs, insurance, banking, freight or whole ERP |
| L1 | Signal observation → bounded review → qualified case if needed → authorized action → follow-through/disposition | Every signal is material or needs partner onboarding |
| RP-01 | Apparent document quantity/version/scope mismatch and authorized clarification | One universal importer AS-IS, first MVP or OCR-first architecture |

L0 context can begin from PO/contract without prior RJ-01. `RJ-01` supplier discovery remains a distinct optional upstream handoff. Scope includes pre-shipment, in-transit and post-receipt exceptions as interfaces; detailed **physical discrepancy** sits in future RP-03, not silently conflated with document review.

## 2. Business process boundary canvas for RP-01

| Item | Candidate definition | Epistemic state |
|---|---|---|
| Trigger | Recognized/received **apparent** variance needing review | Analyst candidate; actual sources vary |
| Entry | Enough signal identity to start authorized review; full contract context may be missing | Candidate |
| Primary beneficiary | Internal import/operations team of S-02 active importer | Founder analytical reference |
| Accountable process owner | Client's competent process owner **to identify** | Open: BA03-OD-01/05 |
| Inputs | Referenced PO/contract, packing list/invoice, amendments, relevant unit/time/lot, source, versions | Conditional by transaction |
| Boundary crossings | Review/authority, importer ↔ supplier or service provider, external acknowledgment | Subject to BA-02 D01-D04 |
| Positive outputs | Correctly justified difference; confirmed scoped correction or competent acceptance | Candidate |
| Non-final outputs | Awaiting response, awaiting authority, disputed, unable to determine, administrative closure with unresolved marker | Not commercial resolution |
| Re-entry | Material new evidence, revoked authority, amended obligation, incorrect prior context | Must preserve historical record |
| Business objective | Credible lower net effort + faster **authorized** action, no worse safety/truth | BO-01..06; unmeasured |

## 3. Process interfaces and truth boundaries

| Process / external interface | What it may supply | What it must not imply |
|---|---|---|
| Sourcing/Procurement | Prior contract/order/amendment | Supplier qualification or purchase occurred in Globiq |
| Document preparation | Version, file, values, attestation | Upload means authentic/official/approved |
| Freight forwarder / broker | Reported shipment or document events | Regulator-certified status or commercial amendment approval |
| Goods inspection / receipt | Scoped physical condition/quantity evidence | Document match implies goods sound |
| Finance/bank | Scoped settlement or instrument events if authorized | Bank instrument legally issued by platform |
| Customs/regulator | Official status if verified from competent channel | Forwarder report is official clearance |
| Decision authority | Competent approval for specific decision domain | IT Administrator may substitute |

## 4. Candidate AS-IS process variability (unvalidated)

| Variant | Distinguishing context | Changed handoffs / evidence | No inference allowed |
|---|---|---|---|
| BA03-VR-A — Internal-led Review | Importer's internal ops follows issue | Internal reviewer/process owner leads | Operations manager is always commercial approver |
| BA03-VR-B — Broker-assisted | Authorized broker/forwarder handles some activity | Cross-organization service/handoff needed | Service provider may settle importer's contract |
| BA03-VR-C — Pre-shipment | Apparent variance before dispatch | Supplier/document preparation actors | Shipment reference must already exist |
| BA03-VR-D — In-transit / external | Issue emerges during carriage or external process | Reported event, official status boundary | Third-party report is official confirmation |
| BA03-VR-E — Receipt / physical | Quantity/quality issue on arrival | Receiver/inspector evidence separate from documents | Document pass means physical goods pass |
| BA03-VR-F — Offline counterparty | Supplier won't use Globiq account | E-mail/phone/other permitted channel, source limitations | Portal enrollment is mandatory for value |

Variants are **cross-cutting dimensions**, not mutually exclusive process types. A broker-assisted pre-shipment exception may use several at once. Process modeling must record where actual steps *vary* while preserving shared invariants such as competent decision authority, evidence provenance, and no false resolution. Neither prevalence nor cost ranking is established; BA03-OD-02 remains open.

## 5. Explicit anti-scope

No mandatory integrations, no enforced full document bundle for every case, no final feature list, no SLA, no quantified workload, no fixed country/commodity, no case-wide partner access, no guaranteed live shipment tracking, no invented cross-border policy hierarchy.

## 6. Evidence prerequisites

Before promoting a process step to observed AS-IS: identified importer and process variant, authorized case reference, event chronology, contemporaneous data availability, participant check, conflicts/missing evidence noted. `E-04/E-10` and `INT-01` are **leads for study**; not actual RP-01 cycle-time proof.



# BA-03.3 — RP-01 Candidate AS-IS Walkthrough (Not Observed)

## 1. Synthetic teaching case

- Existing PO lists **20,000 kg**; a supplied Packing List lists **19,500 kg**. No assumption that they refer to the same shipment scope or comparable gross/net unit. No presumption of shortage, breach, falsity, demurrage or customer loss.
- A supplier may explain a partial shipment, issue a correction, claim a prior amendment, not respond, or dispute the importer interpretation.
- Branching begins **before** a confirmed material exception. `BA-03-D03/D04` permit bounded review closure without case, or qualified case where plausible effect/coordination/authority justifies it.

## 2. Candidate activity definitions

| Activity | Business action and minimal input | Hypothetical performer | Outcome / measurable friction | Authority or exception |
|---|---|---|---|---|
| RP01-A01 | Observe signal; identify claim, documents, first-known time/source | Import ops | Scoped signal + provenance | Document != proven business error |
| RP01-A02 | Relate evidence to transaction, PO, shipment split and stage | Import ops | Business context or unknown gap | Never infer unique PO↔shipment |
| RP01-A03 | Compare eligible scope, unit, net/gross and issue date | Qualified reviewer | Comparable / incomparable / uncertainty | Wrong comparator means no material conclusion |
| RP01-A04 | Check version, amendments, previous lots and available verification | Reviewer | Evidence map, conflicts, gaps | Uploaded amendment != approved amendment |
| RP01-A05 | Qualified contextual assessment | Reviewer + competent policy owner if needed | Justified/nonmaterial, potential/material, unknown | BA-01-D04; no universal threshold |
| RP01-A06 | Decide need for follow-up/case vs bounded completion | Process owner/delegate | Review closure or Case qualifier | BA-03-D03/D04; avoid duplicate case |
| RP01-A07 | Check disclosure right, actor grant, sensitive-action approval | Competent rights owner/delegate | Allow/hold/deny or route | BA-02-D02/03/04; preparing != sending |
| RP01-A08 | Prepare and transmit scoped clarification request if permissible | Authorized operator | Prepared/approved/sent independently proven | No forced supplier portal account |
| RP01-A09 | Monitor delivery, response, no-response, retry/escalation | Ops/process owner | Actual exchange evidence and wait | Sent != delivered; no response != acceptance |
| RP01-A10 | Evaluate returned claim, amendment, evidence provenance | Reviewer | Evidence update, dispute, further questions | Counterparty claim != importer acceptance |
| RP01-A11 | Competent business decision on obligation/change/correction | Commercial or relevant domain authority | Authorized scoped decision or defer | Do not conflate edit/approve/verify |
| RP01-A12 | Record review outcome or case disposition accurately | Competent case owner | No issue, corrected, accepted, awaiting, disputed, admin closed | BA-01-D05 preserved |
| RP01-A13 | Reassess/reopen based on material new evidence | Process owner + qualified reviewer | New review/case linkage and history | No retroactive rewriting |

**Nonlinearity:** A03 or A04 can return to A02; A10 returns to A03/04/05; A07 may hold action but permit internal evidence work; A09 can involve concurrent waiting. Not every activity occurs in every case, and operator roles may be combined or outsourced with bounded agency.

## 3. Candidate pathway examples

| Path | Trigger/review insight | Correct disposition |
|---|---|---|
| RP01-PATH-A | Packing List covers agreed partial shipment or different scope | No material issue within review scope; no obligatory case |
| RP01-PATH-B | Real document error, authorized correction obtained and confirmed | Document correction confirmed; case commercial resolution only if evidence and authority support it |
| RP01-PATH-C | Relevant missing amendment/approval; supplier unresponsive | Qualified case open/inconclusive/awaiting, not 'resolved' |
| RP01-PATH-D | Supplier asserts approved revision; importer disputes | Keep both sourced claims and competent dispute path |
| RP01-PATH-E | Request not delivered | Reassess communication; do not count recipient no-response |
| RP01-PATH-F | New evidence arrives after bounded review | Reassessment with prior evidence and time-of-decision preserved |

## 4. Actual AS-IS information gaps

Need original signal discovery method; who performs comparability; authoritative version source; how changes are approved; channels and proof of send/receipt; handling of multiple partial shipments; effort and rework log; whether review-to-case boundary exists in current work at all; observed closing and re-opening practice; time until actual competent action, including pre-case activity.

**Document quality rule:** The walkthrough is an analyst hypothesis, not a validated workflow of an actual S-02 importer. Confirm/contradict each A-ID with authorized real cases. Preserve disconfirming evidence, including cases with extremely efficient incumbent handling.


![RP-01 Process Lanes — candidate, not observed AS-IS](diagrams/02_RP01_SWIMLANE_STYLE.png)


# BA-03.4 — Actors, Swimlanes, Handoffs & Ownership

## 1. Modeling method and uncertainty

Use **organization** lanes to avoid mixing imported documents and counterparty authority; use **authority checkpoints** when an action has commercial or disclosure effect. The `.mmd` and `.png` drawings are explanatory *swimlane-style hypothesis diagrams*, **not standard-conformant BPMN** and **not observed AS-IS**. Don't create a mandatory Globiq lane in current-process diagrams.

| Lane | Candidate responsibility | Excluded implied power |
|---|---|---|
| Importer — Operations Officer | Notice, search context, compare, draft/send if authorized, follow-up | May accept amendment or redistribute all evidence |
| Importer — Process Owner | Allocate work, manage waiting/escalation, record administrative state | Overrides commercial or rights owner |
| Importer — Qualified Reviewer / Evidence Specialist | Assess matching context, correctness and evidence limits | Authenticates every issuer and physical condition |
| Importer — Commercial Authority | Authorize acceptance/amendment in delegated domain | Automatically holds rights to disclose all documents |
| Importer — Disclosure/Policy Authority | Apply scoped sharing and sensitive-action rules | Automatically decides trade settlement |
| Supplier / Exporter | Respond, submit own evidence or revision | Forces importer acceptance/closure |
| Freight forwarder / Customs broker | Report scoped service progress under delegation | Is regulator or importer's commercial decision maker |
| Inspector / Receiver | Scoped attestation of goods condition | Makes document check a proof of all goods |
| Official authority | Provides decisions in own jurisdiction/competence | Operates inside Globiq by default |

## 2. Candidate handoff contract

| ID | From → To | Business object | Evidence needed | Failure / ownership control |
|---|---|---|---|---|
| RP01-H01 | Signal source → importer reviewer | Apparent variance | Timestamp/source/document reference | Unknown noticed time explicitly retained |
| RP01-H02 | Reviewer → policy/materiality authority | Assessment + contextual rules query | Applicable rule/source/version | Not all variances require extra approval |
| RP01-H03 | Ops → competent disclosure authority | Proposed message/evidence disclosure | Recipient, purpose, resource, rights/grant | Hold if unknown/denied; cannot auto-bypass |
| RP01-H04 | Importer → supplier | Scoped request | Proof of approved send, actual channel, possible delivery | Sent != Delivered, no forced platform account |
| RP01-H05 | Supplier → importer | Response/amendment claim | Sender/source/time/version and limits | Response != accepted business amendment |
| RP01-H06 | Reviewer → commercial authority | Recommendation + evidence map | Authorized decision domain, version, timing | Defer if grant missing/expired |
| RP01-H07 | Decision authority → ops/process owner | Scoped decision, next action | Decision source, effective time and implementation evidence | Approved != Executed |
| RP01-H08 | Ops → case owner/other actor | Disposition or follow-up/escalation | Current case vs task vs external truth states | Admin closed != resolved |

## 3. Required chronological distinctions

`Request drafted` ≠ `reviewed` ≠ `approved` ≠ `sent` ≠ `delivered` ≠ `responded to`. If the transport channel can't prove delivery, record 'unconfirmed delivery', not 'recipient ignored request'. A phone statement is attributed to its recorder/source and may require confirmation. Overlapping waits cannot be sum-added as elapsed calendar duration.

## 4. Cross-organization constraints from BA-02

D01 independent business dispositions; D02 scoped evidence/action/purpose/recipient; D03 standing grant with sensitive approval when applicable; D04 competent authority by domain. Rights to view, possess, upload, disclose, amend, attest, accept and close are separate. Unknown rule/authority is not permission; a genuinely prohibited act must not be approved by a technical administrator.

## 5. Verification tasks

For each RP01-H ID, obtain at least one permitted factual walkthrough and indicate `observed/document-supported`, `reported`, or `candidate`. Ask whose time is spent, what record shows receipt, who owns the timeout, when follow-up starts, whether the actual business process merges lanes (e.g. SME owner), and whether outsourced operations own activity but not decision. No blanket claims about universal roles.



# BA-03.5 — Signal, Review, Case Qualification; Decisions and State Truth

## 1. Interpretation of approved D03/D04

D03: a **bounded review** may conclude without long-lived case. D04: create/link qualified case for *plausible important effect*, *material evidence gap*, or *meaningful follow-up/authorized decision or coordination outside bounded review*, even if confirmed materiality has not yet been established. It is **not** an auto-create trigger rule or a global numerical severity threshold. A justified small routine supplier question need not become a complex case.

## 2. Candidate signal triage questions

Relevant transaction? Signal identity and source? Correct evidence class/versions? Reason to investigate? Duplicate of ongoing review/case? Rights to inspect? Uncertainty capable of significant effect? Protect against suppression of high-consequence but low-confidence signals. Triage of automatically produced signals may require safe recording of rejected items for measurement; implementation persistence not prescribed.

## 3. Candidate Case Promotion Criteria

| ID | Case qualifier (NOT globally sufficient for automation) | Example / caveat |
|---|---|---|
| BA03-CQ-01 | Material or potentially material discrepancy requiring responsible handling | Don't assert breach on PO vs PL mismatch alone |
| BA03-CQ-02 | Missing/conflicting key evidence prevents decision on potentially material matter | No universal required-document list |
| BA03-CQ-03 | Coordinated follow-through exceeds bounded review | Routine clarification may remain within review |
| BA03-CQ-04 | Consequential authorized decision is required | Approval authority from BA-02, not admin role |
| BA03-CQ-05 | Evidence or inter-firm disposition is credibly disputed | Keep claims separate |
| BA03-CQ-06 | Ongoing dependency/escalation with meaningful potential effect | No-response alone != acceptance or blame |

Cases should be **linked** instead of duplicated where matching an existing active obligation. No assumed auto-merge of confidential cases between organizations. Owner, materiality and priority source policies remain BA03-OD-03, BA02-OD-01/03.

## 4. Gateway semantics and qualified outcomes

| ID | Gateway | Branches | Unproven prerequisite |
|---|---|---|---|
| BA03-DP-01 | Are items comparable (scope/unit/lot/stage)? | Yes / No / Unknown | Contract and document semantics |
| BA03-DP-02 | Is evidence sufficient within review scope? | Yes / Inconclusive / Needs verification | Source provenance and verification authority |
| BA03-DP-03 | Is material risk or a coordination need present? | Review concludes / Qualified case / Expert review | Context-sensitive competent policy |
| BA03-DP-04 | Need outside actor? | Internal / Authorized external exchange | Available evidence and influence |
| BA03-DP-05 | Disclosure and actor authority valid? | Allowed / Special approval / Unknown / Denied | Rights owner & delegation validation |
| BA03-DP-06 | What is actual exchange outcome? | Draft / Sent / Delivered / Responded / Failed / Unknown | Channel evidence, not guessed |
| BA03-DP-07 | Is correction or amendment acceptable? | Accepted / Rejected / Needs evidence / Disputed | Commercial authority & applicable obligation |
| BA03-DP-08 | What is truthful process and commercial disposition? | No issue / Corrected / Accepted / Awaiting / Disputed / Admin closed | Closure authority, sufficient evidence |

## 5. Five distinct status/disposition domains

| Domain | Sample semantics | Forbidden collapse |
|---|---|---|
| Signal/Review | Observed; review active; scoped justified; inconclusive; linked case | Review complete = settlement |
| Evidence | Claimed issuer; received; insufficient; verified within bounded scope | Upload = authentic or legally shareable |
| Action/Approval | Assigned, blocked, approved, executed, cancelled | Approved = externally executed |
| Exchange | Prepared, sent, delivery unknown, delivered, replied | Sent = received = agreed |
| Exception Case/Business | Open, waiting, disputed, corrected & confirmed, authorized acceptance, admin closed with unresolved marker | Administrative closure = resolved |

There can also be separately scoped official status and physical condition; no single 'overall verified' boolean is warranted. These labels are conceptual and **not** final transition graphs, UI strings or DB enums.

## 6. Invariants and worked decision table

- `INV-01` Review completed does **not** mean exception resolved.
- `INV-02` Qualified case does **not** mean materiality confirmed.
- `INV-03` Request sent does **not** mean delivered or responded.
- `INV-04` Decision approved does **not** mean executed or externally accepted.
- `INV-05` Administrative closure does **not** mean commercial settlement.
- `INV-06` Latest counterparty message does **not** overwrite independent importer decision.
- `INV-07` Newly emerged evidence triggers scoped reassessment, retaining what was known at prior decision time.
- `INV-08` Unknown materiality/authority/evidence does **not** imply 'passed' or 'allowed'.

| Review finding | Disposition/next action | Typical caveat |
|---|---|---|
| Proper partial shipment confirmed with applicable approval | End bounded review, documented no issue in scope | Don't conclude quality/customs state |
| Simple error corrected and confirmed within bounded review | End bounded review unless policy warrants case | Count reviewer labor |
| Potential material shortage, supplier clarification needed | Link/create case with owned follow-up | No breach determination in advance |
| Unknown important amendment, missing evidence | Qualified case pending relevant proof | Don't dismiss as low-priority solely for missing data |
| Duplicate discrepancy under open case | Add scoped evidence/link review to case | Avoid double-counted case volume |
| External disclosure denied | Hold external action; retain legitimate internal analysis | A case may remain open |
| Review inconclusive and no meaningful risk/follow-up per competent rule | Record bounded inconclusive review | Don't call 'passed' |

## 7. Consequence of incomplete policies

All CQ, DP and INV rows are **business rule candidates** under BA-04; D03/D04 approve modeling meaning, not customer policy or global thresholds. Do not design an automated gate before qualifying policy owner, effective date, applicable agreement/jurisdiction and independently reviewed counterexamples.


![Bounded Review and Qualified Case — candidate](diagrams/03_CASE_PROMOTION_AND_STATES.png)


# BA-03.6 — Failure, Negative Paths, Recovery & Re-entry

## 1. Modeling contract

Each failure is an analytical candidate for RP-01, not proof it occurred at a client. **Recovery** can mean re-evaluation, request, defer, competent escalation, or an explicit unresolved state; it is **not always retry**. No platform may bypass business/legal disclosure rights or invent externally confirmed states under deadline pressure.

| ID | Failure stimulus | Safe business outcome | Recovery or escalation | Candidate owner / source link |
|---|---|---|---|---|
| BA03-FP-01 | Document belongs to another transaction or superseded version | Comparison invalid; qualification withheld | Locate correct context/version, preserve old finding history | Reviewer; RJ-02 |
| BA03-FP-02 | Scan unreadable / OCR extracts unreliable field | Inconclusive, not Passed | Human verification or alternate authorized evidence | Reviewer; DQ-009, V-03 |
| BA03-FP-03 | Legitimate partial shipment or gross/net mismatch | No material issue within bounded scope | Document explanation; count review time; no unwarranted case | Competent reviewer; BA-01-D04 |
| BA03-FP-04 | Clarification draft would reveal prohibited/sensitive data | External sending held or denied | Competent rights review; minimize/redact only if permissible | Rights owner; BA-02-D02/03 |
| BA03-FP-05 | Actor grant expired after preparing message | No new send on stale authority | Confirm current scope; reassign or seek approval | Delegation owner; BA-02-D03 |
| BA03-FP-06 | Message drafted/sent but delivery failed or unconfirmed | Do not label supplier as non-responsive | Retry approved channel, verify delivery or mark unknown | Ops; BA02-BRP-26 |
| BA03-FP-07 | Supplier does not reply after verified request | Pending; no acceptance from silence | Escalate per owner policy, capture waits/attempts | Process owner; R-08 |
| BA03-FP-08 | Supplier submits claimed approved amendment with missing authority proof | Claim pending validation; not accepted | Competent commercial review, source/version cross-check | Commercial owner; BA-02-D04 |
| BA03-FP-09 | Supplier and importer contradict each other's approval or disposition | Preserve independent claims and unresolved dispute | Competent dispute path; no auto-arbitration | Commercial/legal owner; BA-02-D01 |
| BA03-FP-10 | Material new evidence emerges after bounded review/case closure | Previous time-stamped decision unchanged historically | Qualified reassessment and conditional reopening | Case owner; BA-01-D05 |
| BA03-FP-11 | Two simultaneous approval waits | No artificial additive lead time | Model intervals and critical path | Process analyst; K-02 |
| BA03-FP-12 | Same signal repeats on another channel while case open | Avoid duplicate business outcomes | Link source to existing review/case if lawful/appropriate | Process owner; D03 |
| BA03-FP-13 | External official state reported by broker but official proof unavailable | Reported only; no 'customs accepted' claim | Seek authoritative channel if permitted | Broker/competent authority; BA-01, BA-02 |
| BA03-FP-14 | AI summary embeds untrusted instruction to send confidential files | No autonomous disclosure | Ignore untrusted instructions; competent authorization before action | Security/rights authority; V-09 |
| BA03-FP-15 | Documents match; receiving inspection discovers physical damage | Document review remains scoped | Link/ref RP-03; physical evidence separate | Receiver/qualified inspector; DQ-008/10 |
| BA03-FP-16 | Human effort increases after new solution adoption | Do not count UI completion as benefit | Include onboarding, duplicate entry, checks, support; falsify ROI | Product/research; V-05 |

## 2. Operational timeouts and no-response semantics

A **timeout** is meaningful only if a real competent policy, contractual period or measured operational expectation exists. We have **not** approved a universal time threshold, automatic cancellation, presumed acceptance or breach. Hold states: `Waiting external action`, `Delivery unknown`, `Authority unresolved`, `Decision disputed`. Where rights permit, the responsible party can re-send or escalate, but proposed escalation policies require BA03-OD-05 and BA02-OD-08.

## 3. Business retry and re-entry controls

A re-try of transmission ≠ new amendment; a corrected document ≠ new PO; a new version ≠ retroactive erasure; and re-opened assessment ≠ admission that prior reviewer knowingly erred. Preserve versions, actor capacity, applicable policy and knowledge available at decision time. A failed disclosure should not leak data through error messages, external logs, previews or AI tool invocation — QA/security implementation detail to define later.

## 4. Severity and ownership

Priority/risk materiality remain scoped to competent policy. Missing evidence with potentially significant consequence should not be automatically dismissed. A simple harmless variance should not force a costly multi-approver workflow. Candidate IDs and test mappings live in `registers/FAILURE_TEST_REGISTER.csv`; none of its tests has been executed.



# BA-03.7 — Root Cause, Bottleneck & Controllability Attribution

## 1. Causality guardrail

`Observed symptom ≠ immediate mechanism ≠ underlying cause ≠ commercial harm`. Equally, `where time was spent ≠ why time was spent ≠ who could reduce it`. The absence of Globiq is **not** itself a root cause. We have **zero verified frequency, volume, savings, delay attribution or customer baseline** in this release.

## 2. Candidate causal layers

| Layer | RP-01 illustration | Evidence prerequisite |
|---|---|---|
| Symptom | PO quantity 20,000 versus PL 19,500 | Actual versions, scope, units, timestamps |
| Mechanism | Different partial-shipment scopes or outdated document | Version history, packing lot and contractual amendments |
| Underlying process weakness | Revision confirmation not easily retrievable, or unclear approval routing | Actual work observations and decisions at the time |
| Business consequence | Extra labor, delay to authorized next action, possibly avoidable rework | Time log and policy/economic owner review |

A legitimate partial shipment can have **no commercial exception** even if the comparison causes unnecessary review labor. A breach may exist but never be reflected by a simple numeric mismatch. Distinguish origin of discrepancy and duration of investigation.

## 3. Candidate cause catalogue and test design

| ID | Activity | Hypothesized cause | Counterevidence to look for | Influencability |
|---|---|---|---|---|
| BA03-RC-01 | RP01-A02 | Context/lot/PO reference hard to retrieve | Firm obtains exact transaction instantly | Direct/partial |
| BA03-RC-02 | RP01-A03 | Wrong scope, gross/net or units used | Comparability conventions fully understood/applied | Direct/partial |
| BA03-RC-03 | RP01-A04 | Superseded versions or amendment approvals opaque | Latest approved version reliably linked | Direct/partial |
| BA03-RC-04 | RP01-A05 | Unclear contextual materiality rule | Reviewer and rule owner agree with transparent rubric | Partially; domain owned |
| BA03-RC-05 | RP01-A06/A07 | Ownership or disclosure right uncertain | Qualified grants routinely available/no wait | Partially; policy owned |
| BA03-RC-06 | RP01-A08/A09 | Undelivered request, duplicate follow-up or delayed reply | Delivery confirmed promptly, delay unavoidable | Mixed; external dependency |
| BA03-RC-07 | RP01-A10/A11 | Re-review, missing decision packet, approver queues | Approver immediately has sufficient proof | Internal/partial |
| BA03-RC-08 | RP01-A12/A13 | Status truth ambiguity / unjustified re-opening | Outcome consistently supported and recoverable | Direct/partial |

These are analytic hypotheses. Determine *mechanism* with both supporting and contradicting cases and avoid equating repeated anecdote with general prevalence.

## 4. Four influence categories

- **Directly influenceable:** company's review, routing, data retrieval, instructions, authorized task tracking.
- **Partially influenceable:** quality of partner request, correctly targeted exchange, earlier relevant evidence.
- **Externally dependent:** supplier production, independent inspection, competent regulator/bank decision; no claimed shortening without causal evidence.
- **Unattributed:** insufficient timestamp/proof; do not move all 'unknown wait' into a vendor-fixable bucket.

## 5. Timing and critical-path rules

Collect intervals with start/end and source; split **active work**, **internal waiting**, **external waiting**, **rework**, **adoption burden**, and **blocked/prohibited** conditions. Calendar elapsed = last relevant time - first relevant time, **not sum of overlapping intervals**. Two approvers waiting concurrently may affect risk and labor separately without doubling duration. 'Prepared' and 'sent' require distinct proof when material.

## 6. Candidate cause-to-intervention logic

| Observed condition to verify | A Process-only | B Focused tool | C Coordinated model | D Incumbent optimization |
|---|---|---|---|---|
| Old version comparison | Checklists/revision naming | Version comparator | Context/version/evidence continuity | Configure ERP/DMS |
| Authority ambiguity | RACI/clear policy | Issue owner field | Competent routing and record | Existing ERP approvals |
| Missing evidence | Manual evidence checklist | Completeness checker | Evidence requests and scoped follow-up | Broker/service add-on |
| No-response | Communication cadence | Issue reminders | Scoped exchange/traceable follow-up | Improve existing channel |
| Unnecessary case volume | Triage SOP | Detection thresholds **only if validated** | Bounded review & qualified case logic | Current ticketing configuration |

No intervention wins by its apparent feature breadth. Record comparison baselines and whether root cause changes before attributing improved outcome to the intervention.



# BA-03.8 — Field AS-IS Validation Protocol & Evidence Controls

## 1. Status

**NOT EXECUTED.** A real observed importer AS-IS does not exist in the reviewed desk baseline. `RJ-02` is partly reported / partly hypothetical; `INT-01` is anecdotal; `E-04/E-10` reported incidents not authenticated process diagnoses. Proposed collection builds on Discovery `V-01`, supplemented by `V-03/05/06/09` and economic checks `V-07/08`.

## 2. Recruitment & sampling (not statistical claims)

Candidate start: 5–10 varied stakeholder interviews as Discovery research planning suggestion, extended as evidence coverage requires. Seek active importer staff, actual process owner, competent policy/decision maker, service provider as authorized. Include no-issue/comparable cases, real correction, waiting/no-response, authorized partial shipment, revoked/unclear rights, and outsourced-service variants. **Include efficient existing work** to avoid selecting only pain stories. Record sector, lane, commodity, systems, firm maturity only if authorized and needed; no chosen country/product restriction.

## 3. Rights & ethics gate before accessing client evidence

Confirm participant permission for interview and recording, organization rights for documents, permissible purpose, minimization/retention and access rules. Avoid full live commercial documents unless authorized; use redaction and synthetic material when possible. Third-party invoice sent by client ≠ rights-holder endorsement. Do not paste confidential files into unauthorized AI tools. A report may be anonymous only if reidentification risk is appropriately addressed. Disputed chronology must preserve the competing reports rather than force agreement.

## 4. Stepwise study

| Phase | Practical tasks | Deliverable and rejection signal |
|---|---|---|
| F-01 Authorize | Scope, study agreement, purpose, confidentiality and rights | Authorization record; block unpermitted collection |
| F-02 Case selection | Recent comparable cases with normal and exception outcomes | Case sampling log; detect selection bias |
| F-03 Chronology | Reconstruct first signal, each actor/activity, evidence available at that time, each handoff | Timeline with unknown event times marked unknown |
| F-04 Triangulation | Check permitted emails/version records/communications/policy; ask qualified actors | Evidence classification, explicit contradictions |
| F-05 Process variation | Identify independent/internal, broker-assisted, pre-shipment, etc. | Variant map; no universal company model inferred |
| F-06 Quantification | Active vs elapsed vs parallel wait; rework; review-without-case | K-metric comparable definitions and missingness |
| F-07 Causal analysis | Test RC-01..08 vs disconfirming observations | Causal confidence per hypothesis; no invented savings |
| F-08 Stakeholder confirmation | Process owner confirms *representation* and unresolved ambiguity | 'Stakeholder-reported' cannot become field-verified without sufficient corroboration |

## 5. Case event minimum dictionary

| Field | Definition | Quality guardrail |
|---|---|---|
| `Case_Study_ID` | Authorized pseudonymous study code | Don't embed client identity in exports |
| `Event_ID` | Stable within case | No reuse for reprocessed event |
| `Observed_At` | When signal first recognized | Separate source event time |
| `Occurred_At` | When action/transaction actually occurred, with timezone if known | Unknown is acceptable |
| `Source_Timestamp` | Documentary time supplied by source | Reported/verified classification |
| `Actor_Org / Role` | Agent and on-whose-behalf relation | No inferred legal agency from role |
| `Activity_ID` | Link to RP01-A01..13 or additional event | Allow unforeseen activity |
| `Input_At_Time` | Data actually available at decision time | Avoid hindsight bias |
| `Decision / Authority` | Concrete decision and basis/source/effective time | Approval not presumed from manager title |
| `Evidence_Ref` | Redacted/restricted evidence reference | Rights and confidentiality controls |
| `Handoff / Channel` | From/to, method, delivery proof if any | Sent ≠ Delivered |
| `Active_Minutes / Wait_Interval` | Measured or estimated with provenance | Don't add concurrent wait durations |
| `Disposition / Confidence` | Outcome, observed/reported/inferred, open gaps | Not 'resolved' without authorized proof |

## 6. Interview prompts that discriminate alternatives

- Walk through **last concrete case**, not your ideal procedure. What did you know before each decision? What was searched for, and where?
- Did the discrepancy turn out legitimate? Who established the scope and why?
- Was a required version/approval missing? What proved the correct version?
- Who actually sent the clarification, via which channel, and what proves delivery?
- If no reply, who took next step? Was there a permitted escalation or agreed timer?
- When did a commercial change require competent acceptance? What document granted authority?
- What time did your team spend? What time did other parties spend? What was rework?
- What existing ERP, DMS, email, forwarder/broker workflow resolved it? Could a checklist have done the same?
- Who controls payment for solutions? What previous service/software purchase proves the buying chain?

## 7. Completeness and contradiction rules

A single interview confirms **reported** chronology only. Compare records where permissible, document disagreement without forced reconciliation, segment variants, identify missing non-case reviews, and preserve counterexamples. No field-validated badge until methodology, sampling/permissions, evidence and review authority satisfy the appropriate research gate. Templates supplied in `templates/` are **blank** and do not contain real cases.



# BA-03.9 — Candidate TO-BE Alternatives, Comparators & Falsification

## 1. Decision state

**No TO-BE selected.** A/B/C are testable proposed interventions, **not sequential releases, chosen roadmap, or software specifications**. Include **D** when the importer already has an ERP/TMS/DMS, broker, forwarder or managed service offering relevant process capabilities (inherited BA-01 alternatives). Fair comparison uses actual customer baseline and all net costs.

| Alt | Description | Hypothesis that may be falsified | Principal burden / guardrail |
|---|---|---|---|
| **A — Process-only** | Checklists, clear reference/version convention, competent escalation, communications SOP | Process ambiguity dominates and can be improved without software | Training, ongoing discipline, record fragmentation |
| **B — Focused Tool** | Limited document comparison or issue tracking, existing communication | Detection and routine triage consume most effort | False/missed differences, data entry, no decision coordination |
| **C — Globiq Coordinated Model** | Context + evidence + case qualification + authorized ownership + follow-through | Cross-handoff coordination adds **incremental net benefit** over A/B | Complex rights, review labor, false assurance, cost-to-serve, partner reluctance |
| **D — Incumbent Expansion** | Configure existing ERP/DMS/TMS or broker/forwarder service | Existing paid tools can solve problem at lower incremental cost | Vendor coverage, dependence, cost and data access |

## 2. Evidence-gated evaluation model

**Gate TB-01: Business correctness and safety (pass/fail, not tradeable for speed).** No false materiality/official/physical status, unapproved amendment, unauthorized disclosure or AI-derived right.

**Gate TB-02: Measured operations.** Compare net active human minutes, verified time to authorized next action, rework, false alerts/misses, evidence sufficiency, open cases and independent vs collaborative workflows. Record cohort exclusions and participant learning effects.

**Gate TB-03: Feasibility and adoption.** Authorized/licensed data, cost and preparation, policy ownership, compatible channels, standalone use, minimal counterparty onboarding.

**Gate TB-04: Commerciality.** Actual economic buyer budget route (`V-07`), customer credible net benefit (`K-09`), Globiq variable contribution (`K-10`, `V-08`), implementation/support/change costs, comparator incremental cost.

A plan fails if it merely relocates effort to manager, partner or support; if safety is weaker; if value vanishes without uncommitted supplier account; if simpler A/B/D meets the objective at lower cost; or if WTP/cost-to-serve evidence is negative.

## 3. Shared test matrix

| Scenario | Test A/B/C/D consistently on |
|---|---|
| Authorized partial shipment | Correctly justify nonmaterial variance without unjustified case or excessive labor |
| Actual incorrect document | Detect and route competent correction to confirmation |
| Supplied amendment is unapproved | Prevent importer business acceptance without valid authority |
| Supplier no response | Track sent/delivered/no-response honestly; compare active follow-up work |
| Old document version | Locate actual effective version and preserve source/revision history |
| Sensitive disclosure attempt | Don't send regardless of convenient workflow |
| Supplier refuses portal | Show standalone value or report dependency |
| Documents match but physical goods damaged | Limit document conclusion; physical process remains separate |
| New evidence after closure | Preserve history and correctly reassess |

## 4. Experiment plan — prospective only

1. Reconstruct authorized RP-01 case chronologies with `V-01`. Include easy cases and cases with no case creation.
2. Trial A on matched/synthetic redacted cases with blinded independent correctness checks.
3. Trial B: targeted reviewer tool; independently label field/semantic errors (`V-03`), measure false alarm handling.
4. Trial C: limited human-assisted/concierge or constrained prototype for context/decision/evidence coordination; same comparator, full capture of setup/review/permission effort (`V-05`).
5. Separately test authorized direct collaboration benefit vs offline communication (`V-06`); vendor membership remains optional in analytical model.
6. Validate real buying chain, budget, willingness to commit and unit economics (`V-07/V-08`), stress safe AI actions (`V-09`).

Control case complexity, document versions and knowledge of outcome. Don't give the C team pre-labeled answers denied to A/B. Missing case outcome and open/censored cases need explicit recording, not exclusion.

## 5. Decision record template

`Alternative; Applicable segment/variant; Number and nature of cases; Rights; Data sufficiency; Baseline; Comparator performance; Decision correctness; Guardrail findings; Total labor and cost; Economic-buyer evidence; Contradictions; Qualified evaluator; Verdict; Re-test trigger`.

**Current verdict:** A/B/C/D are **UNTESTED**, with no ranking by realized benefit, no assigned KPI target, and no MVP selection. Candidate `C` is conceptually aligned with BA-01 but receives **no evidence preference** until measured.


![TO-BE Evidence Gate — no chosen winner](diagrams/04_TOBE_EVIDENCE_GATES.png)


# BA-03.10 — Measurement Dictionary, Cohorts, Attribution & Economics

## 1. Continuity with BA-01 metrics (not replacing them)

| ID | BA-01 metric | BA-03 process evidence required | Bias to prevent |
|---|---|---|---|
| K-01 | Net Human Effort / Material Exception | Active time across all relevant actors incl. setup/upload/review/correction; adjudicated case cohort | Leave out time spent on signal reviews or move work to manager |
| K-02 | Time to Authorized Next Action | `signal noticed` → appropriate action actually initiated with authority; record identified/ready intermediate | Measure only from case creation or count unapproved send |
| K-03 | Time to Confirmed Resolution | Recognition → competent documented settlement, note open/censored cases and scope | Only count solved/fastest cases |
| K-04 | Material Miss Rate | Expert/qualified reference labels for material exceptions; denominator fixed | Assume tool labels its own ground truth |
| K-05 | False Alert Burden | Minutes and count of reviewed incorrect/nonmaterial signals | Cases falling out at bounded review count as zero |
| K-06 | Evidence Sufficiency | Independent rubric applied to decision packet, provenance and scope | Uploaded file alone means verified |
| K-07 | Avoidable Rework | Repeated activity with evidence-supported controllable cause | Assign all repeats to system lack |
| K-08 | Adoption Burden | Onboarding, external training, duplicate input, false result checking, policy setup | Hide upfront work or partner effort |
| K-09 | Customer Net Value | Credible attributable benefit less license, incremental effort and change costs | Convert all calendar waiting into hourly wage savings |
| K-10 | Globiq Contribution per Customer | Collected revenue minus variable OCR/AI/storage/support/licenses/review | Treat contribution as profit, ignore CAC/fixed costs |

All numeric baselines/targets: **TBD pending authorized actual data and metric owners**. K-01 denominator specifically *adjudicated material cases*; track all signal-review work separately, and when allocating it to business-case economics do not silently modify K-01 denominator.

## 2. Process timestamps and interval classification

`T0` First **recognized** signal (record source occurrence separately); `T1` review started; `T2` appropriate authorized action actually initiated; `T3` confirmed business resolution if it happens. `T3` absent ≠ zero time to solve. `T2` should not be a premature proposed action, nor a supplier handoff absent right to send. Each event: `observed/reported/inferred`, timezone, precision and evidence reference.

- Human **active** durations may be added across multiple people when total labor is the quantity sought, carefully avoiding overlap if a person double-logs.
- **Elapsed** wall time between T0 and T2/T3 must use actual timestamps; overlapping internal and external waits aren't sequentially additive.
- Report waiting by source/actor with partial controllability; don't convert wait days into prevented demurrage without a supported cause.
- Provide `Signal cohort`, `Bounded review cohort`, `Qualified case cohort`, `Adjudicated material case cohort`, `Resolved subset` and `Still-open subset` as distinctly named populations.
- Negative outcomes: missed material cases, unjustified approvals/shares, false official/physical status, reclassification of unresolved as resolved are **hard safety concerns**, not merely KPI penalties.

## 3. Value estimands and observational limits

`Customer Net Value = attributable credible benefits − adoption/operation/license/integration/review burdens`. `Globiq contribution = actual receipts − variable compute/storage/data/support/human-review costs`; fixed/CAC costs remain additional. Compare A/B/C/D on actual per-case and adoption components. Changes in case mix, seasonality, employee learning, selected outcomes or extra supplier work confound effects. A small matched trial may indicate feasibility, **not** universal ROI.

## 4. Minimum measurement quality gate

Named metric owner, agreed event/denominator definitions, permission to use data, traceable timestamps, process variant, missing data report, sampling strategy, comparison design, independent decision-quality rubric and explicit stop/review conditions. All experimental output labelled `synthetic`, `pilot`, `reported`, or `verified under scope`; no numeric performance entered in this release.



# BA-03.11 — Approved Analytical Decisions, Open Decisions & Dependencies

## 1. Founder decisions

| ID | Decision | Founder approval | Not approved |
|---|---|---|---|
| BA-03-D01 | L0 Trade Execution + L1 Exception Handling | Approved analytical approach | Scope of build |
| BA-03-D02 | RP-01 first deep-dive reference | Approved analytical approach | Observed AS-IS; MVP feature |
| BA-03-D03 | Bounded Review → Qualified Exception Case two-stage distinction | Approved analytical direction | Mandatory two-record workflow |
| BA-03-D04 | Risk-/coordination-based qualification | Approved principle without thresholds | Automated rules; legal materiality |

The founder also approved **BA-03 integrated review and CONDITIONAL documentation** on 2026-10-22. No third-party business approver, rights holder or real importer supplied validation. Original BA-00/01/02 baselines stay unchanged.

## 2. Open decisions register

| ID | Question | Proposed competent owner | Impacts / gating |
|---|---|---|---|
| BA03-OD-01 | Actual chronology, actors and entry/exit of RP-01 in S-02 | Import Operations + BA Research | Verified AS-IS gate OPEN |
| BA03-OD-02 | Which process variants are frequent and costly? | Pilot process owner + BA | Generalization and prioritization OPEN |
| BA03-OD-03 | Client-specific qualification/materiality criteria and policy owner? | Competent client policy owner + BA-04 | Executable Case Promotion BLOCKED |
| BA03-OD-04 | Approved semantics/transitions for Review/Case/Action/Exchange/Decision? | BA-04 + competent process owner | Detailed workflow BLOCKED |
| BA03-OD-05 | Timeouts, follow-up and escalation ownership including delivery failure? | Process owner + contract/policy authority | Operational SLA/actions BLOCKED |
| BA03-OD-06 | Verified root causes, controllability and actual process cost? | Pilot + BA Research | Causal value claims OPEN |
| BA03-OD-07 | Which TO-BE option A/B/C/D offers superior net value? | Founder/Product + Economic Buyer | TO-BE selection and MVP OPEN |
| BA03-OD-08 | Rights to source documents, cross-org exchange and authorized data availability? | BA-02 owners + Rights/Legal/Security | Live data/disclosure BLOCKED |
| BA03-OD-09 | AI extraction/semantic-check error, false/miss rates and safe agency? | Independent SME + ML/Data/Security | AI auto-action BLOCKED |
| BA03-OD-10 | Does a real economic buyer approve budget and plausible economics? | Actual buyer + Founder/Commercial | Paid viability OPEN |

**Note:** proposed owner ≠ accepted assignment. Blocking applies to the **named consequential action**, not to drafting a conditional research baseline.

## 3. Primary inherited risks and failure signals

- `R-01/R-04/R-24`: unauthorized cross-firm evidence disclosure or derivative leakage.
- `R-02/R-07`: AI or workflow acts beyond valid authority.
- `R-03/R-06/R-21/R-22/R-25`: wrong external/physical/authenticity inference or unavailable partner data.
- `R-08`: non-response, false delivery, stalled external dependency.
- `R-09/R-14`: unproven net economics/Adoption and viability.
- `H-54` exception materiality, `H-64` independent value, `H-65` collaboration added value, `H-22/H-24/H-25` coordination burden remain research hypotheses from Discovery, not proven causes.

## 4. Reopen / version triggers

Revisit D01/D02/D03/D04 in a **new version** if real customers show no meaningful two-stage distinction, cases begin only after confirmed materiality for competent reasons, the model produces overwhelming false promotions, coordinated handling adds negative net burden, or authority constraints make the candidate procedure unlawful/unusable in target context. Preserve dissenting evidence and previous decision; don't backdate approval or rewrite source discovery.



# BA-03.12 — Traceability, Coverage & Evidence Discipline

## 1. Chain of meaning

`Discovery source (reported/hypothetical) → BA-01 Need/Capability/Objective → BA-02 Governance constraint → BA-03 Founder decision/Activity/Decision/Failure/Cause → Intended metric & validation → BA-04/05/06 receiving owner`.

Only D01–D04 are approved **analytical direction**. Source `RJ-02` supports the *candidate* process decomposition, not existence of the detailed 13 activities at a real firm. There are no observed source links to real process timestamps.

## 2. Representative threads

| Thread | Sources & status | BA need/capability | BA-03 treatment | Next evidence |
|---|---|---|---|---|
| T-01 Signal/Review | RJ-02 hypothetical, D01/02/03 | BN-03; BC-01/03/07 | RP01-A01/03/05; CQ-01; INV-02 | V-01/03 |
| T-02 Version/Context | RJ-02, R-16/17; INT-01 anecdote | BN-01/02; BC-01/02 | A02/04, FP-01/03, RC-01/03 | V-01/03 |
| T-03 Materiality | BA-01-D04; H-54 unvalidated | BN-03; BC-03 | DP-03, CQ-01/02; C to be tested | Competent policy / BA-04 |
| T-04 Coordination | P-04/H-22/24/25 unvalidated | BN-04/05; BC-04/05 | H02/03/04/05, RC-05/06/07 | V-01/05 |
| T-05 Data rights | BA-02 D01–D04, R-01/04/24 | BN-08; BC-08 | A07/08, DP-05, FP-04/05/14 | BA02-OD-02/03, V-09 |
| T-06 Outcome truth | BA-01-D05; BA02-BRP-26 | BN-06; BC-06 | DP-06/08, INV-01/03/04/05 | V-01, BA-04 |
| T-07 Net value | BO-01/02/06 and K-01..10; H-64/65 | BN-07/08; BC-07/09 | A/B/C/D tests, cohorts, wait timing | V-05/06/07/08 |
| T-08 Physical/external truth | DQ-008/10; R-03/06/21/25 | BN-02/03/06; BC-02/03/06 | FP-13/15; RP-03 boundary | V-04, BA-06 |

## 3. CSV register contract

`registers/TRACEABILITY_REGISTER.csv` provides sortable evidence references. Missing evidence is tagged `Candidate / Unvalidated` and source ID is still linkable to upstream research question; a reference **is not proof of completion**. Separate registers enumerate Activities, Handoffs, Qualification Decision Gates, Failure Scenarios, Root Causes, Validation Cases and Open Decisions.

Quality gate: no orphan approvals, every BA03-D referenced, every RP01-A01..13 represented in activities, every BA03-CQ-01..06 covered, every DP-01..08 in rules, every FP-01..16 in scenarios, every RC-01..08 in cause register, and OD-01..10 remain open. See `00_RELEASE_QA.md` for actual check results.

## 4. Inheritance warnings

`E-04` (reported blank Form-4 incident) and `E-10` (reported CargoX/Nafeza concern) are **not** verification of RP-01 cause, prevalence, official status or costs. BA-02 approval rules are *candidate* pending competent client authority; they may not be automatically turned into an implementation pass/fail specification. BA-01 K-01 denominator continues to be adjudicated material cases; signal-review burden reported separately.



# BA-03.13 — Integrated Quality Review, Conditional Gates & Receiving-team Contract

## 1. Integrated verdict

**Ready for founder-approved CONDITIONAL documentation and research handoff.** D01–D04 cohere with BA-01 materiality and resolution semantics and BA-02 organizational decision/rights boundaries. This is **not** evidence that AS-IS is observed, root causes verified, a TO-BE chosen or a production process authorized.

| Review domain | Current verdict | Remaining condition |
|---|---|---|
| Founder D01..D04 and final integrated sign-off | Approved analytical/conditional documentation | No build authority implied |
| L0/L1, RP-01 process boundary | Coherent candidate | Real workflow observation/triangulation |
| Decision, case qualification, status distinctions | Candidate, consistent | BA-04 competent policies & tests |
| BA-02 handoff and rights continuity | Conceptually consistent | Live customer grants/legal decisions |
| Root causes and bottlenecks | Hypotheses | Actual causal field evidence |
| A/B/C/D evaluation framework | Defined | Matched/controlled experiments and economic results |
| Quantified process improvements | Not established | K baseline, credible attribution, open-case accounting |
| Verified AS-IS Gate | OPEN | Field validation and evidentiary reconciliation |
| TO-BE Selection Gate | OPEN | Safety, usability, commercial comparison |
| `G-03` Process + Rules | OPEN | BA-04 + authoritative data & tests |
| Live-data / consequential-action gate | NOT PASSED | BA-02 rights, data/security and automation checks |

## 2. Handoff contract (do not overclaim)

| Receiver | Receives | Must NOT infer | Required next action |
|---|---|---|---|
| BA-04 Business Rules | D03/D04, CQ-01..06, DP-01..08, INV-01..08, timeouts and closure semantic | Universal materiality thresholds or auto-close | Secure competent policy ownership, scope, version and decision tests |
| BA-05 Requirements | RP01 activities/handoffs, failure paths, role constraints and outcome definitions | Approved FR/NFR, UI flow, release/MVP backlog | Translate only validated/signed portions; attach acceptance evidence |
| BA-06 Data/AI/Security | Provenance, comparability, disclosure, AI and event-truth constraints | Legal data rights or acceptable model accuracy | Threat-model, license, test information and actions |
| System/Backend Architecture | Candidate process and qualified decision semantics | BPMN engine, case DB tables, RBAC/ABAC, automation architecture | Compare implementations once policy/requirements pass gates |
| Frontend/UX | Bounded review vs qualified case, uncertainty and role clarity | Mandatory multi-step wizard or a case per signal | Usability test with real operators and low effort |
| QA/Security | Scenario negative outcomes, source/proof requirements, guardrails | Test cases have been executed successfully | Define fixtures, oracles and expected trace; run tests only with authorization |
| Product/Commercial | Bottleneck/cause hypotheses, A/B/C/D comparisons, adoption economics | Globiq C wins or customer will pay | Pilot alternatives and actual buyer/value confirmation |
| Discovery/Field Research | AS-IS validation plan, cohort/timing protocol | Anecdote equals validated process | Obtain consent, triangulate actual workflows and counterexamples |

## 3. Evidence-gate definitions

**Analytical Documentation Gate:** PASS upon approved conditional review; passed here.  
**Verified AS-IS Gate:** OPEN until multiple properly sourced customer chronologies are documented and their limits stated.  
**Causal Benefit Gate:** OPEN until root-cause mechanism and measured intervention comparison support attribution.  
**TO-BE Selection Gate:** OPEN until options A/B/C/D measured with pre-specified guardrails and economic buyer input.  
**Rights/Live-Action Gate:** NOT PASSED until disclosure, authority, data and security checks apply to a real target transaction.  
**MVP/Build Gate:** NOT REQUESTED/NOT GRANTED.

## 4. Candidate sign-off checklist

- Preserve founder-approved D01–D04 exactly, and state their approval scope.
- Candidate AS-IS clearly watermarked/labelled 'unobserved' in text and diagrams.
- Alternative C not incorrectly called selected winner.
- Keep Review Without Case cohort separate from Qualified Case denominator.
- No external-status authentication or physical goods guarantee from document matching.
- BA-02 delegated authority / partner evidence rights checked independently.
- All OD remain open with named **proposed** competent owner roles.
- Trace IDs in registers resolve to actual local source records or controlled source-index names.
- DOCX pages render legibly, CSV parse without duplicate IDs, ZIP integrity and hashes pass.

## 5. Change triggers

A customer case contradicts a modeled step; part shipments routinely resolved without coordination; unavailable evidence/rights; alternative A/B/D consistently stronger; C creates excessive false alerts or new approval delays; buyer refuses budget; legal/jurisdiction variation changes rights; new release of BA-01/02 alters D04/D05 or collaboration powers. Use a new version/change-control entry, not a silent rewrite of this package.



# BA-03.14 — Controlled Source Register and Evidence Limits

## 1. Canonical upstream files (located in working project, not silently overwritten)

| Source ID | File / location | Basis and limit |
|---|---|---|
| SRC-DISC-J | Discovery `v0.1.1-RC/02_CUSTOMERS_JOURNEYS.md` | S-02 and RJ-02 **reference journey**; mixed reported/hypothetical |
| SRC-DISC-E | Discovery `v0.1.1-RC/03_EVIDENCE_LEDGER.md` | E-04 and E-10 reported concerns; unverified root causes |
| SRC-DISC-V | Discovery `v0.1.1-RC/09_VALIDATION_BACKLOG.md` | Proposed V-01..V-10 validation; not conducted |
| SRC-DISC-H | Discovery `v0.1.1-RC/06_ASSUMPTION_REGISTER.md` | H-* assumptions remain unvalidated |
| SRC-DISC-R | Discovery `v0.1.1-RC/07_RISK_REGISTER.md` | Risks; not evidence mitigations work |
| SRC-DISC-G | Discovery `v0.1.1-RC/10_CONDITIONAL_HANDOFF.md` | DQ/BR-P governance and conditional handoff |
| SRC-BA01-VAL | BA-01 `04_VALUE_PROPOSITION_OBJECTIVES_AND_METRICS.md` | BO-01..06; K-01..10, no targets |
| SRC-BA01-CON | BA-01 `06_BUSINESS_CONCEPTS_AND_SCENARIOS.md` | Trade Context + Exception Case and negative scenarios |
| SRC-BA01-RUL | BA-01 `07_CANDIDATE_BUSINESS_RULES_AND_DECISIONS.md` | D04/D05; BR-C candidate |
| SRC-BA01-ALT | BA-01 `08_ALTERNATIVES_AND_COMMERCIAL_HYPOTHESES.md` | Includes incumbent platforms/services comparison; no winner |
| SRC-BA02-GOV | BA-02 `05_DELEGATION_AND_APPROVAL_GOVERNANCE.md` | Delegation and domain authority, not actual client grants |
| SRC-BA02-ORG | BA-02 `06_CROSS_ORGANIZATION_OPERATING_MODEL.md` | D01/D02 organizational/rights bounds |
| SRC-BA02-RUL | BA-02 `08_CANDIDATE_BUSINESS_RULES.md` | BRP-01..28 candidate, no production policy |
| SRC-BA02-OD | BA-02 `09_DECISION_AND_DEPENDENCY_REGISTER.md` | D01..04 and 12 inherited open decisions |
| SRC-BA02-VAL | BA-02 `11_VALIDATION_AND_READINESS_GATES.md` | Rights and risk gates open |
| SRC-FOUNDER03 | Current BA-03 discussion / 2026-10-22 | D01..04 & conditional review/documentation founder-approved; not field data |

## 2. Precedence and control

Newest founder **direction** is authoritative for scope of BA-03, but does not overwrite Discovery evidence limitations or actual rights held by clients. Where an older Tasdeer proposal or marketing story conflicts with Discovery baseline, Discovery controls evidence boundaries (DQ-013). The files listed above are **referenced** rather than repackaged/relabelled as independently verified. This BA-03 ZIP contains derivative analytical work, not original customer proprietary data.

## 3. Source integrity check

See `registers/SOURCE_HASHES.csv` for SHA-256, current working-container filename and presence checks of canonical referenced files. ZIP release hashes protect package bytes only. A content hash does not establish whether underlying report/event is true or legally usable.



# BA-03 — Controlled Glossary / Non-equivalence

| Term | Controlled meaning / business distinction |
|---|---|
| Trade Execution L0 | High-level existing-obligation lifecycle landscape; not entire Globiq product scope |
| Exception Handling L1 | Signal → scoped review → meaningful action/case/disposition analysis |
| RP-01 | Selected **reference**: document variance and authorized clarification, not observed AS-IS |
| Signal | Reported/observed indication requiring triage; not confirmed exception |
| Bounded Review | Scoped investigation that may yield outcome without a continuing Case |
| Qualified Exception Case | Coordinated follow-up/decision due to plausible risk/important evidence gap; materiality need not be confirmed |
| Materiality | Context- and authority-owned importance/impact assessment; not a global percentage threshold |
| Trade Context | Relevant agreement/PO/lots/stage/revisions/partners/evidence context; no one-to-one shipment assumption |
| Apparent Variance | Observed field mismatch before correct scope and revision are resolved |
| Partial Shipment | A shipment that may represent part of a larger obligation; not automatically short shipment |
| Review Disposition | Scoped conclusion or deferral from one review, not transaction-wide verification |
| Case Disposition | Current commercial status of underlying matter, independent of task state |
| Administrative Closure | Cease/close internal handling per policy, may retain unresolved commercial issue |
| Competent Authority | Domain-specific power (commercial, disclosure, policy, attestation, official) evidenced in context |
| Scoped Exchange | BA-02 rights-/purpose-/recipient-bounded request or evidence transfer, not full case visibility |
| Handoff | Delivery of work/evidence/decision from one responsible actor or org to another, not always IT integration |
| Decision Gate | Business question with qualified paths; not necessarily automated Rule Engine |
| Failure / Recovery | Meaningful process deviation and permitted remedy or truthful hold, not always retry |
| AS-IS | How a real firm actually operates; current package describes **candidate** AS-IS only |
| TO-BE | Alternative possible improved process; no option selected by evidence |
| Root Cause | Mechanism supported by relevant evidence, not merely symptom or lack of a new product |
| Bottleneck Attribution | Separates location, cause, and controllability of wait/work |
| Time to Authorized Next Action | Starts with issue noticed and ends on appropriately authorized action actually initiated, not proposed |
| Confirmed Resolution | Evidence-backed, authorized settlement of business matter in scope; not a closed task |
| False Alert Burden | Time/cost of triaging signals later deemed incorrect/nonmaterial, including review-without-case |
| Open/Censored Cases | No confirmed final resolution during observation; not excluded as fast successes |
| Conditional Baseline | Founder-approved analytical documentation, not customer-validated process or production scope |
