# 10 — Fictional marketplace source, release and browse boundaries

## Current MVP
Browse-only list+detail of **fictional** supplier/product cards. No search engine, messaging, price quotes, order placement, supplier account verification or guaranteed origin. Sourcing workflow must not be prerequisite for Document Agent.

## Data path
AI/Data retains authority over TradeFlowDatasetVersion and TradeFlowObservation with period, geographical codes, dataset fingerprint and permissible transformation evidence. Synthetic generator proposes fictional cards and release manifest. BE-M11 validates rights to publish derivatives and truthful `DEMO` labels, persists qualified immutable release and serves read-only projections. Publication authority and rights approval remain G10-11 open.

## Example release card
`name: Illustrative Delta Exporter`, `supplier_status: FICTIONAL`, `is_demo: true`, `source_claim: SYNTHETIC_SCENARIO`, `product_origin: null`, `origin_state: UNKNOWN`; never infer physical product origin from supplier location; no real stock or price guarantee.

## Safe read design
`GET /api/v1/demo/catalog` and `/items/{id}` only after a permitted release was qualified. Cursor pagination bound to release id and approved fields; reject a mixed release snapshot. If release unavailable, respond `CATALOG_UNAVAILABLE` without substituting unapproved dataset. If catalog item id comes from another unpublished release, no existence disclosure.

## Data-contract boundary
AI/Data may submit a proposal to internal CatalogReleasePort, but cannot publish directly. Backend only publishes after dataset rights, transformation provenance, period, allowed derivative scope and labeled fictional output qualify. Future Search cannot slip in by adding `?q=` unless product scope approval reopens S10-ADR-11.

## Test obligations
Reject unlicensed source, real supplier label, verified supplier claim, unsupported origin, cross-release item, absent version/source, non-public release, mixed-source derivation and disclosure of raw trade-flow records without rights. No default public publication from a mere `is_synthetic=true` flag.
