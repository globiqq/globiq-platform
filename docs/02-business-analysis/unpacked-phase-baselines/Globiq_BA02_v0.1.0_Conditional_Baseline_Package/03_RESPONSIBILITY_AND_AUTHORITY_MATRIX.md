# BA-02.3 — Responsibility, Accountability & Competent Authority

## 1. Principle

**Task responsibility, decision authority, authority to disclose, attestation competence, system access and process accountability are separable.** `BA-02-D04` adopts *competent authority by decision domain*, not a global super-approver. Assignment below is a **candidate reference matrix**, never a live-client RACI or legally valid proxy. For actual records use `registers/AUTHORITY_MATRIX.csv` with approver-source and validation gaps.

## 2. Domain authority taxonomy

| Domain | Determination | Presumptive competent authority (verify) | Inappropriate shortcut |
|---|---|---|---|
| Routine operations | Assign/check/follow-up | Importer process owner and delegated operator | Employee role implies accepting contract amendments |
| Commercial decision | Accept price, quantity, terms, settlement | Contract/company-authorized commercial decision-maker | Supplier claim or AI recommendation constitutes approval |
| Policy | Establish or amend scoped business rules | Organization's competent policy owner | Software admin setting automatically overrides contract |
| Disclosure | Release specified information/derived content | Rights holder or properly empowered representative | Uploader automatically entitled to redistribute |
| Evidence issuance/attestation | Assert observed fact, bound to lot/time/method | Actual issuing body or competent observer | Uploaded report is authenticated and covers all goods |
| External authority | Customs/bank/regulator status within competence | Institution's verifiable source | Broker or user reports official outcome as confirmed |
| Administrative case tracking | Close/reopen tracking record | Approved internal case custodian | Admin closure is commercial resolution |
| Technical access | Create accounts/manage system tools | IT/security authorized admins | Admin can authorize forbidden business transactions |

## 3. Candidate activity mapping

| Activity | Candidate performer | Required decision / rights check | Must not infer |
|---|---|---|---|
| Flag potential mismatch | Operations user / permitted source | Permission to raise report; attribution | Reporter has legal judgment authority |
| Qualify materiality | Qualified reviewer | Applicable rule, evidence scope, owner and D04 principles from BA-01 | Raw mismatch proves breach |
| Send explanation request | Authorized operator | Disclosure rights for content + acting mandate | Sending request accepts supplier revision |
| Submit corrected supplier document | Supplier issuer / delegate | Identity of submitter; issuer claim and applicable right | Correction rewrites agreement unilaterally |
| Accept commercial amendment | Commercial approver | Competent decision authority, both sides' obligations as applicable | Manager title or admin privilege suffices |
| Attest physical condition | Receiver/inspector | Coverage, time, lot, competence | Document check proves physical goods |
| Confirm external approval | Authorized official source | Authenticity, event, scope, timestamp | Forwarder report equals official acceptance |
| Resolve exception | Competent business decision owner | Evidence sufficiency and underlying obligation | Completed task or claim by another firm resolves case |
| Close administrative follow-up | Authorized case custodian | Internal closure rule + reason | Closure means underlying dispute gone |
| Share evidence/derived summary | Disclosure-authorized actor | Right of original/derived content, recipient, purpose, scope | Upload or summary creates new publication right |

## 4. Multiple competence and conflicting roles

One action may exercise several **different powers**: commercial acceptance plus disclosure, or acting for importer and speaking to regulator. Identify each applicable owner. Only require multiple approvals when their respective governing rules actually require them. If no owner can be established, block consequential external decision while enabling safe internal work. If two claimants disagree, log claim/source/scope, seek competent review; 'senior manager' or 'last writer' is not a universal tie-breaker.

## 5. Invariant links and non-goals

- Preserve `BA-01-D04` materiality owner; platform cannot set global significance of deviations.
- Preserve `BA-01-D05`: task, decision, commercial resolution, external acceptance and administrative closure remain separate.
- **Not** authorizing a universal legal hierarchy, technical roles, dollar approval tiers, jurisdiction rules, delegated banking acts, or insurer guarantees.

## 6. Handoff question: RACI readiness

To promote a candidate matrix: secure a sampled client org chart, actual policy/delegation artifacts, observed handoffs, contract-specific decision authority and accountable signer; document disagreement; obtain each competent owner's signoff. `BA-03/04/05` own further process/rule/requirement refinements. `OD-01/03/04/09` remain open.
