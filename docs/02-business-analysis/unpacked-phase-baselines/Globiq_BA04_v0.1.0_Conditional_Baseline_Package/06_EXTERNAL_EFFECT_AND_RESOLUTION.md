# BA-04.6 — DC-07 External Decision Effect & DC-08 Truthful Disposition

## One interaction; several truths

`Exchange event` (prepared/sent/delivered/response) differs from `claim provenance/content`, `source competence`, `recognized commercial effect`, `business disposition`, and `administrative tracking state`. A supplier's position need not equal importer's position. A competent authority's external decision *may* have an effect under proven rule without requiring each party's voluntary assent; Globiq does not invent the effect.

## DC-07 — External Response & Decision Effect

**Decision question:** ماذا يثبت الرد، وهل يترتب عليه أثر معتبر على الالتزام؟  
**Inputs to qualify (not global mandatory form fields):** ER-01 exchange; ER-02 source; ER-03 delivery; ER-04 claim; ER-05 support; ER-06 obligation; ER-07 competence; ER-08 party position.  
**Candidate outcomes:** Claim received | Effect supported in scope | Awaiting | Disputed | Unverified.  
**Competent owner (proposed, not yet verified):** Commercial / contract / competent external decision authority.  
**Forbidden inference:** رد المورد لا يعد قبول المستورد؛ الصمت لا يعني قبولًا عامًا.  
**Source lineage:** BA-02-D01;BR-C-12;BR-C-14. **Open decision:** `BA04-OD-08`.

### Qualified external response

Treat `explanation received`, `corrected evidence submitted`, `claimed prior acceptance`, `recognized authorized amendment`, `external status reported`, and `verified competent external effect` as **distinct possible assessments**. Source, action basis, representation rights, applicable contract, scope, date and recipient position are central. The fact that a claim was made can be demonstrated more easily than the claim's legal effect.

**Silence/no response** is never deemed importer/supplier assent by a universal Globiq default. If an actual contract or law assigns silence an effect, determine delivery proof, time calculation, applicability, competent interpretation and version first. An operational reminder deadline is not automatically a contract response period.

### Candidate decision cases

| Case condition / evidence | Candidate assessment | What must NOT be inferred |
| --- | --- | --- |
| Supplier gives explanation with identifiable provenance | Explanation received; commercial effect separate | No automatic acceptance |
| New amendment alleges authorized previous decision | Check mandate/version/contract and recipient position | Last updater not controlling |
| Broker reports official acceptance but no authority proof | Reported external status only | Not regulator-verified |
| No response to draft/undelivered request | Not yet valid counterparty nonresponse | No deemed silence |


### Specific falsification / boundary cases

Draft ≠ delivered; broker assertion ≠ regulator confirmation; authenticated customs decision applying to different shipment; competing counterparty revisions; non-response with missing delivery proof; genuine competent external order despite counterparty disagreement.

**Rule status:** Model candidate only. A customer-specific policy owner must validate exact criteria and effective scope; `Undetermined` is meaningful, not default false or approved.


## DC-08 — Resolution, Disposition & Closure

**Decision question:** ما وضع المشكلة التجاري؟ وهل يجوز الإغلاق الإداري مستقلا عنه؟  
**Inputs to qualify (not global mandatory form fields):** Scope; decision evidence; competent disposition; unresolved items; admin authority; residual responsibility; reassessment.  
**Candidate outcomes:** No issue in scope | Corrected confirmed | Authorized acceptance | Awaiting | Disputed | Partial; independent admin lifecycle.  
**Competent owner (proposed, not yet verified):** Business case decision owner and administrative custodian (distinct).  
**Forbidden inference:** إغلاق المهمة/الإدارة ليس تسوية؛ نزاع الطرف الآخر محفوظ.  
**Source lineage:** BA-01-D05;BA-04-D06;BR-C-20. **Open decision:** `BA04-OD-10`.

### Founder-approved BA-04-D06: two distinct axes

**Axis A — Business disposition:** no issue within scope / corrected confirmed / authorized acceptance / pending external action / disputed / unresolved / partially addressed. **Axis B — Administrative lifecycle:** active / on hold / administratively closed / reopened. When meaningful, party-specific position is a third conceptual layer; none mandates one DB state model.

A lawful, competent administrator may *in some contexts* close an unresolved tracking record if reason, authorization, residual responsibility, evidence history, conditions for reassessment and accurate business status are preserved. This is not a global approval of such closure. Genuine commercial resolution requires evidence and competent determination **within explicit issue scope**. Reported `supplier fixed` and `corrected PL uploaded` are not independently sufficient for resolved status.

### Performance guardrail

Never count administratively closed yet unresolved cases as confirmed resolutions. Record unresolved/open cases in time-to-resolution analysis, and do not double-count partial solutions, multiple linked reviews or parallel waits. See BA-01 `BR-C-20` and BA-03 measurement baseline.

### Candidate decision cases

| Case condition / evidence | Candidate assessment | What must NOT be inferred |
| --- | --- | --- |
| Corrected evidence confirmed and competent decision, scoped issue complete | Business resolved within verified scope | Not whole PO or unrelated claims |
| Supplier says fixed but importer disputes | Disputed/Unresolved | Supplier cannot auto-close importer |
| Admin archive authorized while dispute continuing | Admin closed; business disputed | Exclude from confirmed resolutions |
| New material evidence after prior closure | Qualified reassessment; historical basis preserved | No silent rewrite |


### Specific falsification / boundary cases

Commercial case disputed but tracking archived; partial PO line corrected, another outstanding; new evidence after closure; supplier says resolved without importer confirmation; external binding decision narrower than case; missing residual owner for material dispute.

**Rule status:** Model candidate only. A customer-specific policy owner must validate exact criteria and effective scope; `Undetermined` is meaningful, not default false or approved.


## Illustrative two-axis combinations (not deployable states)

| Business disposition | Administrative tracking | Claim that remains false |
| --- | --- | --- |
| Disputed / unresolved | Active | Not "resolved" |
| Disputed / unresolved | Administratively closed under competent policy | Not "settled" or removed from unresolved business measures |
| Corrected & confirmed in named scope | Active for unrelated follow-up | Not whole case automatically resolved |
| Awaiting external evidence | On hold | Not "rejected" or "accepted" by silence |
| Authorized accepted variation | Administratively closed | Only within accepted scope and proven authority |


## Inherited controls

`BA-01-D05`, `BR-C-09/10/11/12/14/20`, `BA02-BRP-01/06/14/15/26`, `BA03-INV-03..08` remain source concepts; status `Candidate` and applicable authority are preserved. `BA04-OD-08/09/10` block unverified external legal-effect and closure automation.
