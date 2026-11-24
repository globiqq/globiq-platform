# BA-04.4 — DC-03 Materiality & DC-04 Case Qualification

## Key semantic separations

- **Actual impact**: supported consequence that occurred, within evidence coverage.
- **Credible potential impact**: a supported pathway by which consequence could occur, not a report that it occurred.
- **Evidence qualification**: strength/coverage for a named claim, not materiality.
- **Materiality determination**: policy- and authority-owned business significance; no global numerical bands approved.
- **Urgency / priority**: scheduling choice, not synonym of materiality.
- **Case qualification**: business need for owned follow-up; a plausible serious issue with missing evidence may qualify before final impact proof.

## DC-03 — Context-sensitive Materiality

**Decision question:** ما الأثر الفعلي أو المحتمل وأهميته وفق التزام وقاعدة مختصة؟  
**Inputs to qualify (not global mandatory form fields):** M-01 obligation; M-02 stage; M-03 actual evidence; M-04 potential basis; M-05 timing; M-06 mitigation; M-07 DC02; M-08 authority.  
**Candidate outcomes:** Actual supported / Potential credible / Unknown; Material / Not-material-within-scope / Requires review.  
**Competent owner (proposed, not yet verified):** Policy-bound qualified evaluator.  
**Forbidden inference:** لا يقرر المسؤولية القانونية أو Threshold عالمي.  
**Source lineage:** BA-01-D04;BA-04-D04;BR-C-01. **Open decision:** `BA04-OD-03`.

### Impacts and authority

DC-03 considers obligation, goods/lot/stage, actual consequence evidence, plausible consequence mechanism, time sensitivity, reversibility, evidence qualifications and applied policy. BA-04-D04 permits **policy-bound delegated assessment** by a competent reviewer, but any unproven delegation or out-of-scope/competing standard is escalated to the competent owner. If a model extracts data well but trade basis is uncertain, materiality remains undetermined. 

**Outcomes** should distinguish impact characterization, materiality classification, missing source/authority, required next review. `No impact established within reviewed scope` does not state `No impact exists`.

### Candidate decision cases

| Case condition / evidence | Candidate assessment | What must NOT be inferred |
| --- | --- | --- |
| Verified valid partial shipment; no remaining impact established | No issue within reviewed scope if policy permits | Not a blanket no-risk claim |
| Credible serious potential consequence, weak evidence | Potential impact; competent materiality review | Not confirmed breach |
| Mismatch known, materiality policy unknown | Undetermined / policy review | No global numeric threshold |
| Actual loss supported, party liability contested | Actual consequence supported; cause/authority separate | No automatic blame |


### Specific falsification / boundary cases

T-1 valid partial shipment; T-2 real numeric variance without proven commercial impact; T-3 credible high consequence with unreadable source; T-4 operational impact proved but cause/liability disputed; T-5 absent client materiality policy; T-6 conflicting contract clauses. No default percentages or severity levels are adopted.

**Rule status:** Model candidate only. A customer-specific policy owner must validate exact criteria and effective scope; `Undetermined` is meaningful, not default false or approved.


## DC-04 — Qualified Case Promotion

**Decision question:** هل تتطلب الإشارة متابعة مسؤولة خارج Bounded Review؟  
**Inputs to qualify (not global mandatory form fields):** BA03-CQ-01..06; material potential; evidence gap; coordinated follow-up; existing case.  
**Candidate outcomes:** Complete bounded review | Create or link qualified case | Competent review.  
**Competent owner (proposed, not yet verified):** Authorized process/case policy owner.  
**Forbidden inference:** فتح Case لا يثبت مخالفة أو Materiality.  
**Source lineage:** BA-03-D03;BA-03-D04;BA03-CQ-01..06. **Open decision:** `BA04-OD-04`.

### Founder-approved two-stage process (BA-03-D03/D04)

Signal → **Bounded Review** → either scoped review disposition, or qualified case when meaningful *potential* effect, material evidence gap, competent decision or coordination requirement exceeds the bounded review. `BA03-CQ-01..06` are **candidate reasons for qualification**, not auto-create triggers. Duplicate signals may be linked to an existing case; a routine clarification may stay within the bounded review. Each reviewed signal's human effort counts in measurement even when no case is created. **Case opened ≠ material breach established**.

### Review/case examples

- Verified authorized partial delivery and no pending obligation → bounded review concluded within scope.
- Missing approval evidence for potentially significant amendment → qualified case may be appropriate; materiality remains under review.
- Small routine document request that completes immediately → may not justify case creation.
- Credible dispute with external response needed → case and traceable independent party positions.

The candidate owner may route or classify under **actually verified** policy; no obligatory two-record database model is implied.

### Candidate decision cases

| Case condition / evidence | Candidate assessment | What must NOT be inferred |
| --- | --- | --- |
| Bounded difference justified; no responsible follow-up | Close scoped review; record labor | Do not create mandatory case |
| Important evidence gap requiring supplier follow-up | Link/create qualified case per policy | Case != confirmed materiality |
| Duplicate signal on active case | Link to existing case if authorized | No double counting |
| Routine small clarification completed in review | Bounded review disposition | No unnecessary case |


### Specific falsification / boundary cases

High-consequence signal with low evidence confidence must not be silently suppressed; low-impact duplicate should not create multiple counted cases; absence of partner platform login must not universally block internal handling; closing a bounded review must not erase an unresolved linked case.

**Rule status:** Model candidate only. A customer-specific policy owner must validate exact criteria and effective scope; `Undetermined` is meaningful, not default false or approved.


## Rule families and validation

`RF-03` = RC-15..19. `RF-04` = RC-20..24. They link to `BA-01-D04`, `BA03-D03/D04`, `BA03-CQ-01..06`, `BR-C-01/02/11/15/20`. Materiality owners, actual client review practices, case promotion standards and auto-assessment eligibility remain **open** (`BA04-OD-03/04`, `BA03-OD-03/04`).
