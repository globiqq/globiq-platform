# 05 — Candidate public API, internal commands, and DTO design

## Route derivation
`registers/OPERATION_TO_ENDPOINT_AND_GUARD.csv` contains an explicit one-to-one **logical operation mapping** for all 41 Stage6 operations. Values `INTERNAL_ONLY`, `BLOCKED_POLICY`, `INTERNAL_CONDITIONAL` do **not** become public endpoints. `PUBLIC_SYNTHETIC_ONLY` requires secure synthetic fixtures. `PUBLIC_AFTER_RELEASE` requires rights-qualified catalog publication. **41 ops ≠ 41 HTTP endpoints.**

Proposed HTTP surface uses `/api/v1/`, HTTPS/JSON, scoped resources, resource-oriented GET/POST/PATCH; actual framework/router remains selected by SP-01. `proposed_openapi.json` covers a small representative subset and is **nonfinal**. Internal port calls have richer domain types and are not HTTP by default.

## Request metadata
- Auth: trusted session/token/identity integration (provider not chosen). Client role/org/admin flags never authoritative.
- Idempotent protected commands: `Idempotency-Key` opaque, server-bound to identity + org + action + target + request digest; `If-Match` or explicit `expected_revision` candidate; correlation ID generated/trusted by server.
- No free-form `tenant_id`, `is_verified`, `rights_granted`, `approver_user_id` from browser can force authority.
- All source/evidence refs are resolved under actor+purpose+resource rights, not assumed valid because syntactically UUIDs.

## Critical public request/response examples (illustrative, NOT source Stage6 frozen contract)
```http
POST /api/v1/document-versions/{version_id}/reviews
Idempotency-Key: idem-syn-review-01
If-Match: "provenance-rev-4"
Content-Type: application/json

{"reviewed_fields":[{"field_key":"quantity","candidate_ref":"cand-syn-01","resolution":"CONFIRMED"}],"scope_ref":"LOT-A","expected_review_revision":2}
```
```json
{"review_event_id":"review-syn-01","document_version_id":"dv-syn-inv-1","review_state":"CONFIRMED","revision":3,"current_reliance":"QUALIFIED"}
```
Success above is conditional on **server** qualification. No `is_document_verified` flag.

```http
POST /api/v1/trade-cases/{case_id}/version-scope-links
Idempotency-Key: idem-syn-link-01
```
```json
{"invoice_version_id":"dv-syn-inv-1","packing_version_id":"dv-syn-pl-1","scope":{"shipment_ref":"shipment-syn-1","lot_ref":"LOT-A","line_mappings":[{"invoice_line":"1","packing_line":"1"}]},"expected_review_revisions":{"invoice":3,"packing":2}}
```
The server rechecks maker sets for both versions, reviewer independence, scope qualification, evidence and holds. `VersionScopeLink` is not a comparison result.

## Viewer no-leak projection
One **independent DTO allowlist**, not `ComparisonDetail` with fields removed: e.g.
```json
{"representation":"LIFECYCLE_SUMMARY","comparison":{"execution_state":"COMPLETED","freshness":"STALE"}}
```
No `outcome`, `finding_count`, `supplier`, `invoice`, `amount`, `document_version_id`, evidence URL/locator, derived risk or hidden pagination count. If HOLD/UNKNOWN cannot safely be exposed as lifecycle-only, render neutral restricted/unavailable semantics. The Stage6 original `viewer_lifecycle.schema.json` remains unchanged in `source_stage6_contracts/`.

## Error semantics candidates
- `401`: unauthenticated; `403` or obscure `404` for qualified denial depending on existence-leak policy.
- `400`/`422`: malformed payload; don't expose internal model stack traces.
- `409`: stale expected revision, same key different payload, requalification conflict.
- `412` candidate: If-Match precondition fail; choose 409 vs 412 **once** when framework/contract revision is accepted.
- `423` candidate: qualification held; **not** mandatory HTTP status because can leak resource state; opaque safe 409/403 for unauthorized user.
- `202`: durable extraction request accepted, not completed/approved; status by attempt ID.
- `429` or `503`: bounded capacity/unknown dependency; no blind retry of consequential actions.
Candidate common error body `{ "error": {"code":"REVIEW_REQUIRED","message":"A qualified review is required.","request_id":"req-syn-1"} }`.

## Query patterns
All case/candidate/findings listings must be tenant-scoped and owner-allowlisted with bounded page size; prefer stable cursor `(created_at,id)` over large offsets. Page size limit is OPEN, not invented. No unrestricted `include=evidence`, cross-tenant filtering, arbitrary sort on sensitive fields. Request projection and returned continuation cursors require authorization and must not leak hidden counts.

## API compatibility
Separate `api_contract_version`, `document_version`, `rule_version`, `rights_policy_version`, `ai_pipeline_version`, `catalog_release_version`. Nonbreaking fields may be added only to tolerant clients and explicit allowlists; breaking shape/status semantics requires contract version and consumer tests. No silent redefinition of `MATCHED`, `STALE`, `HELD`, `INCONCLUSIVE`.

## Files to use in Stage12
`registers/OPERATION_TO_ENDPOINT_AND_GUARD.csv`, `proposed_openapi.json`, `source_stage6_contracts/schemas/`, `source_stage6_contracts/examples/`, `registers/ERROR_MAPPING.csv`. Nothing here certifies generated SDK compatibility or deployed endpoints.
