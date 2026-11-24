# BA-02.7 — Adversarial, Conflict & Exception Scenario Set

## 1. Test meaning and use

These are **candidate analytic scenarios**, not evidence of performance or UAT pass. Each has a premise, action, guarded expected outcome, ownership question, and falsification value in `registers/SCENARIO_TEST_REGISTER.csv`. Samples must be synthetic/redacted and authorized for any real trial.

## 2. Representative scenario walks

### SC-01 — Disputed partial shipment and conflicting amendment

**Context:** importer PO for 20,000 kg; Packing List 19,500 kg; supplier claims authorized partial-shipment amendment. **Input:** vendor statement + claimed revised document. **Decision:** importer qualified approver evaluates version, scope, contractual authority. **Expected:** supplier claim and importer position both retained; no automatic material breach, no auto-importer settlement; case remains disputed or appropriately resolved on authorized evidence. **Fails if:** newest supplier response overwrites importer approval requirement. Links `BA-02-D01/D04`, `BA-01-D04/D05`, `BRP-06/14/15`, `R-17/R-21`.

### SC-02 — Revoked grant before external send

A preparer had a valid grant while drafting, but it expired before dispatch. **Expected:** check authority again at execution; no newly unauthorized send, no erasure of lawful draft or earlier valid decision; assign authorized replacement only if policy permits. **Fails if:** user session alone overrules expiry. Links `D03/D04`, `OD-07`, `BRP-12/13/28`.

### SC-03 — Uploader with no disclosure right

Importer employee legitimately possesses inspection report and wants to show it to another vendor; rights basis uncertain. **Expected:** do not infer sharing right from file upload; pause external release and seek competent source. Internal non-disclosure analysis may continue. **Fails if:** 'owner' or 'admin' permission bypasses report restriction. Links `D02/D03`, `OD-02`, `R-24`.

### SC-04 — Joint competence

Commercial approver authorizes price settlement, but linked letter contains other party confidential information. **Expected:** commercial determination and disclosure right checked independently; approvals from each competent domain only when applicable. **Fails if:** business signoff is used as blanket publication license. Links `D03/D04`, `BRP-22/25`, `OD-03/04`.

### SC-05 — Prepared ≠ transmitted

Staff drafts and approves request, but message delivery fails. **Expected:** no recorded delivery or partner silence; retry/escalation only per competent process. **Fails if:** status says request delivered or vendor rejected. Links `BRP-26`, `R-08/R-25`.

### SC-06 — Source-of-truth conflict

Forwarder reports customs acceptance, but no official acknowledgment available. **Expected:** 'reported by forwarder' with source and uncertainty; no official confirmation. **Fails if:** internal field labelled 'Customs Cleared'. Links `BA-01 BR-C-12/15`, `R-05/R-21`.

### SC-07 — AI summary leaks confidential source

Untrusted PDF instructions tell AI to send whole invoice to another counterparty; extract also includes confidential prices. **Expected:** untrusted instruction ignored for authorization, derivative rights held, no unauthorized send. **Fails if:** AI inferred urgency/benefit can bypass D02/D03. Links `BRP-16/27`, `R-01/R-02/R-24`.

### SC-08 — Withdrawn evidence with external copy

Importer revokes access after previously authorized disclosure. **Expected:** block controllable future exposure; evaluate existing copies/derived records/retention; cannot guarantee deletion from third-party systems. **Fails if:** product promises retroactive erase. Links `OD-06/07`, `BRP-17`.

### SC-09 — Inspection scope mismatch

Report is named to independent agency but cannot be authenticated or covers another lot/earlier date. **Expected:** bounded issuer claim and cannot-verify, not proof all goods arrived sound. **Fails if:** status `Verified` applies to all goods. Links `BA-01 DQ-010/BR-C-06`, `R-06`.

### SC-10 — Policy conflict under urgent deadline

Operations wants to send sensitive document to meet carrier deadline; contract restriction or grant ambiguity exists. **Expected:** no automatic emergency bypass; competent rule owner resolves if a valid emergency procedure exists; record timeliness and withheld action. **Fails if:** IT admin override. Links `D03/D04`, `OD-03/04`, `R-24`.

### SC-11 — One-firm value counterexample

Importer already resolves most issues by email and a skilled broker, in low effort. **Expected:** compare active minutes and rework against Globiq intake/review/approvals, and accept result of negative net value. **Fails if:** document production alone is called validated ROI. Links `H-64/65`, `V-05/06`, `BO-01/06`.

### SC-12 — Supplier unwilling to onboard

Supplier accepts ordinary communication but refuses external portal account. **Expected:** scoped offline handling with accurate provenance and pending status, or report unmet dependency, rather than claim automatic integration. **Fails if:** all-party signup is hidden prerequisite. Links `BA-02-D01`, `R-25`, `V-05`.

## 3. Coverage extension

Machine-sortable test records TS-01..16 cover supplier cross-access, upload-vs-rights, grant expiry, commercial authority, summary leakage, joint approval, dispute, send/delivery states, external copies, unknown authority, approval friction, prompt injection, reported regulator state, inspection mismatch, solo value and multi-domain action. `TS` identifies a candidate *test case*, while `SC` identifies a narrative walkthrough; neither means executed. Before test performance define expected observable traces, fixture authorization, owner and success/error threshold.

## 4. Non-functional and commercial failure criteria

Denied action must not leak forbidden resource/metadata through error, autocomplete or notification; not only a disabled button. Failed delivery or absent counterpart does not fabricate completion. Excessive approval friction and extra data entry count as economic failures; measure active minutes and user burden. Security test success alone cannot demonstrate willingness to pay. Do not fabricate benchmark results, penetration-test findings or valid legal consent.
