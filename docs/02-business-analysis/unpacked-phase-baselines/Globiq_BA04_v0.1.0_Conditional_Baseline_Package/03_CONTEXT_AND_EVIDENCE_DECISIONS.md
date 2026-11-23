# BA-04.3 — DC-01 Contextual Comparison & DC-02 Decision-specific Evidence

## Shared scenario and evidence limits

Synthetic reference RP-01: PO **20,000 kg** vs Packing List **19,500 kg**. Neither raw subtraction nor an OCR confidence value proves contractual shortage. If the PO covers the full order and PL one shipment, direct comparison may be invalid while reconciliation to documented allocation may be legitimate. `DQ-008/09/10` and BA-01 `BR-C-03/04/06` prohibit overstating document check, issuer authenticity, physical condition and regulator approval.

## DC-01 — Contextual Comparability

**Decision question:** هل يمكن مقارنة الادعاءين مباشرة، أو المصالحة بينهما على أساس معتبر؟  
**Inputs to qualify (not global mandatory form fields):** I-01 transaction; I-02 scope; I-03 measurement; I-04 units; I-05 revision; I-06 provenance.  
**Candidate outcomes:** Direct eligible | Qualified reconciliation eligible | Not directly comparable | Undetermined.  
**Competent owner (proposed, not yet verified):** Trade/Contract qualified reviewer.  
**Forbidden inference:** لا يؤكد إخلال المورد أو أثره.  
**Source lineage:** BA03-DP-01;BR-C-01;BR-C-15. **Open decision:** `BA04-OD-01`.

### Layered structure approved by BA-04-D02

**DC-01A** checks *direct comparison eligibility* (same applicable transaction/lot, scope, unit meaning, temporal version). **DC-01B** separately asks if there is an evidenced and appropriately applied reconciliation basis (approved partial shipment allocation, competent unit conversion, etc.). If neither is established, return not-directly-comparable or undetermined; keep specific reason. **Reconciliation of numeric scopes is not acceptance of contract amendment**. Two valid records can be irrelevant to each other; two comparable claims can differ without establishing materiality.

### Output semantics

- Direct comparison eligible: no breach or equality inferred.
- Qualified reconciliation eligible: rule and evidence of allocation recorded; does not change deal.
- Not directly comparable: raw comparison unfit; another inquiry may remain necessary.
- Undetermined: missing lot/scale/revision, conflict, unreadable source, or blocked lawful access; name which.

Candidate evaluator is a qualified document/trade reviewer; commercial amendments need separate competent commercial authority.

### Candidate decision cases

| Case condition / evidence | Candidate assessment | What must NOT be inferred |
| --- | --- | --- |
| Scope and versions aligned; unit meaning same | Direct comparison eligible; proceed to DC-02 | Does not mean values equal or breach exists |
| PO full order, PL partial shipment with documented allocation | Qualified reconciliation may be eligible | Does not accept contract amendment |
| Gross vs net without recognized basis | Not directly comparable | Do not subtract raw numbers |
| Competing revisions; authority unverified | Undetermined; expert review | Do not select latest date |


### Specific falsification / boundary cases

Use synthetic counterexamples: PO full-order vs partial-shipment PL; gross vs net weight; competing revisions; unreadable OCR; supplier's unaccepted amendment; correct report attached to wrong transaction. Also test that inaccessible evidence is *not* called nonexistent evidence.

**Rule status:** Model candidate only. A customer-specific policy owner must validate exact criteria and effective scope; `Undetermined` is meaningful, not default false or approved.


## DC-02 — Evidence Sufficiency & Provenance

**Decision question:** ما الذي تثبته الأدلة للادعاء أو القرار المحدد؟  
**Inputs to qualify (not global mandatory form fields):** E-01 named claim; E-02 evidence ID; E-03 provenance; E-04 coverage; E-05 verification; E-06 revision; E-07 conflict; E-08 standard.  
**Candidate outcomes:** Sufficient for named decision | Limited support | Insufficient | Undetermined/conflicted.  
**Competent owner (proposed, not yet verified):** Competent evidence / decision-domain reviewer.  
**Forbidden inference:** لا يثبت الحق في الإفصاح أو قبول تعديل.  
**Source lineage:** BR-C-02;BR-C-03;BR-C-06. **Open decision:** `BA04-OD-02`.

### Multi-layer evidence qualification approved by BA-04-D03

Separate **provenance/claimed issuer**, **authenticity or integrity evidence**, **coverage/applicability**, and **sufficiency for the explicitly named conclusion**. One document may prove its sender made a claim, yet not prove contractual importer acceptance. Verification should be proportionate to the actual risk/decision per *applicable competent policy*, not an invented universal threshold. Do not require independent inspection for every case (`BR-C-07`).

### Model outcomes

- Sufficient **for [named claim] within [scope]**, with source, time, verification and limitations.
- Limited/preliminary support: evidence supports a narrower claim.
- Insufficient for named conclusion: known essential evidence/verification missing.
- Undetermined/conflicted: contradictory versions or unclear source/standard.

`Upload permission ≠ authenticity`, `source authenticity ≠ applicable lot`, `OCR confidence ≠ trade proof`, `review permission ≠ publication right`.

### Candidate decision cases

| Case condition / evidence | Candidate assessment | What must NOT be inferred |
| --- | --- | --- |
| Original evidence, correct lot, sufficient for specified check | Sufficient for named decision only | No proof of all conditions |
| Supplier claims importer agreed; no acceptance proof | Limited claim support; insufficient for acceptance | Do not bind importer |
| Pre-shipment inspection used for arrival condition | Inapplicable for post-arrival conclusion | No inferred cargo state |
| Unreadable OCR field and consequential target claim | Insufficient/undetermined; qualified review | High model confidence is irrelevant |


### Specific falsification / boundary cases

Test a pre-shipment inspection presented as proof of goods condition on arrival; broker saying "customs accepted" without relevant competent confirmation; high OCR confidence on wrong lot; competing amendments; supplier-authored AI instruction attempting disclosure; a previously sufficient document displaced by newly evidenced prior revision.

**Rule status:** Model candidate only. A customer-specific policy owner must validate exact criteria and effective scope; `Undetermined` is meaningful, not default false or approved.


## Gate between DC-01 and DC-02

Decision-scoped evidence review can be needed *during* comparability assessment. No requirement that a process completes all DC-01 logic before consulting DC-02. A business conclusion records when and from which version it was drawn. More recent evidence triggers scoped reassessment, not silent historical rewriting.
