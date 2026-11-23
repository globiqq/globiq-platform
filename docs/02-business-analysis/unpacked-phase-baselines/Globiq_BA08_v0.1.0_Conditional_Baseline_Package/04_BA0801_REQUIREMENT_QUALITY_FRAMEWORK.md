# BA08-01 — Bidirectional, risk-tiered requirement quality

> **CONDITIONAL CONTROL.** Founder + AI Engineer approved BA-08-D01…D05 and BA08-07 analytical review for document release only. No client-validated requirements, executed acceptance tests, approved client oracles, source modifications to BA-05/06/07, selected TO-BE/MVP/architecture/models, or Build Authorization. All inherited gates/rights/V-01…10 remain open. Proposed corrections are not applied.

## RQ-01…10

| Criterion | Name |
|---|---|
| RQ-01 | Necessity & rationale |
| RQ-02 | Clarity / non-ambiguity |
| RQ-03 | Atomicity |
| RQ-04 | Context & alternative applicability |
| RQ-05 | Authority / rights |
| RQ-06 | Internal and cross-phase consistency |
| RQ-07 | Verifiability / track fit |
| RQ-08 | Positive/negative/unknown coverage |
| RQ-09 | Traceability precision and change impact |
| RQ-10 | Evidence / approval integrity |


## Review model

Forward trace: BN/BC/DC/STQ → conditional FR/QR → AC/UP/NT/FT → competent Oracle → actual observations. Reverse trace: source justification from test requirement back to customer/business problem. Every link needs correct semantics and source scope, not just IDs. Separate candidate requirement, owner validation, design verification and authorized implementation states.

## Scope controls

- All 80 source statements are copied verbatim to the individual quality register. No '80/80 Passed' claim.
- 80×10 = 800 dimension-specific **analytical records**, each explicitly uncertified; risk tier prioritizes review, it is not a numerical acceptance score.
- All QR quality constraints may span options A/B/C/D, without creating mandatory digital modules. Conditional FR require a future selected intervention before implementation applicability.
- Failure-sensitive requirements need Positive, Negative and Unknown/Conflict evidence; competent trade and rights policies remain external dependencies.
