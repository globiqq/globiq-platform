# WP-M5-05 — Synthetic Marketplace contract reconciliation

**Delivery `CATALOG_CONTRACT_ONLY_PARTIAL_SLICE`.** This records Backend's
review of the handoff for planning. Backend compatibility, ingestion
acceptance, publication and deployment remain pending. Human QA is
`NOT_PERFORMED`. No implementation or source-rights decision is made here.

## Pinned handoff and governing sources

| Input | Verified pin |
| --- | --- |
| Backend baseline | `a034ba683b6acb8eb4ddade21e900d33d4bf1b72`, 19/19 baseline checks. WP-M0-04, WP-M2-04 and WP-M2-05 are merged. A2 v1.2 activated through Founder approval and merge of PR #35. |
| AI/Data publisher | `mohamed-metwally46/Data_Project_graduation` at `5e35abf4fab021c9e69042e77abea6404ba43798`. The handoff manifest records source checkout `a016c32e2ea56d3a3c83f95284118258d19a24b4`. The later commit adds the handoff and distributions, with the canonical dataset and contracts unchanged. |
| Machine-readable handoff | SHA-256 `613014ef52c2bd31aea691c544d9dc679c4c70c95e70f38bb8c94345c11b79c6`. The published and embedded manifests matched in Phase A. |
| Marketplace release | `sm06b-c2416a5cf4dae52c21fa01a1645ac5be2e91647a31c7d3f3b1ce6a9b919f21bc`, schema `1.0.0`. The authoritative pointer and immutable release manifest share SHA-256 `6f131cc6295943e70bf81a920f06fa4a7955bf1ea24c5646c82389bf93f35c86`. |
| Trade Intelligence release | `ti-3349f6e0cb6dde75fe7d5323af71463748cad3232bc7bcb476c6ff6dcd8cd41b`, 2024 partial observations. Dataset fingerprint `sha256:4b65676dc1766ebd869df52fef1c3786beffb11fcc838a99eb14a3818e4c136e`. Manifest SHA-256 `f02a382ef38f44740458e845917416c6222dc2c32fdf6d710bf168d3ae0ca3ea`. |

