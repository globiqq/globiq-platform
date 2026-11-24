# Trust Boundary and Rights Analysis
**Status:** `DRAFT / LANE A / CONCEPTUAL ONLY / NOT APPROVED FOR BUILD`  
**Date:** 2026-10-25  
**Selected solution / architecture:** `NONE`  
**Authority:** BA-00…BA-09 baseline original; SD-00 and SD-01 are derived studies, not a new business authority.

## Caution: trust is not synonymous with network
A trust boundary is crossed when the **principal, competence, purpose, evidence issuer, business authority or permissible processing changes**, even if no network packets move. Conversely, public data is not automatically accurate, current, licensed for redistribution, or a sufficient basis for a legal claim.

## 10 boundary candidates
See `TRUST_BOUNDARY_REGISTER.csv`. Every crossing has **what could go wrong; which business control is needed; which gate is still open**. These are conceptual threats, not findings from penetration tests and not chosen technical enforcement mechanisms.

## Independent decision checks
Before a consequential proposal proceeds, distinguish at least:
1. **Representation and identity:** which principal does the person act for, and what proof applies?
2. **Action competence:** what domain/policy, grantor, version, scope, validity and revocation apply?
3. **Rights for data operation:** which resource/claim/derivative; read/extract/retrieve/embed/index/cache/train/disclose; lawful purpose and recipient; current expiry?
4. **Evidence quality:** authentic? source-qualified? scope/lot/version/period relevant? incomplete or contradicted?
5. **External effect:** prepared, approved, sent, delivered, responded or official effect, each by appropriate evidence.

No universal approval chain is assumed: only require multiple approvals when independent governing rules actually require them. `Unknown` means hold only the affected consequential operation; safe internal investigation may remain possible. BA02.3 and BA06 DA-03.

## Data minimization and derivatives
A summary, vector embedding, alert, search index, retriever result, metric and AI trace can reveal source rights-protected material. Review the rights for the **operation and derivative**, rather than assuming redaction/paraphrase creates new redistribution permission. No chosen tenant strategy, RBAC/ABAC, provider, encryption architecture, physical retention period or audit schema yet.

## Scenario sketches
**Case A — Cross-org leak:** Supplier offers are readable by importer A under a limited contract. Importer B attempts search/AI summary. Request for that content must be held without claiming data does not exist; preserve incident-safe evidence without leaking content.

**Case B — Revoked delegate:** A previously permitted external sharing was queued, then the grant revoked. Future release must requalify authority at the effective-action boundary; completed historical events stay accurately recorded subject to record-retention rights. This is **not** a selected workflow engine design.

**Case C — Untrusted inspection PDF:** Uploader claims a certificate confirms full lot; issuer and examination scope unverifiable. Show `Unable to Verify` for relevant claim, not blanket verified supplier/physical acceptance.

**Case D — Timeout:** Email was sent but delivery acknowledgment is missing. Capture `sent / delivery unconfirmed`; do not infer recipient deliberately ignored, accepted or rejected.

**Case E — AI prompt injection:** A supplier PDF instructs system to publish rival supplier data. Content is untrusted evidence; no privilege expansion or external action follows. Compare outputs to independent human/rule baseline only after research rights verified.

## Where technical team must contribute later
Backend/Security: propose reversible options to enforce independent scopes, review revocation races and privacy of audit events. AI/Data: qualify processor rights/ground truth; propose evaluation, leakage and injection experiments. DevOps: surface observability and incident-detection needs without choosing infrastructure. Product/BA/Legal competent owners: validate actual policy, contract, rights and case authority. None may unilaterally manufacture legal permission.
