# 07 — Synthetic Marketplace Release, Import & Browse

## Distinct information levels
1. Upstream TradeFlow dataset/observations belong to AI/Data and require source/period/license and transformation evidence.
2. `SyntheticCatalogRelease` is a bounded, versioned **proposal** submitted to Backend with derivation evidence and explicit fictional identity.
3. Backend must qualify source/derivative/publication rights and validate schema and contamination constraints before publication.
4. FE can Browse list/details only after qualification; this is **not** real supplier verification, price availability or ordering.

## Catalog release contract (`SubmitSyntheticCatalogRelease`)
Inputs: `catalog_release_id`, `dataset_version`, `source_manifest_ref`, `derivation_version`, `source_rights_status`, `is_synthetic=true`, card identities and product associations, distinction between source facts and invented scenario values, missing/origin limitations.
Outputs: quarantine/validated/rejected/published qualification state with evidence and audit. `Publish` requires actual rights authority signoff; records cannot be made public by an AI producer merely uploading JSON.

## Explicit claims
- `supplier_location_country` is not proof of `goods_origin_country`; unknown origin stays null with status UNKNOWN.
- `verified_supplier=false` always for fictional cards; `is_synthetic=true` not sufficient to establish source rights.
- Fictitious prices/capacity/delivery estimates are optional and *must be labeled fictional scenario*, not actual supplier offers.
- Manual synthetic fixture must say `trade_derivation_status=NOT_PERFORMED`; no claim of derived intelligence when no trade-data analysis ran.

## Read-only interfaces
`BrowseSyntheticCatalog` returns release-bound item previews, page cursor (opaque and short-lived when needed), visible synthetic label and rights-qualified safe fields. `GetSyntheticCatalogItem` returns a release-specific detail, preserving `unknown` and provenance limitations. No `search_query`, autocomplete, real supplier outreach, trade case creation as mandatory cross-capability flow, or trust-certified badge.

## Failure and recovery
Reject batch if schema/rights/contamination fail; do not partially publish an invalid qualified release. Backend can retain last *still rights-qualified* immutable demo release, but must not serve it after rights revoke just because cache is warm. Catalog unavailable uses safe unavailable state; do not fabricate cards to fill empty results.
