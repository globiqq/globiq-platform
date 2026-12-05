# WP-M4-02 explicit-recheck mapping attestation draft

**Status** `DRAFT — SEPARATE_FOUNDER_ATTESTATION_PENDING`

**Fixture status** `PROPOSED / NOT_QUALIFIED`

**Proposed accountable issuer** Mohamed Ayman, Founder / Backend Lead, acting within first-party synthetic evidence scope

**Attestation reference** `syn-m402-mapping-attestation-r1`

**Qualification package reference** `syn-m402-recheck-package-r1`

**Mapping reference and revision** `syn-m402-mapping-r1`, revision 1

**Mapping fixture** `wp-m4-02-shipment-line-mapping-v1`

**Raw mapping SHA-256** `0dc06c0f03a427eec084338330dc025f7474cb82f318f17852d2d4b93d778dc1`

**Pair profiles** `syn-m402-original-r1` (IV-01/PV-01; permits O22, LINK_READ, O23) and `syn-m402-recheck-r1` (IV-02/PV-01; permits O22, LINK_READ, O24)

The proposed assertion assigns fictional line relationships in shipment `SYN-SHIP-M402-01`, lot `LOT-SYN-A`. The scenario assigns these line labels. The source files provide the structured values at the listed selectors. Shared purchase order, lot, parties and quantities confer no mapping authority.

| Endpoint source | Exact version | Assigned line | Raw SHA-256 |
| --- | --- | --- | --- |
| `IV-01-content` | `dv-syn-iv-01` (version 1) | `SYN-INV-LINE-M402-01` | `1302f028f0fca6467d082422ae2e7e13f390b2227548bc1017059da438e87b26` |
| `IV-02-content` | `dv-syn-iv-02` (version 2) | `SYN-INV-LINE-M402-02` | `ed36d27597a2413a7548333059bec2b68e958ee9860c0e087d9435e4e5d1f963` |
| `PV-01-content` | `dv-syn-pv-01` (version 1) | `SYN-PL-LINE-M402-01` | `f40e5d173f197f84f920a21594bd2815756b2a6229561cde8cb9fefb7538f6da` |

Each endpoint binds these exact selectors: `/fields/item_description`, `/fields/quantity`, and `/fields/uom`.

`dv-syn-iv-02` is the approved successor of `dv-syn-iv-01` only, as recorded for WP-M4-01. `dv-syn-pv-01` is unchanged and is reviewed once under this package; that single exact-version coverage supports both pair profiles because both share this package's mapping, attestation and evidence digests and mapping revision. No Mapping A or Mapping B record, attestation, coverage or fixture byte is reused, reinterpreted, replaced or converted by this draft.

This draft asserts no comparison outcome. The newly evaluated result of any explicit recheck is produced only by the pinned demo rule from the exact approved bytes above.

If separately approved, the permitted scope is `WP-M4-02_DISPOSABLE_POSTGRESQL_TEST_ONLY` and the validity window for each controlled disposable run is `[run_epoch - 60 seconds, run_epoch + 900 seconds)`. Missing, conflicting, mismatched, stale, expired, superseded or revoked evidence must fail closed. Any future revocation or supersession requires a separate append-only record. This draft conveys a fictional test relationship only. Issuance, GQ-02 qualification, later engineering execution and operational authority each require their applicable separate decisions.

[Fixture inventory](../../../tests/integration/postgres/wp_m4_02/fixture_inventory.json)
