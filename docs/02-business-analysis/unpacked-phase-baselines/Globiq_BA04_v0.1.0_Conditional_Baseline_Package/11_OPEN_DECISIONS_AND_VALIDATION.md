# BA-04.11 — Open Decisions, Validation Tasks & Readiness Gates

## 1. Open decision register (owner unconfirmed)

| ID | Open question | Competent owner (proposed) | Blocking point | Inherited dependencies |
| --- | --- | --- | --- | --- |
| BA04-OD-01 | Client-specific comparison/reconciliation and amendment-version applicability | Trade/contract SME | Before real comparison policy acceptance | BA03-OD-01;BA03-OD-03 |
| BA04-OD-02 | Evidence sufficiency and authentication requirement per consequential decision | Decision-domain policy/evidence owner | Before definitive high-impact proof reliance | BA02-OD-02;BA03-OD-09 |
| BA04-OD-03 | Applicable materiality policy, thresholds if any, version and delegated assessor | Client policy/commercial owner | Before binding materiality classification | BA03-OD-03;BA02-OD-03 |
| BA04-OD-04 | Case promotion/link policy and review completion criteria | Case/process policy owner | Before executable case qualification | BA03-OD-03;BA03-OD-04 |
| BA04-OD-05 | Actual action grants, sensitive approval, concurrent competent authorities | Importer competent business authority | Before consequential delegated action | BA02-OD-01;BA02-OD-03 |
| BA04-OD-06 | Disclosure entitlement, derivatives, recipient and data retention restrictions | Rights holder + legal/data owner | Before live external disclosure | BA02-OD-02;BA02-OD-06;BA03-OD-08 |
| BA04-OD-07 | Policy/contract/legal applicability conflict resolution and version hierarchy | Competent contract/legal/policy authority | Before contested binding conclusion | BA02-OD-04 |
| BA04-OD-08 | Recognition conditions for external decisions, contracts and representations | Commercial/contract/external competent authority | Before binding decision-effect recognition | BA02-OD-05;BA03-OD-08 |
| BA04-OD-09 | No-response timing, delivery proof, escalation and silence consequences | Process + contract owner | Before SLA/timeout automation | BA02-OD-08;BA03-OD-05 |
| BA04-OD-10 | Business resolution evidence, partial closure, admin closure, reopen and residual owner | Authorized case/process owner | Before automated status closure or case reporting | BA03-OD-04;BA02-OD-07 |
| BA04-OD-11 | Allowed AI recommend-only vs act, review, safety, source and permissions | Business/security/ML owners | Before consequential agent execution | BA02-OD-10;BA03-OD-09 |
| BA04-OD-12 | Field test decision models, metrics, buyer value and feasible data access | BA researcher + product + consenting pilot and buyer | Before verified decision rules, TO-BE ROI/MVP | BA03-OD-01;BA03-OD-06;BA03-OD-07;BA03-OD-10 |


Each owner is **a proposed role**, not a person who accepted assignment. Open decision statuses are inherited and explicitly retained; BA-04 signoff does not close BA-02 or BA-03 risks automatically. See `registers/OPEN_DECISION_REGISTER.csv` for links to decisions and prior gate owners.

## 2. Readiness gates

| Gate | Requirement | Status | Effect |
| --- | --- | --- | --- |
| G04-01 | DC boundaries, lineage, unknown paths, founder decisions | PASS — desk analytical only | Does not prove case-level truth |
| G04-02 | 45 candidates tracked, canonical rule families, 12 OD, test cases, QA checks | CONDITIONALLY PASS after artifact QA | Documentation approval only |
| G04-03 | Rule source, exact scope/jurisdiction/time, competent owner, actual signoff | OPEN | Blocks binding affected customer decisions |
| G04-04 | Adversarial and normal cases with domain SME expected outcomes and error measures | NOT PASSED | Blocks production decision logic |
| G04-05 | Rights, identity, permissions, data protection, security and incident readiness demonstrated | NOT AUTHORIZED | Blocks live sensitive disclosure or AI actions |
| G-03 | Observed process and competent executable rule validation | OPEN (inherited) | BA-03 AS-IS remains unverified |


`G04-01` is a desk conceptual review. `G04-02` is a documentation check only after complete package QA. `G04-03` source-owner validation remains open, `G04-04` model testing has not happened, `G04-05` excludes live consequential data/actions. **G-03 inherited Process + Rules remains OPEN** because there is no verified AS-IS or customer-approved rule set.

## 3. Validation program

**V-B04-01 — Competent policy interviews:** source, authority, effective dates, applicable trade stage, version/claim, materially varying rules. Obtain demonstrable owner signoff rather than founder inference.  
**V-B04-02 — Real-case reconstruction:** follow BA-03 consent-first `RP-01` chronology, preserving what each actor knew at each decision; contrast partial shipments, missing changes, disputes and no-issue cases.  
**V-B04-03 — Decision table review:** get domain SME expected outcomes for known, unknown, conflicting, out-of-scope and banned-data cases; cross-check DC-01…08.  
**V-B04-04 — Rights/identity pilot:** confirm firm entitlement and actor grant separately for sample document and derivative disclosure; protect personal/confidential data.  
**V-B04-05 — Safety and failure tests:** simulate denied grant, revoked approval, fake official status, wrong version, no-response and administrative close; do not use production data without authority.  
**V-B04-06 — Cost/value measurement:** quantify active human effort, false alerts, review-not-case labor, rework, waiting, unresolved outcomes, and adoption burden; compare BA-03 TO-BE A/B/C/D.  
**V-B04-07 — Buyer/commercial investigation:** actual S-02 budget owner, willingness and viable ROI; not inferred from users enjoying prototype.

### Test prioritization by consequence

Decisions with external disclosure, contractual amendments, legal-effect statements, unverified official claims, high-consequence materially disputed actions or AI agent actions cannot rely on a synthetic-only test result. Each requires competent policy source, identity/right/authority, auditable evidence and adversarial verification before consequential use. Internal non-consequential drafting may be evaluated separately within proper privacy rights.

## 4. Falsification triggers

Reopen materiality model if authorized customers cannot define workable policy or delegated roles; reopen qualified case model if pilot reports unmanageable case churn; reopen evidence decisions if unavoidable false/unknown rates negate net benefit; reconsider collaboration if rights friction exceeds gains; reconsider business value if incumbent process/targeted document tool wins net effort comparison. Revision must be a new controlled version and retain prior signoff history.
