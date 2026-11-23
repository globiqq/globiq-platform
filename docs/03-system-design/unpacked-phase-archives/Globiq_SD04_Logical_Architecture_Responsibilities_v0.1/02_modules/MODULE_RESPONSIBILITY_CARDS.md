# Logical responsibility cards (12 study candidates)
**Status:** `DRAFT / LANE A / CONDITIONAL EXPLORATION — NOT APPROVED FOR BUILD`  
**Date:** 2026-10-25 | **Decision:** Founder accepted **O2 as exploration baseline**, **O3 conditional worker study**, **O4 possible future**, NOT a deployment or product-scope authorization.  
**Source:** BA00–09 conditional; SD00–03 exploratory; selected SP-A/B/C/D and MVP `NONE`.


## LM-01 — Party & Representation (Both)
**Purpose:** Record identified parties and claims of representation, with provenance/effective period and challenge path.

**Candidate internal state accountable for:** Party/representation claim with issuer, validity and uncertainty. **Who owns real-world truth/decision:** Business principal / delegation owner; system only records and evaluates supplied evidence.

**Invariants:** A party can be external and unregistered; role/session gives no trade authority. **Consequence:** A wrong principal may cross-tenant leak or unauthorized action.

**Permitted collaboration seam:** Reference representation/competence evidence to LM-07 and LM-04; never impersonate authority.

**Evidence:** DOM-03;DOM-04; HC-04;HC-09; AD-02;AD-08. **Explicitly not:** Neither login nor tenant membership grants commercial authority

**Unresolved:** actual product applicability, business owner qualification, exact state boundaries, contract version/schema, SLO, persistence/deployment and security implementation. **Reversible if:** domain validation or QAS results disagree.

## LM-02 — Trade Context & Obligations (RJ-02)
**Purpose:** Maintain a revision-aware trade reference and the conditional applicability of obligations/stages.

**Candidate internal state accountable for:** Qualified context/obligation references and historical applicability. **Who owns real-world truth/decision:** Customer / appropriate legal or trade authority.

**Invariants:** One order may refer to one/many lots/shipments; linkage and completeness unknown. **Consequence:** Unknown context must block definitive comparisons and official status.

**Permitted collaboration seam:** Expose context snapshot/version to review, cases and coordination; prohibit others from patching context state.

**Evidence:** DOM-01;DOM-02;DOM-06; HC-01;HC-03; AD-03;AD-10. **Explicitly not:** No canonical PO-to-shipment hierarchy or automatic contractual interpretation

**Unresolved:** actual product applicability, business owner qualification, exact state boundaries, contract version/schema, SLO, persistence/deployment and security implementation. **Reversible if:** domain validation or QAS results disagree.

## LM-03 — Evidence & Lineage (RJ-02)
**Purpose:** Maintain evidence items, source attribution, version/supersession references and named verification scope.

**Candidate internal state accountable for:** Evidence metadata, versions, provenance and claimed applicability. **Who owns real-world truth/decision:** Issuer/right holder governs authenticity/use; product records versions only.

**Invariants:** Uploader, issuer, custodian and right-holder are separate; content immutable after registration where policy requires. **Consequence:** Old version must remain available for audit subject to legitimate retention/deletion policy.

**Permitted collaboration seam:** Never serve raw/derived evidence by a bypass path; coordinate with LM-04 for eligible use.

**Evidence:** DOM-07;DOM-08;DOM-09;DOM-10; HC-01;HC-02;HC-05; AD-01;AD-03. **Explicitly not:** Upload does not prove authenticity, rights, legal effect or correctness

**Unresolved:** actual product applicability, business owner qualification, exact state boundaries, contract version/schema, SLO, persistence/deployment and security implementation. **Reversible if:** domain validation or QAS results disagree.

## LM-04 — Rights & Disclosure Qualification (Both)
**Purpose:** Qualify read/extract/index/AI-process/share/report separately by subject, principal, recipient, purpose, derivative, time and scope.

**Candidate internal state accountable for:** Traceable purpose/action/recipient-scoped qualification decisions. **Who owns real-world truth/decision:** Competent source/right-holder/policy owner; platform may enforce qualified outcome.

