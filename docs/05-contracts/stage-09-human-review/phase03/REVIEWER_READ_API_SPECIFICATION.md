# Phase 03 — reviewer read API specification

**Status: IMPLEMENTED (read-only, synthetic internal slice); PostgreSQL-backed verification NOT_RUN in the authoring environment.** Nothing here is a verification, an approval or a risk acceptance. Real customers, real documents and production use are out of scope (WP-G-03, WP-G-07). No reviewer decision, annotation, clarification, escalation or disposition write exists or is authorized.

Code: `apps/api/src/globiq/capabilities/trade_execution/reviewer_reads/` (`views.py`, `projections.py`, `urls.py`); routing added in `apps/api/src/globiq/config/urls.py`.

> **2026-12-30, VS-001 Backend closure.** By owner decision, routes 4 (version metadata) and 5 (link state) are **closed**: a signed-in caller always gets the neutral `404`, no selector is parsed and no service is called. No approved action names the link read, and the metadata read needs an EP-09 mapping and a storage-path decision first. The internal reads and their guards stay. The error bodies of the shared refusals are those of IC-EP04-071 (section 3). The sections below are corrected where they said otherwise.

## 1. API inventory (checked before implementing)
Existing HTTP routes on the baseline: `auth/*`, `membership/*`, `POST|GET /api/v1/trade-cases`, `GET /api/v1/trade-cases/<id>`, `POST /api/v1/trade-cases/<id>/document-uploads`, `POST /api/v1/document-uploads/<id>/commit`. **No existing route exposed any review, link, comparison, finding or evidence read**, so no endpoint is duplicated. Existing service functions with an accepted authoritative read were reused unchanged:

| Capability proposed in the task | Existing authoritative read | Decision |
|---|---|---|
| 1. trade case's reviewable document inventory | **none** (no list or inventory service; only `cases` detail) | **NOT IMPLEMENTED** (stop condition: no safe projection exists) |
| 2. permitted document-version metadata | `documents/provenance.metadata` (O31 read) | **implemented** |
| 3. field-review state and permitted reviewed values | `documents/review.read` needs an internal revision structure (`Expected`) and attempt/candidate selectors | **NOT IMPLEMENTED** (would expose internal O35/O36 revision structure; needs a contract first) |
| 4. document-link state | `links/services.read` (O22 read, default mapping profile) | **implemented** |
| 5. Backend comparison summaries | `comparison/projection_queries` (O25, O26) | **implemented** (detail and lifecycle summary) |
| 6. immutable finding summaries | `findings/services.get_finding` (O28) | **implemented** |
| 7. review history and audit-safe state | **none** (audit payloads must not be exposed; no safe projection exists) | **NOT IMPLEMENTED** |

## 2. Endpoints actually implemented
All are `GET`. Every other method is refused by the first failing check, in this order, and no service is called in any case: (1) no valid session → `401` (`WWW-Authenticate: Session`); (2) authenticated `POST`/`PUT`/`PATCH`/`DELETE` without a valid CSRF token → `403` (`CSRF Failed`, DRF `SessionAuthentication` via `VerifiedSession`); (3) authenticated request with a valid CSRF token, or a safe method (`HEAD`/`OPTIONS`) → `405` (`http_method_names = ["get"]`). The earlier wording "every non-GET returns 405" was inaccurate for steps 1 and 2 and is corrected here; the route behaviour itself is unchanged. Responses are `application/json` with `Cache-Control: no-store` (`never_cache`), following the existing views.

| # | Route | Existing read | Returns |
|---|---|---|---|
| 1 | `/api/v1/comparison-runs/<run_id>/revisions/<revision>/detail` | O25 `get_comparison_detail` | the detailed comparison for CONTRIBUTOR/REVIEWER recipients |
| 2 | `/api/v1/comparison-runs/<run_id>/revisions/<revision>/lifecycle-summary` | O26 `get_comparison_lifecycle_summary` | execution state and freshness only, for VIEWER recipients |
| 3 | `/api/v1/findings/<finding_id>/revisions/<revision>` | O28 `get_finding` | four fields of an immutable finding |
| 4 | `/api/v1/trade-cases/<case_id>/documents/<document_id>/versions/<version_id>/metadata` | O31 `provenance.metadata` | **closed**: always the neutral `404` |
| 5 | `/api/v1/trade-cases/<case_id>/version-scope-links?invoice_document=&invoice_version=&packing_document=&packing_version=` | O22 `links.read` (default profile) | **closed**: always the neutral `404` |

Selectors are strict: path ids are UUIDs, `revision` is a positive integer within the Backend bound, routes 1-3 accept **no query string**. Routes 4 and 5 refuse before they look at a query. A violation is `400` (`["Invalid review read request."]`) and no service is called. No path, body, header or query value can name a file or a location: the routes accept identifiers only.

## 3. Response schemas (exact; any other field is refused)
Each response passes through an allowlist (`projections.py`). A service result with a missing field, an extra field or an out-of-range value yields `503`, never a partial or widened body.

**1. detail (O25)**
```json
{"representation": "DETAILED_COMPARISON", "comparison_id": "cmp-syn-<run uuid>", "source_versions": ["<uuid>", "<uuid>"],
 "link_confirmation_id": "<uuid>", "scope": {"lot_ref": "<string>"},
 "comparison_outcome": "MATCHED | POTENTIAL_DISCREPANCY", "freshness": "CURRENT", "current_reliance": "UNKNOWN",
 "differences": [{"field": "quantity", "invoice_value": 100, "packing_list_value": 110, "uom": "carton"}]}
```
**2. lifecycle summary (O26):** `{"representation": "LIFECYCLE_SUMMARY", "comparison": {"execution_state": "COMPLETED", "freshness": "CURRENT"}}` — no outcome.
**3. finding (O28):** `{"finding_id": "<uuid>", "revision": 1, "field": "quantity", "disposition": "OPEN"}`.
**4. version metadata (internal read only, not returned by any route):** `{"version_id": "<uuid>", "document_id": "<uuid>", "provenance_revision": <int>, "evidence_availability": "AVAILABLE | UNAVAILABLE", "observed_at": "<ISO-8601>"}`. No bytes, path, digest, locator or storage detail.
**5. link (internal read only, not returned by any route):** `{"reference": "<uuid>", "revision": <int>, "disposition": "QUALIFIED"}`.

