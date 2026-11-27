# D1 Logical API/Command/Query Contracts (Not Frozen Paths)

**Scope:** contract semantics only; no URLs, OpenAPI schema or HTTP status codes are approved. Current frontend, AI and backend repositories not inspected. Source `shared/03_OWNERSHIP_AND_INTERFACES.md` explicitly calls all shapes candidate.

## 1. Common envelope and authoritative context
For protected commands: trusted principal, current authenticated user, current ACTIVE Membership, effective role and separately scoped Admin Grant, server-derived tenant; `request_id`/correlation; exact resource ID and version references; expected state/provenance revision; intent-specific idempotency key; purpose; sanitized error. Do **not** accept `org_id`, `role`, `is_admin`, `rights_checked`, maker identity or reviewer identity in body as authorities; any displayed versions/rights claims must be server requalified.

Candidate safe error representation:
```json
{ "error": { "code": "REVIEW_REQUIRED", "message": "Required review is not qualified.", "request_id": "req-syn-01" } }
```
Existing roadmap candidate codes include `UNAUTHORIZED`, `RESOURCE_NOT_FOUND`, `VERSION_CONFLICT`, `REVIEW_REQUIRED`, `LINK_NOT_CONFIRMED`, `RULE_NOT_QUALIFIED`, `INSUFFICIENT_EVIDENCE`, `SOURCE_NOT_PERMITTED`, `EXTRACTION_FAILED`, `CATALOG_UNAVAILABLE`. We add conceptual `PROVENANCE_UNQUALIFIED`, `QUALIFICATION_HELD`, `SECURITY_LOCKED` only as non-frozen candidates. Error wording and response distinction should not expose private resource existence or rights details to unauthorized callers. Do not automatically emit 403 vs 404 until contract/security test review.

## 2. Write command catalog
| Logical command | Input basics | Output/guarantee | Core rejects |
|---|---|---|---|
| `CreateTradeCase` | permitted case metadata | org-owned case ref | inactive role, wrong org, unqualified rights |
| `UploadDocumentVersion` | case ref, doc family/subtype, controlled upload ref, idempotency | new immutable version + uploader/provenance | user not Contributor/Reviewer, real-doc rights missing, unsafe/unqualified family |
| `SubmitFieldCorrection` | version, field key, proposed value/evidence, expected review revision | proposed change or reviewer review draft, not automatic approval | wrong version/role, unqualified evidence, held source |
| `ConfirmFieldReview` | exact version + field set/scope + evidence and expected revision | append reviewer-specific ReviewEvent | self-maker, qualified provenance missing, no role/rights, stale version |
| `ConfirmVersionScopeLink` | invoice version, packing version, lot/shipment/line mapping and evidence | append immutable LinkConfirmation | reviewer maker of either, unreviewed inputs, vague scope, invalid rights |
| `RequestComparison` | qualified link ref, requested rules, explicit intent/idempotency | eligible scoped run or `NOT_RUN`/safe error; never blanket verified | Viewer/Admin-only, missing link/rights, missing unit/lot mapping |
| `RequestExplicitRecheck` | qualified current versions and link, previous run ref optional, **new** intent | new run/result, old history preserved | stale link, no fresh review, old idempotency replay |
| `SubmitProvenanceAmendment` | exact DocumentVersion, amendment kind, claim, permitted evidence refs, expected provenance revision | accepted claim with `PENDING_TRIAGE`, not MakerSet change | other-tenant, Viewer/Admin-only, unsafe or rights-unqualified file |
| `RecordTriageAssessment` | amendment + evidence revision, risk factors, narrow target | audited no-hold / proposed protective hold | unauthorized/implicated reviewer, weak or unknown evidence represented as certain |
| `ActivateProtectiveHold` | qualified triage or trusted objective system guard reference, expected state | authoritative scoped Hold + audit | reporter-selected scope, unqualified actor, revision conflict |
| `ResolveQualificationHold` | hold ID, evidence assessment, expected revisions, resolution reason | scoped release/requalification or continuing hold | self-approval, unqualified independence, other hold active |
| `Invite/ChangeRole/Suspend/Remove` | target membership, role/action, reason, expected version | bounded administrative state + audit | self/last admin, admin target through ordinary path, inactive target |
| `ExecuteEmergencyRecoveryPlan` | immutable plan ID, verifier and approver qualified proof, expected membership state | exact plan executed once with audit | same-human two approvals, self plan, mismatched target or scope, missing authority proof |

Physical command decomposition and whether confirmation vs execution need separate API calls are Stage 6/11 design choices. Avoid a global `/admin/override` or `set_status=VERIFIED` endpoint.

