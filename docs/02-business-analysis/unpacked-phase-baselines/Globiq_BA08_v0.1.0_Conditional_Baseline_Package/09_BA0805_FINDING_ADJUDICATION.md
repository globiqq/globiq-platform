# BA08-05 — Evidence-graded findings and controlled change

> **CONDITIONAL CONTROL.** Founder + AI Engineer approved BA-08-D01…D05 and BA08-07 analytical review for document release only. No client-validated requirements, executed acceptance tests, approved client oracles, source modifications to BA-05/06/07, selected TO-BE/MVP/architecture/models, or Build Authorization. All inherited gates/rights/V-01…10 remain open. Proposed corrections are not applied.

## Eleven independent findings

| ID | Classification | Adjudication evidence | Status |
|---|---|---|---|
| QF-01 | Track A Specific Verification Design Gap | CONFIRMED TRACK-B-ONLY DIRECT | OPEN |
| QF-02 | Semantic Traceability Defect | CONFIRMED PRIMARY-ANCHOR MISMATCH | SOURCE PATCH PENDING |
| QF-03 | Wording Defect | CONFIRMED WORDING | SOURCE PATCH PENDING |
| QF-04 | Semantic Precision of Repeated QR Groups | SEMANTIC REVIEW REQUIRED — NOT ALL WRONG | OPEN |
| QF-05 | Composite To_ID Normalization Debt | CONFIRMED COMPOSITE TARGETS | OPEN |
| QF-06 | Direct Acceptance Scenario Coverage Gap | CONFIRMED FROM ORIGINAL REGISTER | OPEN |
| QF-07 | Wording / Outcome Semantics Ambiguity | CLARIFICATION REQUIRED | OPEN |
| QF-08 | Inherited BA06 Traceability Debt | CONFIRMED; BA07 SUPPLEMENT EXISTS | ORIGIN SOURCE PATCH PENDING |
| QF-09 | Field Validation / Owner Sign-off Gap | NOT A WORDING DEFECT | OPEN — FIELD EVIDENCE PENDING |
| QF-10 | Unknown/Conflict Traceability Granularity Gap | CONFIRMED NO UP-ID DIRECT EDGES IN BA05 MASTER | OPEN |
| QF-11 | Positive-path Oracle Completeness Risk | RISK / NOT UNIVERSAL DEFECT | OPEN |


A confirmed **documentation observation** is not an executed product failure. QF-04 repeated QR links are not all semantically false; QF-05 multi-ID targets cannot be mechanically atomized then certified; QF-09 missing customer observations is validation debt, not a text defect; QF-11 is scoped risk rather than proof that all AC are unusable.

## Non-retroactive handling

- CP-01 FR-014: propose primary `STQ-015/DC-07` link while retaining legitimate rights/disclosure context.
- CP-02 FR-015: duplicate wording fix proposed, source original untouched.
- CP-03 FR-027: candidate clarification preserving K-03 resolution vs admin close.
- CP-04 QR links: semantically review/normalize composite and group anchors individually.

No CP applied. Required change record: original source, statement/link, proposed correction, evidence, affected tests/QR/UP/gates, competent approver, release/version and post-change verification. Source ZIP SHA256 pins the exact unmodified originals.