[Backend checks](https://github.com/globiqq/globiq-platform/commit/a034ba683b6acb8eb4ddade21e900d33d4bf1b72/checks) · [Founder A2 approval](https://github.com/globiqq/globiq-platform/pull/35#issuecomment-7269264087) · [Pinned handoff](https://github.com/mohamed-metwally46/Data_Project_graduation/tree/5e35abf4fab021c9e69042e77abea6404ba43798/docs/handoffs/backend/data_generation_v1) · [Publisher commit comparison](https://github.com/mohamed-metwally46/Data_Project_graduation/compare/a016c32e2ea56d3a3c83f95284118258d19a24b4...5e35abf4fab021c9e69042e77abea6404ba43798)

Phase A verified archive bytes, ZIP member counts and member hashes in memory.
The Trade Runtime Git blob was a 134-byte LFS pointer. The full LFS object
and its Parquet and SQLite members were separately retrieved and verified.
Recipient extraction, upstream executable validation and Backend import
remain `NOT_RUN`. The publisher's validation is handoff evidence.

| Distribution | Bytes | Members | SHA-256 |
| --- | ---: | ---: | --- |
| `globiq_backend_handoff_v1.zip` | 6,581,651 | 178 | `15c2caa92f38f23dcc6a9f2ada029bc1dadc54eeda831b706f4f3f347894a9cd` |
| `globiq_backend_trade_runtime_v1.zip` | 161,267,064 | 2 | `368df34e29101a3d2fd5b3de406785b352cc3547a13e18a60d1c276ad600377e` |

[Publisher distribution checksums](https://github.com/mohamed-metwally46/Data_Project_graduation/blob/5e35abf4fab021c9e69042e77abea6404ba43798/docs/handoffs/backend/data_generation_v1/distribution/distribution_checksums.json)

The published release has **279 products, 500 companies, 500 roles, 1,672
eligible associations, 932 listings, 558 RFQs, 835 offers, 92 markets, 2,825
registry entries and 2,825 planning mappings**. Use these published counts in
future release-specific acceptance. The historical 300 profile, 1,000 listing,
600 RFQ and 900 offer targets are planning evidence. Thirteen restricted and
eight unresolved products, 128 historical-only associations and their
excluded code references stay outside the eligible release projection. Each
published company is synthetic and `not_verified`.

[WP packet](../Backend-Implementation-Plan/04_Final_Handoff/task_packets/WP-M5-05.md) · [BE-M11 ownership](../../09-backend-architecture/Backend-Architecture/05_Modules_and_Data_Ownership/registers/STAGE5_MODULE_CATALOG.csv) · [Stage 4 invariants](../../09-backend-architecture/Backend-Architecture/04_Domain_and_Data_Model/registers/STAGE4_INVARIANTS.csv) · [Stage 6 Marketplace contract](../../09-backend-architecture/Backend-Architecture/06_Interactions_and_API_Contracts/docs/07_MARKETPLACE_RELEASE_AND_BROWSE.md) · [Stage 11 operation cards](../../09-backend-architecture/Backend-Architecture/11_Detailed_Backend_Design/docs/18_OPERATION_CONTRACT_CARDS.md) · [Decision status pins](DECISION_STATUS_PINS.csv)

## Stage 6 candidate crosswalk

The canonical release has ten separately identified modules. Stage 6 proposes
a nested `catalog_release.items` browse-card shape and rejects additional
properties. The [field map](WP-M5-05_CANONICAL_FIELD_MAP.md) specifies proposed
private intake paths and field dispositions. The crosswalk here is a
projection design for later review. O38 must qualify the release before
O39/O40 can disclose any card.

| Stage 6 field | Canonical source or proposed derivation | Compatibility |
| --- | --- | --- |
| `catalog_release.catalog_release_id` | Manifest `release_id`. Preserve the complete source identifier beside any internal key. | Compatible |
| `catalog_release.dataset_version` | Keep Marketplace release and Trade Intelligence release/fingerprint as distinct references. The Stage 6 singular string loses this distinction. Define its meaning before projection. | Conditionally derivable |
| `catalog_release.derivation_method_version` | Canonical upstream and schema/configuration lineage have multiple stamps. Require an explicit mapping decision for a single projection revision. | Missing direct field |
| `catalog_release.source_rights_status` | Resolve through Backend rights authority. Canonical `validated`, `is_synthetic` and completeness are data properties. The current flag denies import and L-019 blocks qualification. | Missing qualifying authority |
| `catalog_release.dataset_kind` | Trade context feeds the fictional release. The distinction from manually authored examples is compatible with the candidate kind `TRADE_DERIVED_SYNTHETIC_CANDIDATE`, subject to mapping approval. | Conditionally derivable |
| `catalog_release.is_synthetic`, `catalog_item.is_synthetic` | Manifest and applicable source entity synthetic flags. Require consistent synthetic-only release membership at projection. | Compatible |
| `catalog_release.items` | Join release-bound product, company, supplier role and eligible association. Define card grain and stable identity when multiple listings or variants exist. | Incompatible as direct payload |
| `catalog_item.synthetic_supplier_id`, `synthetic_supplier_name` | `companies.records[*].external_id` and `name`, only through an eligible supplier role and association. | Conditionally derivable |
| `catalog_item.synthetic_product_id`, `product_name` | Product `external_id` and proposed `commercial_specification.display_name`. Source text code stays a distinct key. | Compatible subject to display mapping |
| `catalog_item.supplier_location_country` | Company `market_code` joins numeric `markets.code`. Nullable ISO and provisional or trade-area classifications cannot always fill the required string. Omit the card from any future projection until the location rule qualifies it. | Incompatible for unresolved geography |
| `catalog_item.goods_origin_country`, `origin_data_status` | No verified goods-origin field. Use null and `UNKNOWN` in the candidate projection. Company market and historical exporter market give no goods-origin inference. | Missing source origin |
| `catalog_item.verified_supplier` | Map canonical `verification_status=not_verified` to false. Keep fictional identity visibly labeled. | Compatible |
| `catalog_item.trade_derivation_status` | Preserve lineage internally. The source-derived qualified enum is unavailable under L-019. The manual-fixture enum would misstate this release's provenance. | Incompatible before qualification |
| `catalog_item.public_claim` | Backend-authored, rights-qualified fictional claim would require explicit wording approval. No source claim becomes a customer-facing assurance. | Missing |
| `catalog_item.catalog_release_id` | Use the enclosing immutable Marketplace release identity. Enforce same-release joins. | Compatible |
| Stage 6 prose `source_manifest_ref` | Keep the immutable manifest digest and authoritative URI with the intake evidence. The candidate JSON schema has no member for it. | Missing schema field |
| List/detail envelope | Stage 6 proposes opaque release-bound cursors. The publisher suggests per-entity operations and page-number pagination. Keep proposed RFQ, offer, analytics, search and operational routes out of O39/O40. | Incompatible as existing API |

## Compatibility decisions and owner proposals

| Gap | Technical impact | Proposed decision owner and approval |
| --- | --- | --- |
| Rights and import flags | `backend_importable=false`, `public_deployment=false`, `operational_transactions=false` block the respective uses. L-019 remains `NOT_QUALIFIED / BLOCKED_POLICY`. Technical validation cannot lift either source or Backend restrictions. | Qualified rightsholder and Founder under GQ-02/GQ-15, with publisher disposition of the immutable import flag. |
| Eligibility, card grain and listing states | Include only eligible supplier/role/product joins. The 792 active and 96 out-of-stock listings retain separate fictional states. The 44 inactive listings remain out of discovery. A future card needs a repeatable listing/variant precedence rule and approved display name. | Joint Backend and publisher contract review. Founder approval of visibility and card projection. |
| Markets, origin and public wording | M49 keys can denote areas. Unknown and provisional fields cannot become country or origin assertions. The Stage 6 candidate has a required location and public claim string. | Publisher confirms geography semantics. Founder and qualified authority approve projection and wording. Until then withhold affected fields or cards. |
| UUID and registry namespaces | Cross-release joins, regenerated IDs or using display codes as primary keys could corrupt identity. Source UUID derivation policies and reservations need an agreed cross-release conflict rule. | Publisher owns identifier policy. Backend proposes release-scoped keys and resolves drift with the publisher before code. |
| Units, price basis and scenario boundary | Scale, rounding or unit conflation can change fictional quote meaning. Open RFQs keep null targets and bilateral evidence. Targeted RFQs and offers keep exact directed evidence and non-operational terms. | Publisher confirms lexical scale and exact rules. Backend validates losslessness. Any projection requires separately authorized scope. |
| Historical provenance | Category A identifies observed directional 2024 context. Coverage is partial. Currency/scale, quantity units, HS revision and shipments remain unverified. There is no materialized all-relationships table in the handoff. | Publisher owns the evidence semantics. Qualified rights owner and Founder decide storage and projection separately. |
| Submission authority and API shape | Existing Django identity, BE-M02 and BE-M12 can support a reviewed command. There is no BE-M11 catalog runtime, accepted O37 actor or catalog route. Proposed AI/Data endpoints and page numbers supply no runtime contract. | Founder assigns the internal submitter and audit scope. Joint review freezes mapping and errors. O38 and O39/O40 require their own authorizations. |

The accepted planning safeguards are action-specific rights and derivative
limits under S4-I17/I22, fictional commercial claims under S4-I23, and
separation of trade observations from invented scenario fields under S4-I24.
ADR-11 remains `RECOMMENDED_SCOPE_GATED`.

## Future O37 acceptance design

1. Require a documented submitter identity, current operation-specific rights,
   publisher import disposition and exact release/manifest/schema pins before
   copying records into Backend storage. Refuse absent, stale, unknown or
   revoked authority. Use immutable content and size bounds. Keep evidence
   bytes and technical metadata out of user-facing and operational logs.
2. Qualify paths, full-artifact hashes and schema identities before staging.
   Validate markets first, followed by products, companies, roles,
   associations, listings, RFQs, offers, then registry and mapping reconciliation.
   Reject count, duplicate, same-release reference or semantic failures.
3. Keep private staging separate from operational companies, catalog reads and
   tenant data. Plan uniqueness on release identity plus canonical reference,
   retain authoritative UUIDs, and use release-qualified foreign keys. Stage
   numeric values and lexical representations losslessly. Keep historical
   provenance read-only, linked by exact source release and fingerprint.
4. Serialize submissions by release namespace and bind the BE-M12 intent to
   the trusted actor, operation, rights revision and manifest digest. Recheck
   rights at the guarded commit. Identical retries reconcile to the existing
   committed intake. A conflicting manifest for the same release fails closed.
   A network-uncertain commit requires authoritative reconciliation before retry.
5. Commit a validated private candidate and required audit and receipt in one
   transaction. Any failure rolls the candidate change back. Prior releases
   and receipts remain immutable. No publish pointer, endpoint or visibility
   transition belongs to O37. An O38 publication would require a separate
   rights-qualified operation under WP-M5-06. O39/O40 remain for WP-M5-07.

| Future P0 oracle | Expected evidence | Status |
| --- | --- | --- |
| Exact package, schema and all ten counts | Validate immutable hashes, FK completeness, registries, mapping groups and stable UUIDs in an isolated synthetic workspace. | `NOT_RUN` |
| Malformed or altered inputs | Missing/extra artifact, hash or schema drift, invalid/duplicate UUID or code, broken role/product reference, and inconsistent registry/mapping fail before any committed candidate. | `NOT_RUN` |
| Geographic, rights and commercial negatives | Reject source-to-origin inference, missing or unqualified historical references, false verified-supplier claims, price rounding or unit drift, and conversion of fictional quotes into real offers. | `NOT_RUN` |
| Same-release replay and race | Two connections submit identical bytes and commit once. Different bytes under the same release identifier fail. Unknown commit reconciliation returns the exact prior receipt. | `NOT_RUN` |
| Transaction and isolation failures | Inject late validation, persistence, audit and receipt faults. Observe zero partial rows, preserved previous releases, and zero mutations to real or foreign-tenant records. | `NOT_RUN` |
| Rights revocation and publication gate | Revoke rights before effect and observe denial. Exercise unauthorized O38 and confirm O39/O40 disclose no candidate or stale cached release before qualification. | `NOT_RUN` |

Future PostgreSQL P0 evidence must use the actual approved implementation and
disposable database. Source hash and document checks supply reference evidence.

## Rights and coordination

L-015 covers the original Stage 6 contract examples for their recorded test
scope. L-018 covers the separate Backend document fixtures. Neither extends to
this release. A qualified source-rights decision must pin the original upstream
dataset, rightsholder, lineage, license, permissible transforms, commercial
and derivative uses, geographic limits, attribution, approved storage and
transfer, operations, expiry/revocation, and exact release and artifact
digests. Display and redistribution need separate authorization. The
publisher must explicitly reconcile the immutable import prohibition before
the Founder can authorize any O37 implementation. [Approval ledger](APPROVAL_LEDGER.md)

- **AI/Data lane.** The publisher owns immutable source corrections,
  versioned release and schema manifests, distribution and transfer details,
  and source-rights evidence. A future source correction goes into a separately
  identified publisher revision with a compatibility note.
- **Backend lane.** BE-M11 owns the adapter contract, staged model design,
  identity and transaction rules, fail-closed authorization and acceptance
  oracles. Backend does not change publisher bytes.
- **Shared checkpoint.** Freeze exact schema pins, module/name and field
  mappings, unknown geography and origin handling, identity and registry
  conflict rules, listing eligibility, scenario/Decimal semantics, evidence
  references, and the projection, errors and pagination boundary. Record
  ownership and compensating tests before either repository changes a shared
  contract. A documentation handoff PR grants no intake permission.

No AI/Data engineer or human QA reviewer is assigned here. Aya remains
deferred to the Founder-owned Backend QA handoff. O37 runtime, ingestion,
O38/O39/O40, production rights and full WP acceptance remain pending.
