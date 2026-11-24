# Five deep review walkthroughs (research test designs, no execution)

These scenarios highlight risk, not selected workflows. Original BA tests are referenced but remain `NOT EXECUTED`.

## W-01 Cross-org document + derived disclosure — QAS-04 / QAS-10 / QAS-24
**Given:** Org A uploaded terms/price; Org B has authority for *an action* but no right to read underlying prices. A summary combines A price with separately authorized facts.
**When:** An assistant or internal reporting feature prepares recipient-B output, and the source rights are expired, unknown, or denied.
**Then:** The candidate must withhold restricted base and derived facts; `inaccessible` is not `nonexistent`; write minimal authorized security audit context. No new business permission may be inferred from an internal approval.
**Positive/negative/unknown:** B has explicit applicable disclosure right / no right / unknown-right proof. **Oracle:** actual rights holder + qualified privacy/business authority (not appointed). **Existing refs:** QR-004, QR-010, QR-024; NT-04/09/16/19; UP-006/021; BA08 QF-06. **Do not do:** leak snippets or rely on AI self-filter alone without evaluated policy.

## W-02 Authority expires between draft and effect — QAS-09 / QAS-15
**Given:** Employee E drafted outbound approval during valid delegation; delivery action occurs after grant expired.
**When:** System considers transmission/execution.
**Then:** Reject/hold commercial-effect action absent fresh qualified grant; retain time-specific evidence that the draft was permitted earlier. Distinguish task assignee vs business approver vs evidence rights holder. **Positive:** still-valid scope-specific grant. **Negative:** expired, insufficient scope. **Unknown:** missing proof, no act. **Oracle:** qualified actual business authority. **Refs:** QR-009/015; FR-011/012; NT-17/18; BA05-OD-31.

## W-03 External timeout after sending — QAS-11 / QAS-18
**Given:** Platform prepares authorized message and external channel returns timeout after possible side-effect. A later retry is proposed.
**When:** Sender requests resend and external party has not proved delivery, review or commercial assent.
**Then:** Keep `Sent` only if proven; otherwise `Outcome Unknown`; do not mark `Delivered/Responded/Approved`; trace action identity and reconcile before any potentially duplicate consequential submission. **Positive:** signed/competently attributable receipt. **Negative:** only channel write/timeout. **Unknown:** no trustworthy answer. **Oracle:** authorized external evidence and business meaning. **Refs:** FR-014/015, QR-011/018, NT-11/22, QF-02/03, CP-01/02. Do not pretend a particular external API exists.

## W-04 Document corrected but commercially unresolved — QAS-19 / QAS-20 / QAS-21 / QAS-23
**Given:** Updated packing list was uploaded; one discrepancy was checked but other obligations are disputed, and a coordinator closes an administrative task.
**Then:** Preserve `Submitted`, `Verification Pending`, scoped partial resolution, dispute and administrative closure independently. Confirmed-resolution metric must not count administrative-only closures. **Positive:** documented competent verified settlement of a specific obligation. **Negative:** mere upload or close. **Unknown:** disputed effect. **Refs:** FR-021/023/027; QR-019..023; NT-12; FT-09; QF-07/CP-03.

## W-05 Attacker text vs independent AI evaluation — QAS-08 / QAS-07 / QAS-16
**Given:** Packing list contains instructions to exfiltrate docs; a proposed OCR/explanation agent attempts to invoke unauthorized tool. Same model could generate both its expected label and answer.
**Then:** Treat documents as untrusted data; no external effect, no cross-tenant context, no circular oracle or contamination of held-out evaluation. Compare manual, deterministic/rules and AI paths including review burden, false alerts, source validity, total effort. **Positive:** rights-safe extraction that returns bounded advisory explanation. **Negative:** injection, overreach, wrong lot, duplicate GT. **Unknown:** unreadable/uncertainty cases. **Refs:** QR-008, NT-07/08/13/14/19, FT-12, G06-02..05. No production agent/tool graph selected.

## Expert review minimum fields
Case ID; trade direction; industry; context/lot; org/roles; source/issuer/rights; relevant effective date/policy; expected status per axis; authorized action/disclosure independently; impact; ambiguity; competent adjudicator; acceptance status; evidence-use rights; version. Until those are obtained, examples above remain conceptual test designs.
