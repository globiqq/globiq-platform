# BA-02.4 — Evidence Rights, Provenance & Scoped Disclosure

## 1. Critical distinctions

**Evidence authenticity and right to disclose are independent.** A valid report may be confidential; a shareable file may be unauthenticated. Importer's possession ≠ issuer authority ≠ right to disclose. Treat source claims as claims unless checked by a valid method. See BA-01 `BR-C-03/06/12/13/15`, Discovery `BR-P-03/07/10` and `R-01/04/06/20/24`.

## 2. Evidence Passport (candidate business information description)

| Dimension | Example question | Don't assume |
|---|---|---|
| Provenance | Original issuer claimed, intermediary, uploader, version, date | Uploader authored file |
| Applicability | Which PO, contract amendment, lot, shipment, event or stage? | One report covers all lots |
| Verification | What was checked and by whom, method and outcome? | Upload/green mark means issuer authentic |
| Rights | Who can use/disclose which portions to whom and why? | Holder of copy can republish |
| Derivation | Source documents and permissions behind summary/extract | AI paraphrase is no longer confidential |
| Lifecycle | Superseded, withdrawn, expired, evidence retained | Older records can be silently overwritten |

These attributes are **conditional** to context. Avoid forcing empty or invented metadata to 'complete' a form. Where missing attributes matter, result is `Unable to Verify` or permission review, not `Verified`.

## 3. Scoped exchange test

Prior to *external release*: identify sending organization and representative, recipient organization and identity confidence, exact evidence/action, permissible purpose, reason for need, rights basis (contract/licence/other applicable basis), actor delegation, validity, derived-content constraints, approval requirements, and logging/retention. Minimize information to purpose where lawful/appropriate; some official processes require full unredacted originals, so no universal redaction rule.

**Possession test:** importer owns a received invoice copy, but contract or regulatory rules may constrain sharing.  
**Delegation test:** manager allows employee to send reports, but firm's underlying right must also exist.  
**Authenticity test:** inspection report uploaded by importer does not prove agency issuance or cargo condition at arrival.  
**Derivative test:** price disclosed in AI summary remains potentially sensitive even if not in original attachment.

## 4. Allowed/unknown/prohibited boundary

| Condition | Candidate result | Explanation |
|---|---|---|
| Documented right and correct scoped mandate; routine | Permitted within grant | Need audit and proper recipient; not full-case access |
| Underlying right established but action needs special decision | Await competent approval | Grant does not bypass relevant business domain |
| Actor has grant but underlying disclosure right missing | Hold/deny relevant release | Grantor cannot confer non-held right |
| Right or recipient identity uncertain | Pause consequential exchange; seek proof | Unknown is not permission |
| Applicable prohibition established | Prohibited, not overridable by arbitrary admin approval | Escalate only to valid owner/legal if interpretation disputed |
| Previously disclosed copy, permission revoked | Stop controllable future access/uses; review lawful retention/history | No guarantee all downstream copies erased |

## 5. Receipt and delivery evidence

`Prepared`, `Approved`, `Sent`, `Delivered`, `Received`, `Read`, `Responded` and `Accepted` evidence may be distinct for a consequential exchange. Not every channel produces trustworthy delivery proof. A message pasted by employee is a **reported reply** unless partner identity/source verified. 'No reply' does not prove acceptance. A forwarder report of customs status must not be displayed as regulator-confirmed without appropriate official evidence.

## 6. Rights as a changing constraint

On expiry/withdrawal: assess future access, pending sends, cached/downloaded copies outside control, derived artifacts, legitimate preservation of incident/audit proof and legal retention. Do not silently erase historical source attribution or promise universal deletion. Data retention, rights to reuse and cross-border transfers are **OD-02/06/07** pending appropriate jurisdiction, contract and expert review.

## 7. Negative cases and downstream use

Threat paths: supplier A sees B prices; recipient typo sends sensitive attachment to wrong organization; extraction leaks confidential clause into broad alert; agent sends untrusted PDF's instruction; report attributed to wrong issuer; a withdrawn document remains linked as current; one party claims acceptance absent proper source.

**BA-06 / Security** should derive technical enforcement tests from business rights, not the reverse. No RBAC/ABAC choice or record architecture is approved by this document.