**Invariants:** Permission is contextual and revocable; missing evidence => no effect. **Consequence:** An authorized action may still be prohibited from disclosing contents.

**Permitted collaboration seam:** Every protected effect enforces eligibility; evaluation centralization vs duplicated enforcement remains open.

**Evidence:** DOM-11;DOM-12; HC-05;HC-12; AD-01;AD-02. **Explicitly not:** Not a product-granted legal licence or global allowlist

**Unresolved:** actual product applicability, business owner qualification, exact state boundaries, contract version/schema, SLO, persistence/deployment and security implementation. **Reversible if:** domain validation or QAS results disagree.

## LM-05 — Review & Findings (RJ-02)
**Purpose:** Produce observations, exact check scope, conflicting values, extraction confidence/unknown and human review paths.

**Candidate internal state accountable for:** Review observation and inconclusive finding with evidence references. **Who owns real-world truth/decision:** Competent reviewer sets materiality; system preserves scope.

**Invariants:** Contradiction is not necessarily material and unparseable is not Passed. **Consequence:** LLM text must not replace deterministic comparison/competent judgement.

**Permitted collaboration seam:** Output potential case evidence to LM-06 with provenance; only reads via rights-qualified access.

**Evidence:** DOM-13;DOM-14; HC-02;HC-03; AD-03;AD-05. **Explicitly not:** Finding ≠ breach, approval, medical/legal/physical/official verification

**Unresolved:** actual product applicability, business owner qualification, exact state boundaries, contract version/schema, SLO, persistence/deployment and security implementation. **Reversible if:** domain validation or QAS results disagree.

## LM-06 — Case Qualification (RJ-02)
**Purpose:** Decide eligibility to open/link a case or mark qualification unresolved, preserving review origin.

**Candidate internal state accountable for:** QualifiedCase record with limits and decision attribution. **Who owns real-world truth/decision:** Qualified business owner/adjudicator as applicable.

**Invariants:** A case is an organization/process construct, not automatic legal finding. **Consequence:** Conflicting materiality rules by country/contract remain unresolved.

**Permitted collaboration seam:** Coordinates with LM-08 on follow-up tasks and LM-10 on outcomes; independent qualification guard.

**Evidence:** DOM-15; HC-03;HC-07; AD-04;AD-10. **Explicitly not:** Not every discrepancy is a case; does not decide compensation

**Unresolved:** actual product applicability, business owner qualification, exact state boundaries, contract version/schema, SLO, persistence/deployment and security implementation. **Reversible if:** domain validation or QAS results disagree.

## LM-07 — Delegation & Action Decisions (RJ-02)
**Purpose:** Maintain distinct actor, competent approver, delegation, authorization decision, request and immutable rationale history.

**Candidate internal state accountable for:** Decision ledger incl principal, scope, time and competence evidence. **Who owns real-world truth/decision:** Delegating principal or competent approver.

**Invariants:** Approval decision not performed action; delegate competence not derived from app admin role. **Consequence:** Revoke after enqueue must deny pending effect unless current competence verified.

**Permitted collaboration seam:** LM-04 performs separate disclosure check; LM-09 must not infer approval from sent.

**Evidence:** DOM-05;DOM-17; HC-04;HC-05; AD-02;AD-07. **Explicitly not:** Task assignment and AI proposal ≠ commercial approval

**Unresolved:** actual product applicability, business owner qualification, exact state boundaries, contract version/schema, SLO, persistence/deployment and security implementation. **Reversible if:** domain validation or QAS results disagree.

## LM-08 — Coordination & Tasks (RJ-02)
**Purpose:** Manage scoped tasks, assignees, reminders, due-time claims, wait/escalation events and residual responsibility.

**Candidate internal state accountable for:** Operational tasks/deadlines and acknowledgements (not legal effects). **Who owns real-world truth/decision:** Organization-defined operational task lead.

**Invariants:** Assignment does not give approval; escalation not adjudication; deadline vs technical timeout. **Consequence:** Duplicate reminders must not create duplicated commercial effect.

**Permitted collaboration seam:** Action requests pass LM-07; notifications via LM-09 only when allowed by LM-04.

**Evidence:** DOM-16; HC-04;HC-07;HC-09; AD-04;AD-09. **Explicitly not:** Task owner is not approver; escalation not binding outcome

