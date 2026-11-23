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