Errors (identical across all five routes): `400` invalid selectors · `401` not authenticated (no valid session) · `403` CSRF denial (authenticated unsafe method without a valid CSRF token) · `404` `{"error": {"code": "RESOURCE_NOT_AVAILABLE", "message": "This item is not available."}}` for **every** denial, and for an outage after the item was looked up · `405` method · `503` `{"error": {"code": "AUTHORIZATION_UNAVAILABLE", "message": "Service unavailable."}}` when the authority cannot be read before any lookup · `503` `{"detail": "Review information temporarily unavailable."}` when another dependency (transaction, projection qualification) is unavailable.

## 4. Authorization matrix
The routes add **no** authorization of their own and do not widen any. All of it is enforced by the existing services, which this layer calls with the original Django request and never bypasses. Role/grant requirements below are read from the Backend source.

| Route | Authentication | Organization / case scope | Role | Further gates enforced by the existing service |
|---|---|---|---|---|
| detail | session (`VerifiedSession`) | run looked up within the actor's organization | CONTRIBUTOR or REVIEWER (`POLICY[O25]`) | qualified person, exact run revision, Mapping B S2 link, signed projection grant bound to the actor, session digest and exact versions, reliance/hold clearance, O36 freshness must be `CURRENT` |
| lifecycle summary | session | same | VIEWER only (`POLICY[O26]`) | same grant and freshness gates; fixed two-field output |
| finding | session | run and link qualified against the actor's organization | by the finding authority | independent qualification of the run, a distinct disclosure grant (creation authority cannot be relabelled as disclosure), committed-finding check |
| metadata | session | exact version within the actor's organization and case | CONTRIBUTOR or REVIEWER (`provenance_authority.ROLES`) | exact-version rights, document-read grant, read-committed transaction |
| link | session | pair within the actor's organization | by the existing link read (scope-review membership and independent maker facts) | holds, reliance, committed link receipt |

There is no broad reviewer, admin or "any authenticated user" bypass. A VIEWER cannot read detail, a CONTRIBUTOR/REVIEWER cannot read the summary, an admin has no role here, and a projection grant does not confer original-source access (all asserted by the accepted wp_m3_10 service-level oracles; the new CI cases re-assert them over HTTP but **have not been run**).

## 5. Tenant isolation
* Cross-tenant ids are **never dereferenced by the new layer**: it performs no database read of its own (the view tests run under a no-database test case).
* Wrong organization, wrong case, wrong role, unknown id, wrong revision, stale lineage and a missing grant are all the **same neutral `404`**, byte for byte; the view tests assert one identical body across all causes, and the real services refuse without PostgreSQL.
* **Finding F-1 is resolved in VS-001:** `get_finding` and `qualify_finding_run` now filter by the actor's organization in the first query, so a row of another organization is not dereferenced. See the security results.

## 6. Version, freshness and reliance semantics
* The O25 projection can only be produced for a run whose O36 freshness is **`CURRENT` at read time** (`qualify_projection_run` denies otherwise). A historical `MATCHED` or `POTENTIAL_DISCREPANCY` is therefore returned **only** together with a freshness that was just derived as `CURRENT`.
* A **stale** run is not disclosed through these routes: it is the neutral `404`. Freshness is never fabricated, and the allowlist refuses any value other than `CURRENT` (a test feeds `STALE`, `UNAVAILABLE` and `null` and expects `503`).
* `current_reliance` is always `UNKNOWN`: reliance is not established by any read (live hold authority is uncommissioned). Any other value is refused.
* Historical outcome, current version, freshness and reliance stay four separate facts; the response never collapses them into one status, and never turns a historical outcome into "safe to rely on".
* The summary route carries execution state and freshness only, so a viewer never learns an outcome.

## 7. Privacy and disclosure
No raw audit payload, internal note, hidden reviewer identity, private comment, unqualified evidence locator, storage path, digest or document byte is returned; the allowlists contain none of them. Everything returned is synthetic fixture data under the M3/M4 synthetic scope: **it must not be read as production evidence** (`lot_ref` such as `LOT-SYN-A`, `cmp-syn-…` ids).

## 8. Reads change nothing
A GET creates no audit event, receipt, run, finding or review: the module contains no write, audit or persistence call (asserted by an AST test), and the PostgreSQL cases assert audit, receipt, run and finding counts are identical before and after reads. The existing services log only the fixed operation name for O25/O26.

## 9. Not implemented / blocked (precise)
| Item | Reason | Needs |
|---|---|---|
| Document inventory of a case | no authoritative list read | a contract and an authorization design (new authority) |
| Field-review state | the existing read needs internal revision selectors | a DTO contract that hides them (S09-WP-1 follow-up) |
| Review history / audit-safe state | no safe projection; audit payloads must stay private | policy decision on audit disclosure |
| Advisory display | no persisted advisory exists (S09-WP-4 not authorized) | D-01 and a protected write package |
| Finding disposition, comments, clarification | `WP-G-01` and the extension policies are blocked | policy approval |
| Link read for the S2 (Mapping B) profile | the route uses the service's default profile only; the S2 profile needs an exact pair reference that must not be client-supplied | a decision on how a profile is selected |
