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
