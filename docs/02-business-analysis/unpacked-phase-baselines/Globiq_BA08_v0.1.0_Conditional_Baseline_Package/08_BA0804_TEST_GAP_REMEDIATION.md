# BA08-04 — Risk-targeted verification design and cross-phase QA

> **CONDITIONAL CONTROL.** Founder + AI Engineer approved BA-08-D01…D05 and BA08-07 analytical review for document release only. No client-validated requirements, executed acceptance tests, approved client oracles, source modifications to BA-05/06/07, selected TO-BE/MVP/architecture/models, or Build Authorization. All inherited gates/rights/V-01…10 remain open. Proposed corrections are not applied.

## Seven scoped designs — draft only

| ID | Requirement | Candidate track | Test intent |
|---|---|---|---|
| BA08-VC-01 | QR-004 | Track A | Known-but-inaccessible vs absent evidence; permitted rights-specific positive use |
| BA08-VC-02 | QR-014 | Track A + Track B | Independent company can perform eligible task without partner account; separate net-value experiment V-05 |
| BA08-VC-03 | QR-024 | Track A | Rights-aware derived reporting; positive allowed report vs unauthorized derivative disclosure |
| BA08-VC-04 | FR-008 | Track A + Track B | Proportionate digital review behavior vs actual end-to-end net burden |
| BA08-VC-05 | FR-018 | Track A + Track B | Proportionate collection of coordination effort evidence vs measured burden |
| BA08-VC-06 | QR-007 | Measurement integrity + Track B | Capture entry/review/correction costs without burden omissions |
| BA08-VC-07 | QR-016 | Measurement integrity + Track B | Include multiple role/party overhead, avoid double-counting |


`BA08-VC-01` — a known source with no rights must remain **inaccessible**, not asserted absent. The test must also allow an appropriately rights-qualified usage case without asserting business sufficiency.

`BA08-VC-02` — importer standalone use without partner account is a **Track A capability constraint**, while whether it creates net value is a **Track B empirical comparison (V-05)**. C+ incremental collaboration value is separately V-06.

`BA08-VC-03` — original and derived reporting rights must be assessed for intended recipient, purpose, scope and current authorization. AI summarization does not create usage rights.

`BA08-VC-04/05` — proportional review and coordination recording are optional intervention behaviors where applicable; no universal event capture. `BA08-VC-06/07` — evaluate the integrity of labor/correction/partner-burden measurement and actual value separately; preserve definitions K-01…10.

## Cross-phase boundaries

- BA-06 **NT-01…24** are candidate negative tests; BA-07 **FT-01…12** challenge hypothesis and value, not interchangeable with AC Test Pass.
- Protect independent GT-01 from circular evaluation, NT-13/14 leakage from test/train labels and NT-17 rubber-stamp reviewers. BA-07 F-01 supplemental links are the inherited mitigation, not a source patch.
- Preserve data use-right prerequisites: suitable synthetic testing is not evidence of customer adoption or valid model training permissions.
