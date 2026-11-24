# BA-06.04 — DA-02 Source Discovery, Availability & Purpose-scoped Qualification

> **CONTROL — CONDITIONAL ANALYTICAL BASELINE:** Founder approval applies only to BA-06-D01…D04 analytical strategy and controlled documentation. All IR/DS/DQ/AO/GT/EV/NT/UP/OD, rights, policies, datasets and test outcomes remain unvalidated candidates. Inherited G-03 and BA-04/05 gates open. No models, agents, tech architecture, MVP, accuracy targets, live automated actions or verified client permissions.



## 1. Data Source Class ≠ verified Client Data Asset

The 14 DS entries below are analytical groupings derived from BA-01…05 and the AI vision; they do not confirm a client system, contract, API, current supplier offer, official integration or permitted dataset. Assessment must preserve five separate states: identified conceptually; actual existence verified; practical access feasible; rights for intended use qualified; data fitness proven for named decision.

## 2. Candidate source-class register

| DS | Source class | Source examples | Relevant decisions / AI | Prospective custodian |
| --- | --- | --- | --- | --- |
| DS-01 | Commercial Obligations | Contracts; Purchase Orders; authorized amendments | DC-01/02/03/07/08 | Exporter/importer commercial team |
| DS-02 | Shipment & Lot Context | Shipments; partial allocations; lots; quantities and units | DC-01/02/03/04 | Importer/exporter logistics |
| DS-03 | Trade Documents | Packing List; invoice; certificates; inspection documentation | DC-01/02/06/07 | Issuer/custodian varies |
| DS-04 | Evidence Verification | Issuer checks; review notes; corroboration and provenance | DC-01/02/03/08 | Qualified verifier |
| DS-05 | Operational Reviews & Cases | Signals; reviews; tasks; case and decision contexts | DC-03/04/05/07/08 | Client operations |
| DS-06 | Policies & Decision Rules | Competent contract, process, severity, escalation and closure policy | DC-02/03/04/05/07/08 | Competent client policy owner |
| DS-07 | Data Rights & Restrictions | Sharing mandates; permitted purposes; processing/retention rights | DC-06 and cross-cutting | Underlying rights holder / legal |
| DS-08 | Organization & Actor Authority | Delegated actors; scope; valid-from/to; revocation | DC-03/05/06 | Client authority owner |
| DS-09 | Communications & Exchange Evidence | Email or other communications; delivery and reply proof | DC-05/06/07 | Communication custodian |
| DS-10 | Competent External Determinations | Where applicable, verified official or competent determinations | DC-07 | External decision domain owner |
| DS-11 | Measurement & Operational Baselines | Labor, false alert, case cohorts, times, costs | DC-04/08 / K-01…10 | Product measurement owner |
| DS-12 | Supplier / Buyer Intelligence | Profiles; listings; availability; verification and trade history | RJ-01 / AO-08 | Participating suppliers/buyers |
| DS-13 | Commercial & Logistics Reference | Quotes; shipping services; costs; estimates and validity | RJ-01 / AO-08 | Providers / authorized data suppliers |
| DS-14 | AI Evaluation & Security Evidence | Consented test cases; reviewed labels; control/monitoring observations | AO-01…10 / G06-03/04 | AI evaluation + security owners |


## 3. Evidence needed for each future actual source

| Dimension | Question / verification artifact | Unverified result |
| --- | --- | --- |
| Existence | Observed source/system/file under an authorized walkthrough | UNKNOWN AVAILABILITY |
| Access | Permitted practical retrieval path and actor | INACCESSIBLE or UNKNOWN — never absent |
| Purpose | Named task/IR/DC and necessary data scope | Not qualified for proposed use |
| Rights | Underlying holder, contract/other appropriate rights basis, permitted operations | Pause affected processing |
| Coverage | Representativeness across lots, revisions, languages and stages | Limited scope, cannot generalize |
| Version/time | Applicable version and observation/effective time | May not support current decision |
| Quality | Purpose-specific tests from DQ register | Not fit until demonstrated |
| Cost/burden | Acquisition, labeling, retention and reviewer labor | Do not assume net value |


## 4. Purpose-scoped approach under BA-06-D03

A limited sample may be enough to examine a semantic failure mode, but not model production performance. Start with synthetic examples for pure branch/guardrail reasoning where appropriate; use actual customer files only when a clear legitimate purpose, appropriate handling right and qualified evaluation plan exist. Re-check license and possible processor/retention terms if the proposed use changes from internal review to indexing, external AI processing, training, sharing or live operations.

## 5. RP-01 source-specific warnings

Packing Lists may exist as PDF but contain no stable machine-readable shipment identifier. Invoices and amendments may conflict or be partial. Claimed customs/official outcomes from forwarders are not official verification without a competent source. Benchmark time from email workflow does not by itself prove reductions in customs clearance or demurrage. Different importers may have entirely different systems and workflows.

## 6. Source Qualification Example — DS-03

**Potential asset:** Packing List of a test shipment. **Hypothetical purpose:** compare scope and quantities within DC-01/02. **Availability:** unknown. **Data-rights:** unknown. **Version:** unknown. **Independent ground truth:** none established. **Allowed conclusion:** candidate source for discovery, not a verified dataset, permission or document-authenticity guarantee.