**Unresolved:** actual product applicability, business owner qualification, exact state boundaries, contract version/schema, SLO, persistence/deployment and security implementation. **Reversible if:** domain validation or QAS results disagree.

## LM-09 — Exchange & External Claims (RJ-02)
**Purpose:** Track prepare/send attempts, delivery evidence, inbound response and official/commercial effect as different claims.

**Candidate internal state accountable for:** Send attempts/known delivery evidence/response and qualified source claims. **Who owns real-world truth/decision:** External institution solely owns its official/commercial act.

**Invariants:** Transport provider ACK and recipient acknowledgment are separate; unknown outcome is first-class. **Consequence:** Retrying non-idempotent external effect may duplicate submissions.

**Permitted collaboration seam:** Use evidence+attributed source; await external qualified confirmation and reconcile uncertainty.

**Evidence:** DOM-18;DOM-19; HC-06;HC-12; AD-07;AD-03. **Explicitly not:** Sent ≠ delivered ≠ replied ≠ official effect; timeout ≠ failure to send

**Unresolved:** actual product applicability, business owner qualification, exact state boundaries, contract version/schema, SLO, persistence/deployment and security implementation. **Reversible if:** domain validation or QAS results disagree.

## LM-10 — Correction & Disposition (RJ-02)
**Purpose:** Record correction proposals/submission/verification separately, admin disposition, business position and uncured duty.

**Candidate internal state accountable for:** Correction provenance, administrative disposition and attributed business position. **Who owns real-world truth/decision:** Competent contractual parties define settlement/dispute effect.

**Invariants:** Reopening or reporting cutoff cannot rewrite business outcome. **Consequence:** Unverified correction and administrative closed cannot become resolved in dashboards.

**Permitted collaboration seam:** Consume LM-09 response evidence and LM-07 authorized decisions, preserve historic disagreements.

**Evidence:** DOM-20;DOM-21;DOM-22; HC-07;HC-08; AD-04;AD-09. **Explicitly not:** Submitted ≠ verified; admin closed ≠ business resolved

**Unresolved:** actual product applicability, business owner qualification, exact state boundaries, contract version/schema, SLO, persistence/deployment and security implementation. **Reversible if:** domain validation or QAS results disagree.

## LM-11 — Sourcing & Offers (RJ-01 independent)
**Purpose:** Represent sourcing need, supplier claims, source timestamps, offer limits and optional human handoff.

**Candidate internal state accountable for:** Source-and-time qualified supplier or RFQ offer representations. **Who owns real-world truth/decision:** Buyer/seller retains commercial selection and offer authority.

**Invariants:** No obligation to onboard seller; no live prices assumed. **Consequence:** Suppliers may supply stale capacity; no blanket verified badge.

**Permitted collaboration seam:** No dependence on RJ-02; only explicit authorized link into LM-02.

**Evidence:** DOM-23;DOM-24; HC-11;HC-09; AD-08;AD-11. **Explicitly not:** Listing ≠ live inventory, supplier verified, accepted deal or shipment

**Unresolved:** actual product applicability, business owner qualification, exact state boundaries, contract version/schema, SLO, persistence/deployment and security implementation. **Reversible if:** domain validation or QAS results disagree.

## LM-12 — AI Evaluation Support (Research only)
**Purpose:** Run controlled investigation proposals with authorized/synthetic fixtures and independent oracle comparison.

**Candidate internal state accountable for:** Versioned research proposal and independent oracle linkage. **Who owns real-world truth/decision:** Independent qualified oracle and rights owner.

**Invariants:** Research model output cannot approve, upload, disclose, change status or issue documents. **Consequence:** Prompt injection, OCR errors, biased ground truth and training-right gaps.

**Permitted collaboration seam:** Expose bounded proposal with references; deterministic/human disposition owned elsewhere.

**Evidence:** DOM-25;DOM-26; HC-10;HC-05; AD-05;AD-06. **Explicitly not:** No production agents, unbounded tools, training rights, autopilot actions

**Unresolved:** actual product applicability, business owner qualification, exact state boundaries, contract version/schema, SLO, persistence/deployment and security implementation. **Reversible if:** domain validation or QAS results disagree.