## 3. Representative candidate request: provenance amendment
```json
{
  "document_version_id": "dv-syn-001",
  "amendment_type": "ADD_KNOWN_PREPARER",
  "claimed_person_ref": "person-syn-002",
  "evidence_refs": ["evidence-syn-004"],
  "expected_provenance_revision": "prov-v3",
  "idempotency_key": "amend-syn-01"
}
```
**Trust rule:** no client-side maker assertion immediately changes qualified maker set; backend derives actor and organization from authenticated session. Evidence references are separately authorized to upload/store and use.

Candidate response:
```json
{
  "amendment_id": "pam-syn-011",
  "document_version_id": "dv-syn-001",
  "intake_state": "PENDING_TRIAGE",
  "qualified_maker_set_changed": false
}
```

## 4. Representative candidate: version link confirmation
```json
{
  "invoice_document_version_id": "dv-inv-syn-1",
  "packing_list_document_version_id": "dv-pl-syn-1",
  "scope": { "shipment_ref": "ship-syn-A", "lot_refs": ["LOT-SYN-A"] },
  "line_mapping": [
    {"invoice_line_ref": "inv-line-1", "packing_line_refs": ["pl-line-2"]}
  ],
  "evidence_refs": ["evidence-syn-link-1"],
  "expected_review_revision": "review-rev-6",
  "idempotency_key": "link-syn-1"
}
```
**Server:** evaluate maker sets for both exact versions, independent Reviewer, complete review coverage for required fields, lot/line mapping, time, rights and active holds at commit. Link may be one-to-many when separately rule-qualified, never assumed from PO match alone.

## 5. Representative candidate: comparison result and Viewer lifecycle projection
Qualified detailed response (only after source and derived-field rights):
```json
{
  "representation": "DETAILED_COMPARISON",
  "comparison_id": "cmp-syn-5",
  "source_versions": ["dv-inv-syn-1", "dv-pl-syn-1"],
  "link_confirmation_id": "link-syn-1",
  "scope": {"lot_ref": "LOT-SYN-A"},
  "comparison_outcome": "POTENTIAL_DISCREPANCY",
  "freshness": "CURRENT",
  "current_reliance": "QUALIFIED",
  "differences": [{"field": "quantity", "invoice_value": 100, "packing_list_value": 110, "uom": "carton"}]
}
```
Viewer minimal lifecycle summary **allowlist only**, when the existence/status itself is authorized:
```json
{
  "representation": "LIFECYCLE_SUMMARY",
  "comparison": {
    "execution_state": "COMPLETED",
    "freshness": "STALE"
  }
}
```
`COMPLETED` is a technical execution state, **NOT** `MATCHED`, `APPROVED` or `COMPLIANT`. No outcome, differences, finding counts, supplier/buyer names, document refs, snippet/evidence URL, price or quantities. If a Hold means even exposing status would mislead or violate rights, return a neutral restricted/unavailable projection per authorized context — no fake `CURRENT`/qualified status. Exact shape/status for protected Hold is pending FE/privacy review.

## 6. Field policy and projection tests
Server-side explicit allowlist; not `delete sensitive keys from detailed DTO`. New detailed fields do not flow to Viewer without deliberate policy/rights review. List/search/count/pagination metadata, notifications, exports, logs, cache and error pages are **independent disclosure surfaces** and must not leak protected outcomes. Protected Evidence Source requires **another** object/action/right authorization when accessed via a reference in a detailed result.

## 7. Recovery contract shape (conceptual only)
```text
RecoveryPlan {
  target: existingMembership | verifiedNewRepresentative,
  targetPerson: stableIdentityReference,
  targetOrg, exactActions: [grantAdmin/revokeCompromisedGrant/...],
  immutablePlanRevision, qualificationEvidence,
  verifierPerson, approverPerson, assuranceAndAuthorityProof,
  expiry/oneTimeGuard, expectedMembershipRevision
}
```
Approver is execution actor, not a third executor; two independent humans, no two-account same-human bypass, never restores removed membership or auto-operational role for new representative. Actual identity proof and competent external organization-authority evidence remain open gates.

## 8. Idempotency and effect semantics
- Same intent + same key + same authorized principal/scope gives prior recorded outcome or reconciliation, never duplicate irreversible commit.
- New explicit Re-check uses a **new intent** and idempotency key. Queue duplicates revalidate authorization/rights/holds at effect; jobs carry references and purpose, not timeless permission.
- A timeout is not evidence of failure. Check committed source of truth before replay; represent `UNKNOWN` until reconciliation.
- Source file/AI processing response may be late, partial or `UNAVAILABLE`; no artificial evidence coordinates or confidence.

## 9. Handoff contract checks
**Mostafa:** distinct UI states `pending`, `unknown`, `held`, `completed`, `stale`, `inconclusive`, `discrepancy`, never universal verified.  
**Ragab:** extraction candidates/evidence version-bound, AI no protected-state mutation and no automatic maker accusation.  
**Aya:** exact-version/tenant/role/rights/hold negative tests, DTO keys.  
**Samar:** infrastructure access/secret separation, authorized storage and cache controls, audit/backup testing for relevant staging scope.
