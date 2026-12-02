# WP-M5-07 — O39/O40 browse contract proposal

**Delivery:** `BROWSE_CONTRACT_ONLY_PARTIAL_SLICE`. **Contract:** `PROPOSED / NOT_APPROVED`. All routes, names, DTO fields, status codes and policy choices below are discussion proposals. No release is qualified for disclosure.

The Founder authorized documentation only under A2 v1.2 at `85efc46e377231d3b345220b2e93e84f4f395645` (20/20 baseline checks). WP-M5-05 supplies the publisher crosswalk. WP-M2-04 supplies trusted-context, effect-time and projection patterns. WP-M5-06 supplies disposable PostgreSQL fixture evidence (15 cases) with a fixture-local read guard. The canonical WP's WP-M2-04 and WP-M5-06 dependency edges remain applicable. Actual O38 is still blocked, and L-039 covers only the exact WP-M5-06 fixture scope. [WP packet](../Backend-Implementation-Plan/04_Final_Handoff/task_packets/WP-M5-07.md) · [Crosswalk](WP-M5-05_CONTRACT_RECONCILIATION.md) · [WP-M5-06 main evidence](https://github.com/globiqq/globiq-platform/actions/runs/46815119128/job/143234722956) · [Approval ledger](APPROVAL_LEDGER.md)

## Candidate operations and projections

BE-M11 owns snapshot selection and browse projection. See [Stage 6](../../09-backend-architecture/Backend-Architecture/06_Interactions_and_API_Contracts/docs/07_MARKETPLACE_RELEASE_AND_BROWSE.md) and the [Stage 11 operation cards](../../09-backend-architecture/Backend-Architecture/11_Detailed_Backend_Design/docs/18_OPERATION_CONTRACT_CARDS.md). S4-I23 requires visible fictional labeling and excludes real offer claims. S4-I25 limits the initial surface to browse. Sourcing remains independent of trade cases and Document Agent.

| Operation | Proposed input | Proposed success envelope |
| --- | --- | --- |
| O39 BrowseSyntheticCatalog | Stage 11 candidate `GET /api/v1/demo/catalog`. Optional bounded page size and opaque cursor. | `release_id`, `items` (page of cards), `next_cursor` (nullable). No total or hidden-row counts. |
| O40 GetSyntheticCatalogItem | Stage 11 candidate `GET /api/v1/demo/catalog/items/{item_id}`. Identity resolves within the currently qualified release for the caller. | `release_id`, `item` (one eligible card). A link from a previous release cannot silently resolve to its replacement. |

Propose the same card allowlist for list and detail initially. Detail exposes no extra fields until each addition has a source and disclosure decision.

| Proposed field | Source and condition |
| --- | --- |
| `item_id` | Release-qualified opaque public identity backed by `(release_id, listing.external_id)`. Resolve through a server-owned mapping or authenticated encoding. Supplier, product and association IDs stay internal. The public token conveys no authority. |
| `product_name`, `supplier_name` | Approved canonical product display name and fictional company name. Require same-release listing, product, company, supplier role and eligible association. Use one listing variant per card if approved. |
| `listing_state` | Only the approved fictional states `active` and `out_of_stock`, shown with the demo label and without quantity or fulfillment claims. Exclude inactive and otherwise ineligible variants from both paths before pagination. |
| `demo_label`, `is_synthetic`, `verified_supplier` | Proposed `DEMO — Fictional catalog`, `true` and `false`. Derived from the qualified fictional scope and canonical `not_verified` status. Block inconsistent or misleading records. |
| `supplier_location_country` | Optional only after explicit mapping and display approval. Use qualified country ISO2 from the supplier's market join. Areas, provisional geography and missing ISO remain unqualified. If the approved DTO requires country, exclude cards without qualified country. |
| `goods_origin_country`, `origin_data_status` | If approved for display, return only `null` and `UNKNOWN` for this source. Supplier location and historical exporter geography cannot establish origin. |

The baseline projection excludes internal IDs, contacts, evidence and source references, private metadata, trade observations, prices, quantities, RFQs and offers. At most a separately approved, rights-qualified provenance label may be added later. The trade-derived release cannot reuse the manually authored fixture lineage marker. Stage 6 release and item schemas remain unchanged. Search, ranking, recommendations, chat, outreach, RFQs, quotes, reservations, orders and payments are outside the initial contract.

## Effective read authorization, pagination and errors

1. Resolve the approved audience and purpose on the server. Public and authenticated audiences are undecided. For a future restricted audience, resolve current actor, audience and any applicable tenant from trusted context. Case permission, AdminGrant, a client scope claim, a cache entry or a supplied ID confers no browse authority.
2. In the owning PostgreSQL transaction, synchronize with the O38 release pointer and rights/revocation writers on the controlling records. After acquiring locks, check current audience and scope, publication and display rights, purpose, effective time, expiry, revocation, and release, rights and projection revisions. Read only the qualified immutable snapshot and construct the allowlisted DTO before releasing the lock. Define the read's ordering point inside that transaction. A read ordered after revocation must disclose nothing. On failed or unavailable checks, return no data.
3. Use deterministic keyset order by listing UUID inside the qualified release. Bind an expiring opaque cursor to the current release, projection, publication and rights revisions, audience or trusted scope, and position. Recheck authority and token integrity before using it. Filter eligibility before selecting a page, expose no hidden-row counts, and reject release changes instead of continuing across releases. Propose `Cache-Control: no-store` initially. Any later projection cache may supply bytes only after current qualification and exact revision matching.
4. For an authorized caller, propose `200` with an empty page for a qualified empty release and `503 CATALOG_UNAVAILABLE` when no release is currently qualified, the release is withdrawn or expired, or authority is unavailable. Propose `404 ITEM_NOT_FOUND` for missing, hidden and foreign items with identical safe responses. Use a generic denial for an unauthorized audience before disclosing release or item state. Propose `400 INVALID_CURSOR` for malformed/tampered tokens and a generic `409 RESTART_PAGINATION` for a stale token after qualification, without revealing any alternate release or rights metadata. HTTP mappings remain open in the [decision matrix](WP-M5-07_SHARED_DECISION_MATRIX.md).

Actual O37, O38, O39 and O40 remain unauthorized and unimplemented. L-019 stays `NOT_QUALIFIED / BLOCKED_POLICY`, live O35 remains fail-closed and ADR-11 remains `RECOMMENDED_SCOPE_GATED`. See the [future acceptance plan](WP-M5-07_ACCEPTANCE_TEST_PLAN.md). Human QA is `NOT_PERFORMED` and Aya is unassigned.
