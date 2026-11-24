# Globiq MVP — Ownership Boundaries + Minimal Interfaces
**Document:** INTEGRATION-01 | All operations and field shapes are **candidate contracts**, not frozen endpoints or architecture decisions.

## Ownership table — source of truth
| Capability/state | Owns final authoritative behavior | Other parties |
|---|---|---|
| User identity, organization access, case/document data, versions, review and link approvals, qualified comparison orchestration, findings/audit | **Founder / Backend** | FE displays; AI proposes; QA verifies; DevOps secures runtime |
| Document reading/OCR/extraction/model evaluation and uncertainty/evidence proposals | **Ragab + AI/Data team** | Backend defines receiving interface, validates and stores results; QA tests |
| Trade-route analysis → reproducible fictional-company/product dataset (with trace/rights metadata) | **Ragab + AI/Data team** | Backend validates/serves; FE browses; QA checks; Samar deploys securely |
| UI, screens, copy, user flows and accessibility | **Mostafa / Frontend/UI** | Backend supplies truth; Aya acceptance tests |
| Test plan, test data/fixtures, bug evidence and actual run reports | **Aya / QA** | All owners fix defects in their areas |
| Local/staging environments, CI/CD, secrets, deployment, monitoring, rollback | **Samar / DevOps** | Backend/AI own app runtime config and health requirements; QA exercises |

**Boundary rules**
- FE talks to **Backend**, not directly to protected AI endpoints, databases, production object stores or external providers.
- AI/Data returns **proposals and evidence**; does NOT independently set `approved`, `matched`, `verified`, payment/customs compliance, customer publication rights or change protected case state.
- Backend does not dictate Ragab's model topology/team staffing; Ragab does not dictate Backend persistence/auth or UI behavior. Agree only on payload contract and error semantics.
- Aya is accountable for test execution/report, **not** sole owner of all code defects. Samar owns deployability, **not** financial/commercial correctness or tenant policy specification.

## Interface A — Frontend ↔ Backend (business operations, not literal URL commitments)
`open/list case`, `upload document version`, `get processing status`, `get candidate fields/evidence`, `propose/approve correction`, `confirm document link`, `request eligible comparison`, `get comparison/findings`, `close finding with reason`, `upload v2 and explicit re-check`; catalog: `list items`, `get item details` ONLY.

Required guarantees:
- Auth/org/resource/action checks server-side; no trusting client-supplied tenant or role claims.
- Every review/link/comparison refers to exact document version IDs.
- `processing_status`, `field_state`, `review_state`, `comparison_outcome`, `freshness`, `finding_disposition` remain separate values.
- Stable UI-safe error `{code, message, request_id?}` without leaking private resources.
- Catalog records expose `is_synthetic`, `source_kind`, optional `dataset_version`, `supplier_location_country`, `goods_origin_country` (unknown if not proven) and provenance. **No query/search endpoint for MVP.**

## Interface B — Backend ↔ AI/Data (capability boundary)
**Document analysis request (illustrative)**:
```json
{"request_id":"req-demo-01","document_version_id":"dv-inv-1","document_type":"COMMERCIAL_INVOICE","requested_fields":["invoice_number","quantity","uom"],"content_access":"SCOPED_BACKEND_CONTROLLED","purpose":"DOCUMENT_EXTRACTION","rights_checked_by_backend":true}
```
**Response**:
```json
{"request_id":"req-demo-01","document_version_id":"dv-inv-1","processing_status":"COMPLETED","pipeline_version":"candidate-1","fields":[{"key":"quantity","value_state":"PRESENT","raw_value":"100 cartons","normalized_value":100,"uom":"carton","evidence":{"status":"AVAILABLE","page":1,"snippet":"Quantity: 100 cartons"}},{"key":"invoice_number","value_state":"AMBIGUOUS","raw_value":null,"normalized_value":null,"evidence":{"status":"UNAVAILABLE","reason":"cannot_locate_reliable_source"}}]}
```
**Important:** this example represents an *interface expectation only*, not a claim the given source document was OCR-processed. Ragab can design any suitable internals. The Backend must not accept fabricated OCR evidence or treat `COMPLETED` as approved.

**Matching assistance (optional):** Ragab may propose candidate version/line/lot links with evidence. Backend requires authorized Reviewer confirmation before comparison. If suggestion isn't usable, documented manual linking remains functional.

**Comparison ownership:** Backend owns eligibility, approved rule version and final persisted outcome. Ragab may supply extracted inputs or candidate insights, but does not autonomously certify L/C, customs, payment or real shipment conformity. Define first minimal deterministic scoped quantity rule as **demo-only** until qualified.

## Interface C — AI/Data → Backend → Frontend (Marketplace Data)
Ragab exports a **versioned, licensed-source-derived synthetic catalog artifact**, e.g. JSON/CSV (format chosen together), with these conceptual fields:
- `synthetic_supplier_id`, `synthetic_supplier_name`, `synthetic_product_id`, `product_name` / `product_code` (only when supported), `listing_description?`;
- `supplier_location_country?`, `destination_market?`, `goods_origin_country?` (do not derive real origin from company location), `is_synthetic=true`, `verified_supplier=false`;
- `trade_source_id`, `source_period?`, `derivation_method_version`, `catalog_dataset_version`, `source_rights_status` and `data_limitations`;
- Offer-specific `price`, `capacity`, `delivery_time` are **optional fictitious scenario values only**, not source-verified prices or availability; label clearly if included.

Backend validates schema and allowed rights before serving records. FE shows a browse grid + detail view with visible `Demo / Synthetic` labels, not a Search box. Sample-shaped records in `examples/CONTRACT_SHAPES.synthetic.json` are **manual test templates, not source-derived output**.

## Minimal errors/negative cases shared by ALL roles
`UNAUTHORIZED`, `RESOURCE_NOT_FOUND`, `VERSION_CONFLICT`, `REVIEW_REQUIRED`, `LINK_NOT_CONFIRMED`, `RULE_NOT_QUALIFIED`, `INSUFFICIENT_EVIDENCE`, `SOURCE_NOT_PERMITTED`, `EXTRACTION_FAILED`, `CATALOG_UNAVAILABLE`. These labels are candidate semantics; physical HTTP codes and exact enums TBD with Backend.

## Guardrail: hold shared decisions small
No need to choose message broker, queue framework, database schema, ML model, OCR provider, cloud or CI implementation now. If existing code has a sensible option, use it. Only changes that alter an observable business promise, a privacy/security boundary, data rights or another team's contract need explicit cross-role coordination.
