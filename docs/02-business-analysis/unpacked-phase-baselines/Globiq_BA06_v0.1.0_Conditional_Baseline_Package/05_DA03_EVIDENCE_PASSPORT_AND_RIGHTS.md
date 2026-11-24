# BA-06.05 — DA-03 Provenance, Evidence Passport, Rights & Governance

> **CONTROL — CONDITIONAL ANALYTICAL BASELINE:** Founder approval applies only to BA-06-D01…D04 analytical strategy and controlled documentation. All IR/DS/DQ/AO/GT/EV/NT/UP/OD, rights, policies, datasets and test outcomes remain unvalidated candidates. Inherited G-03 and BA-04/05 gates open. No models, agents, tech architecture, MVP, accuracy targets, live automated actions or verified client permissions.



## 1. Three independent contracts (D02)

**Shared Evidence Passport:** source / attributed issuer / uploader / custodian / rights holder / version / date / applicable transaction / what checked. **Decision-scoped Information Contract:** named claim, applicable policy/period, evidence sufficiency, conflicts, unknowns, competent owner. **Independent Rights Qualification:** allowed operations, data sections, subject actor, purposes, recipients, processors, derivative/retention limits, applicable time. A rights gate applies **before affected source processing**, not just after reasoning.

## 2. Evidence Passport dimensions (BA-02 continuity)

| Dimension | Needed to understand | Forbidden inference |
| --- | --- | --- |
| Provenance | Issuer claim; uploader; transfers; custodian | Uploader authored the evidence |
| Applicability | PO/lot/shipment/stage/period | One report applies to every lot |
| Verification | Method; qualified verifier; check outcome | Upload or green badge means authenticity |
| Rights | Underlying owner and scoped permissions | Possession grants unrestricted redistribution |
| Derivation | Extract and AI summary source lineage | New wording removes confidentiality |
| Lifecycle | Withdrawal, supersession, time and records | Superseded evidence silently overwritten |


## 3. Rights operation distinctions

| Operation | Candidate verification | Unknown/unqualified treatment |
| --- | --- | --- |
| Read/retrieve | Subject, resource scope and permissible purpose | Hold affected retrieval |
| Extract/transform | Derived use basis and source entitlement | Hold affected transformation |
| External AI processing | Processor/region/terms and scope where relevant | Do not submit affected client data |
| Embed/index/cache | Retention/searchable derivation and secondary use basis | Do not presume indexing allowed |
| Disclose/share | Recipient, purpose, minimization, underlying right and actor grant | Hold affected external disclosure |
| Reuse/training | Scope of reuse versus operation-only review | Do not train or improve model on data by assumption |
| Monitor/audit | Purpose-limited metadata/content, access and retention | Avoid unnecessary sensitive capture |
| Retain/remove | Applicable obligations, grants, technical control and history | No promise of universal deletion |


## 4. Governance failure scenarios

A confidential report may be authentic but not shareable; a permitted copy may be unverified. A grant to an employee cannot confer rights the organization does not hold. When access is revoked, review **future controllable uses**, derivative outputs and lawful retained historical evidence; do not erase evidence of a past valid action or claim all downstream copies can be deleted. Actual rights and retention rules remain client-, contract-, jurisdiction- and time-specific and require competent approval.

## 5. AI agent safety and reporting

An agent cannot launder confidential source contents via paraphrase. A monitoring agent may also expose sensitive data in traces. Cross-organization data reuse, retrieval, summaries, caching and third-party processing must be individually justified. BA05-QR-004 and QR-024 are still direct-test gaps, not automatically closed by these written rules.

## 6. No technical controls approved

This information governance is an analytical specification: **no RBAC/ABAC, tenant schema, permissions engine, API gateway, database encryption design, model-provider choice or retention duration** has been approved.
