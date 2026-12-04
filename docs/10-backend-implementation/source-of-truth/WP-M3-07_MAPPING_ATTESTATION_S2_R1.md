# WP-M3-07 S2 mapping attestation draft

**Status** `DRAFT — SEPARATE_FOUNDER_ATTESTATION_PENDING`

**Fixture status** `PROPOSED / NOT_QUALIFIED`

**Proposed accountable issuer** Mohamed Ayman, Founder / Backend Lead, acting within first-party synthetic evidence scope

**Attestation reference** `syn-m307-mapping-attestation-s2-r1`

**Mapping reference and revision** `syn-m307-mapping-b`, revision 1

**Mapping fixture** `wp-m3-07-s2-shipment-line-mapping-v1`

**Raw mapping SHA-256** `a9d4b00686ac7704637b6f9a9b659cfa1b48d0785211ecdc49211586cee3c636`

The proposed assertion assigns one fictional relationship between Invoice line `SYN-INV-LINE-03` and Packing List line `SYN-PL-LINE-03` in shipment `SYN-SHIP-M307-03`, lot `LOT-SYN-A`. The scenario assigns these line labels. The source files provide the structured values at the listed selectors. Shared purchase order, lot, parties and quantities confer no mapping authority.

| Endpoint source | Exact version | Assigned line | Raw SHA-256 |
| --- | --- | --- | --- |
| `IV-03-content` | `dv-syn-iv-03` (version 1) | `SYN-INV-LINE-03` | `b5c551a4074d52f321a4f189c06ee31a6748c999576e98cd288c67ef295f1544` |
| `PV-03-content` | `dv-syn-pv-03` (version 1) | `SYN-PL-LINE-03` | `9c2462c4c73c946321174179a77d9ccdc2bdc983fd6ad25df96d7599f77ab13d` |

Each endpoint binds these exact selectors: `/fields/item_description`, `/fields/quantity`, and `/fields/uom`.

If separately approved, the permitted scope is `WP-M3-07_S2_DISPOSABLE_POSTGRESQL_TEST_ONLY` and the validity window for each controlled disposable run is `[run_epoch - 60 seconds, run_epoch + 900 seconds)`. Missing, conflicting, mismatched, stale, expired, superseded or revoked evidence must fail closed. Any future revocation or supersession requires a separate append-only record. This draft conveys a fictional test relationship only. Issuance, GQ-02 qualification, later engineering execution and operational authority each require their applicable separate decisions.

[Fixture inventory](../../../tests/integration/postgres/wp_m3_07/fixtures/s2/fixture_inventory_s2.json)
