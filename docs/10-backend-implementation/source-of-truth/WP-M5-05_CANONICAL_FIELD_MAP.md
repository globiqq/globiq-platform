# WP-M5-05 - Canonical Marketplace field map

Proposed mappings for BE-M11 private intake design. No schema, code, data,
rights or projection is approved here. Read with the
[contract reconciliation](WP-M5-05_CONTRACT_RECONCILIATION.md).

The map covers all 262 record field paths in the pinned data dictionary and
the ten module envelopes. Requiredness and nullability are independent.

Paths are relative to the module JSON file in the pinned release. A further
field below an optional or nullable parent is required only when the parent
is an object or array in the selected variant. JSON Schema defines the shape.
The module rules add same-release joins, cross-field semantics and published
counts. The canonical contracts and dictionary remain the publisher's sources.

- **Internal** means a proposed mapping for qualified private staging only.
- **Conditional** marks an input to a future Stage 6 projection after explicit approval.
- **Excluded** means the proposed Backend mapping omits the field. It still
  contributes to artifact hashing and source-schema validation.

Names on the right describe logical staging targets. Nested attributes keep
their hierarchy. UUID v5 and display/source codes retain their exact source
representations. Use integers for M49 and text for product codes. Use
lossless Decimal arithmetic plus original decimal strings for quantity and
pricing values. Prices and totals use two decimals and quote amounts retain
currency, basis quantity and basis unit. Variable quantities and basis
follow product precision. Apply the publisher's half-up USD final rounding
only when validating a supplied fictional quote total. No inferred conversions,
stock updates or executable offers are proposed.

## Source schema pins

| Pinned schema | SHA-256 |
| --- | --- |
| [marketplace_release_artifacts.v1.schema.json](https://github.com/mohamed-metwally46/Data_Project_graduation/blob/5e35abf4fab021c9e69042e77abea6404ba43798/schemas/marketplace_release_artifacts.v1.schema.json) | `b4a25992f47f516564413361c070559e9e3efa2a6ceaa1f65339e808643aa6c8` |
| [company_stage.proposed.schema.json](https://github.com/mohamed-metwally46/Data_Project_graduation/blob/5e35abf4fab021c9e69042e77abea6404ba43798/schemas/company_stage.proposed.schema.json) | `f37213461ede31e9ab233a2727716706173afdb5e2d61f679b08feaa79406417` |
| [listing_stage.execution.v1.2.schema.json](https://github.com/mohamed-metwally46/Data_Project_graduation/blob/5e35abf4fab021c9e69042e77abea6404ba43798/schemas/listing_stage.execution.v1.2.schema.json) | `0ab0a19f24799f3ddf1adf3af7542bd2361ef0a67810fd25ac4577f264f6330a` |
| [rfq_offer_stage.execution.v1.schema.json](https://github.com/mohamed-metwally46/Data_Project_graduation/blob/5e35abf4fab021c9e69042e77abea6404ba43798/schemas/rfq_offer_stage.execution.v1.schema.json) | `d0337ea67bdfc5b784f6089b63431254c5294dffbfb5f928f4e0222bc21381e5` |
| [rfq.execution.v1.schema.json](https://github.com/mohamed-metwally46/Data_Project_graduation/blob/5e35abf4fab021c9e69042e77abea6404ba43798/schemas/rfq.execution.v1.schema.json) | `d7147cdbb13746b91d5623cab50293ee1b782fcbb86b0a914c1db79783390c62` |
| [offer.execution.v1.schema.json](https://github.com/mohamed-metwally46/Data_Project_graduation/blob/5e35abf4fab021c9e69042e77abea6404ba43798/schemas/offer.execution.v1.schema.json) | `7c5d45bfc5ebcd1df6cc97bae674afa2ff7450df32dbe721e5cbfb71e8b3decf` |

[Canonical data dictionary](https://github.com/mohamed-metwally46/Data_Project_graduation/blob/5e35abf4fab021c9e69042e77abea6404ba43798/docs/handoffs/backend/data_generation_v1/05_DATA_DICTIONARY.md) / [Entity relationships](https://github.com/mohamed-metwally46/Data_Project_graduation/blob/5e35abf4fab021c9e69042e77abea6404ba43798/docs/handoffs/backend/data_generation_v1/04_ENTITY_RELATIONSHIPS.md) / [Artifact index](https://github.com/mohamed-metwally46/Data_Project_graduation/blob/5e35abf4fab021c9e69042e77abea6404ba43798/docs/handoffs/backend/data_generation_v1/13_RELEASE_ARTIFACT_INDEX.md)

## markets

Source `markets.json`, 92 published rows, SHA-256 `0eb9de98bfa6e3d7348c33a503a3b959cf3e705113b934058489377bdece235c`.

Use numeric code as the release-qualified market key. Keep ISO codes nullable, classification and review status. An area or provisional market cannot fill Stage 6's required country field without an approved rule.

| Canonical JSON path | JSON type | Required | Nullable | Proposed Backend target | Disposition | Schema constraints and notes |
| --- | --- | --- | --- | --- | --- | --- |
| `$.schema_version` | string | yes | no | `release_input.schema_version` | Internal | `const="1.0.0"` |
| `$.population_id` | string | yes | no | `release_input.population_id` | Internal | `const="globiq-marketplace-baseline-001"` |
| `$.fixture_only` | boolean | yes | no | `release_input.fixture_only` | Internal | Published manifest requires false |
| `$.artifact` | string | yes | no | `release_input.artifact` | Internal | `const="markets"` |
| `$.records` | array | yes | no | `demo_market` | Internal | Items object, Published rows 92 |
| `$.records[*].code` | integer | yes | no | `demo_market.code` | Internal | `minimum=1` |
| `$.records[*].name` | string | yes | no | `demo_market.name` | Conditional | `minLength=1` |
| `$.records[*].iso2` | string / null | yes | yes | `demo_market.iso2` | Conditional | `pattern="^[A-Z]{2}$"` |
| `$.records[*].iso3` | string / null | yes | yes | `demo_market.iso3` | Internal | `pattern="^[A-Z]{3}$"` |
| `$.records[*].market_code` | integer / null | yes | yes | `demo_market.market_code` | Internal | `minimum=1` |
| `$.records[*].classification` | string | yes | no | `demo_market.classification` | Internal | `minLength=1` |
| `$.records[*].region` | string / null | yes | yes | `demo_market.region` | Internal | `minLength=1` |
| `$.records[*].supplier_eligible` | boolean | yes | no | `demo_market.supplier_eligible` | Internal | Refer to module rules |
| `$.records[*].importer_eligible` | boolean | yes | no | `demo_market.importer_eligible` | Internal | Refer to module rules |
| `$.records[*].reason` | string | yes | no | `demo_market.reason` | Internal | `minLength=1` |
| `$.records[*].mapping_provenance` | string | yes | no | `demo_market.mapping_provenance` | Internal | `minLength=1` |
| `$.records[*].review_status` | string | yes | no | `demo_market.review_status` | Internal | `minLength=1` |

## products

Source `products.json`, 279 published rows, SHA-256 `daf2775f6f30999ed71048cae83cff14b17a7ffe4e004e937ca677f56950a554`.

Use canonical UUID and a separate unique text source_product_code per release. Join associations by source code and listings, RFQs and offers by UUID. Retain classification context and specification revision, physical form, allowed units and exclusions.

| Canonical JSON path | JSON type | Required | Nullable | Proposed Backend target | Disposition | Schema constraints and notes |
| --- | --- | --- | --- | --- | --- | --- |
| `$.schema_version` | string | yes | no | `release_input.schema_version` | Internal | `const="1.0.0"` |
| `$.population_id` | string | yes | no | `release_input.population_id` | Internal | `const="globiq-marketplace-baseline-001"` |
| `$.fixture_only` | boolean | yes | no | `release_input.fixture_only` | Internal | Published manifest requires false |
| `$.artifact` | string | yes | no | `release_input.artifact` | Internal | `const="products"` |
| `$.records` | array | yes | no | `demo_product` | Internal | `minItems=1`, Items object, Published rows 279 |
| `$.records[*].external_id` | string | yes | no | `demo_product.external_id` | Conditional | `pattern="^[a-f0-9]{8}-[a-f0-9]{4}-5[a-f0-9]{3}-[89ab][a-f0-9]{3}-[a-f0-9]{12}$"`, `minLength=1` |
| `$.records[*].source_product_code` | string | yes | no | `demo_product.source_product_code` | Internal | `pattern="^([0-9]{6}\|9999AA)$"`, `minLength=1` |
| `$.records[*].classification_context` | string | yes | no | `demo_product.classification_context` | Internal | `minLength=1` |
| `$.records[*].is_synthetic` | boolean | yes | no | `demo_product.is_synthetic` | Conditional | `const=true` |
| `$.records[*].specification_key` | string | yes | no | `demo_product.specification_key` | Internal | `minLength=1` |
| `$.records[*].physical_form` | string | yes | no | `demo_product.physical_form` | Internal | `enum=["area_material","bulk_net_mass","length_material","liquid","retail_pack","saleable_pair","solid_volume","standalone_device","standalone_item","tool_assortment"]` |
| `$.records[*].suitability` | string | yes | no | `demo_product.suitability` | Internal | `const="marketplace_allowed"` |
| `$.records[*].unit` | string | yes | no | `demo_product.unit` | Internal | `pattern="^[A-Z][A-Z0-9]{0,8}$"` |
| `$.records[*].reference_description` | string | yes | no | `demo_product.reference_description` | Internal | `minLength=1` |
| `$.records[*].commercial_specification` | object | yes | no | `demo_product.commercial_specification` | Internal | Closed object |
| `$.records[*].commercial_specification.specification_key` | string | yes | no | `demo_product.commercial_specification.specification_key` | Internal | `minLength=1` |
| `$.records[*].commercial_specification.specification_version` | string | yes | no | `demo_product.commercial_specification.specification_version` | Internal | `const="1.0.0"` |
| `$.records[*].commercial_specification.display_name` | string | yes | no | `demo_product.commercial_specification.display_name` | Conditional | `minLength=1` |
| `$.records[*].commercial_specification.physical_form` | string | yes | no | `demo_product.commercial_specification.physical_form` | Internal | `enum=["area_material","bulk_net_mass","length_material","liquid","retail_pack","saleable_pair","solid_volume","standalone_device","standalone_item","tool_assortment"]` |
| `$.records[*].commercial_specification.saleable_unit_definition` | string | yes | no | `demo_product.commercial_specification.saleable_unit_definition` | Internal | `minLength=1` |
| `$.records[*].commercial_specification.canonical_uom` | string | yes | no | `demo_product.commercial_specification.canonical_uom` | Internal | `pattern="^[A-Z][A-Z0-9]{0,8}$"` |
| `$.records[*].commercial_specification.allowed_uoms` | array | yes | no | `demo_product.commercial_specification.allowed_uoms` | Internal | `minItems=1`, `uniqueItems=true`, Items string, `pattern="^[A-Z][A-Z0-9]{0,8}$"` |
| `$.records[*].commercial_specification.excluded_forms` | array | yes | no | `demo_product.commercial_specification.excluded_forms` | Internal | `minItems=0`, Items string, `minLength=1` |
| `$.records[*].commercial_specification.measurement_assumptions` | array | yes | no | `demo_product.commercial_specification.measurement_assumptions` | Internal | `minItems=1`, Items string, `minLength=1` |
| `$.records[*].commercial_specification.is_synthetic` | boolean | yes | no | `demo_product.commercial_specification.is_synthetic` | Internal | `const=true` |
| `$.records[*].provenance` | object | yes | no | `demo_product.provenance` | Internal | Closed object |
| `$.records[*].provenance.source_release` | string | yes | no | `demo_product.provenance.source_release` | Internal | `minLength=1` |
| `$.records[*].provenance.structural_plan_id` | string | yes | no | `demo_product.provenance.structural_plan_id` | Internal | `minLength=1` |
| `$.records[*].provenance.company_stage_id` | string | yes | no | `demo_product.provenance.company_stage_id` | Internal | `minLength=1` |
| `$.records[*].provenance.commercial_plan_id` | string | yes | no | `demo_product.provenance.commercial_plan_id` | Internal | `minLength=1` |
| `$.records[*].provenance.configuration_fingerprint` | string | yes | no | `demo_product.provenance.configuration_fingerprint` | Internal | `pattern="^sha256:[a-f0-9]{64}$"`, `minLength=1` |
| `$.records[*].provenance.configuration_version` | string | yes | no | `demo_product.provenance.configuration_version` | Internal | `const="1.0.0"` |

## companies

Source `companies.json`, 500 published rows, SHA-256 `4316465afda73a74456d27d5be4d10e1c211e1dd69d88a9680a93675bc815e17`.

Use stable UUID and separately reserved display code. Join market_code to markets.code. Require fictional company identity and verification_status not_verified. Keep operational organizations and accounts outside this namespace.

| Canonical JSON path | JSON type | Required | Nullable | Proposed Backend target | Disposition | Schema constraints and notes |
| --- | --- | --- | --- | --- | --- | --- |
| `$.schema_version` | string | yes | no | `release_input.schema_version` | Internal | `const="1.0.0"` |
| `$.population_id` | string | yes | no | `release_input.population_id` | Internal | `const="globiq-marketplace-baseline-001"` |
| `$.fixture_only` | boolean | yes | no | `release_input.fixture_only` | Internal | Published manifest requires false |
| `$.artifact` | string | yes | no | `release_input.artifact` | Internal | `const="companies"` |
| `$.records` | array | yes | no | `demo_company` | Internal | `minItems=1`, Items object, Published rows 500 |
| `$.records[*].external_id` | string | yes | no | `demo_company.external_id` | Conditional | `pattern="^[0-9a-f]{8}-[0-9a-f]{4}-5[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$"` |
| `$.records[*].display_code` | string | yes | no | `demo_company.display_code` | Internal | `pattern="^CMP-[0-9]{6}$"` |
| `$.records[*].brand` | string | yes | no | `demo_company.brand` | Internal | `pattern="^[A-Za-z]{4,24}$"` |
| `$.records[*].name` | string | yes | no | `demo_company.name` | Conditional | `minLength=1`, `maxLength=100` |
| `$.records[*].description` | string | yes | no | `demo_company.description` | Internal | `minLength=1`, `maxLength=400` |
| `$.records[*].portfolio_focus` | string | yes | no | `demo_company.portfolio_focus` | Internal | `minLength=1`, `maxLength=400` |
| `$.records[*].business_type` | string | yes | no | `demo_company.business_type` | Internal | `enum=["trading_company","wholesale_distributor","export_trading_company","import_distribution_company","procurement_sourcing_company","diversified_trading_company"]` |
| `$.records[*].market_code` | integer | yes | no | `demo_company.market_code` | Conditional | `minimum=1` |
| `$.records[*].email` | string | yes | no | None | Excluded | `pattern="^sales@cmp-[0-9]{6}\\.example$"` |
| `$.records[*].website` | string / null | yes | yes | None | Excluded | `pattern="^https://cmp-[0-9]{6}\\.example$"` |
| `$.records[*].phone` | null | yes | yes | None | Excluded | Refer to module rules |
| `$.records[*].street_address` | null | yes | yes | None | Excluded | Refer to module rules |
| `$.records[*].tax_identifier` | null | yes | yes | None | Excluded | Refer to module rules |
| `$.records[*].registration_number` | null | yes | yes | None | Excluded | Refer to module rules |
| `$.records[*].verification_status` | string | yes | no | `demo_company.verification_status` | Conditional | `const="not_verified"` |
| `$.records[*].is_synthetic` | boolean | yes | no | `demo_company.is_synthetic` | Conditional | `const=true` |
| `$.records[*].industry_group` | string | yes | no | `demo_company.industry_group` | Internal | `enum=["agriculture_and_food","textiles_and_apparel","diversified_trading","general_trading"]` |
| `$.records[*].visual_identity` | object | yes | no | None | Excluded | Closed object |
| `$.records[*].visual_identity.type` | string | yes | no | None | Excluded | `const="monogram"` |
| `$.records[*].visual_identity.initials` | string | yes | no | None | Excluded | `pattern="^[A-Z]{2}$"` |
| `$.records[*].visual_identity.palette_key` | string | yes | no | None | Excluded | `enum=["forest_green","ocean_blue","slate","warm_amber","plum"]` |
| `$.records[*].population_id` | string | yes | no | `demo_company.population_id` | Internal | `pattern="^(?:fixture-[a-z0-9-]+\|globiq-marketplace-baseline-001)$"` |
| `$.records[*].profile_language` | string | yes | no | `demo_company.profile_language` | Internal | `pattern="^[a-z]{2,3}(?:-[A-Za-z0-9]{2,8})*$"` |
| `$.records[*].provenance` | object | yes | no | `demo_company.provenance` | Internal | Closed object |
| `$.records[*].provenance.allocation_plan_id` | string | yes | no | `demo_company.provenance.allocation_plan_id` | Internal | `pattern="^(?:fixture-[a-z0-9-]+\|sm02-[a-f0-9]{64})$"` |
| `$.records[*].provenance.release_id` | string | yes | no | `demo_company.provenance.release_id` | Internal | `pattern="^(?:fixture-[a-z0-9-]+\|ti-[a-f0-9]{64})$"` |
| `$.records[*].provenance.dataset_fingerprint` | string | yes | no | `demo_company.provenance.dataset_fingerprint` | Internal | `pattern="^sha256:[a-f0-9]{64}$"` |
| `$.records[*].provenance.year` | integer | yes | no | `demo_company.provenance.year` | Internal | `minimum=1` |

## company_roles

Source `company_roles.json`, 500 published rows, SHA-256 `cf447c4aaca4b33ede101c8aad9146c9d1383ba5675476a35b3e01aebe401c8a`.

A role resolves to exactly one company in the release. Validate the published one-role-per-company population and source role eligibility. Supplier and importer roles create no Backend authority.

| Canonical JSON path | JSON type | Required | Nullable | Proposed Backend target | Disposition | Schema constraints and notes |
| --- | --- | --- | --- | --- | --- | --- |
| `$.schema_version` | string | yes | no | `release_input.schema_version` | Internal | `const="1.0.0"` |
| `$.population_id` | string | yes | no | `release_input.population_id` | Internal | `const="globiq-marketplace-baseline-001"` |
| `$.fixture_only` | boolean | yes | no | `release_input.fixture_only` | Internal | Published manifest requires false |
| `$.artifact` | string | yes | no | `release_input.artifact` | Internal | `const="company_roles"` |
| `$.records` | array | yes | no | `demo_company_role` | Internal | Items object, Published rows 500 |
| `$.records[*].external_id` | string | yes | no | `demo_company_role.external_id` | Internal | `pattern="^[0-9a-f]{8}-[0-9a-f]{4}-5[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$"` |
| `$.records[*].company_external_id` | string | yes | no | `demo_company_role.company_external_id` | Internal | `pattern="^[0-9a-f]{8}-[0-9a-f]{4}-5[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$"` |
| `$.records[*].role` | string | yes | no | `demo_company_role.role` | Internal | `enum=["supplier","importer"]` |

## company_products

Source `company_products.json`, 1,672 published rows, SHA-256 `cc6932b81ff7eed9968c9a0f1ff665f570051e35a9089d746a52e1fe29bebe05`.

Require role and company UUIDs to agree. Join source_product_code as text and source_market_code as M49. Enforce unique role/product association per release and retain only the eligible portfolio. Historical-only associations are provenance.

| Canonical JSON path | JSON type | Required | Nullable | Proposed Backend target | Disposition | Schema constraints and notes |
| --- | --- | --- | --- | --- | --- | --- |
| `$.schema_version` | string | yes | no | `release_input.schema_version` | Internal | `const="1.0.0"` |
| `$.population_id` | string | yes | no | `release_input.population_id` | Internal | `const="globiq-marketplace-baseline-001"` |
| `$.fixture_only` | boolean | yes | no | `release_input.fixture_only` | Internal | Published manifest requires false |
| `$.artifact` | string | yes | no | `release_input.artifact` | Internal | `const="company_products"` |
| `$.records` | array | yes | no | `demo_company_product` | Internal | Items object, Published rows 1672 |
| `$.records[*].external_id` | string | yes | no | `demo_company_product.external_id` | Internal | `pattern="^[0-9a-f]{8}-[0-9a-f]{4}-5[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$"` |
| `$.records[*].company_external_id` | string | yes | no | `demo_company_product.company_external_id` | Internal | `pattern="^[0-9a-f]{8}-[0-9a-f]{4}-5[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$"` |
| `$.records[*].role_external_id` | string | yes | no | `demo_company_product.role_external_id` | Internal | `pattern="^[0-9a-f]{8}-[0-9a-f]{4}-5[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$"` |
| `$.records[*].source_product_code` | string | yes | no | `demo_company_product.source_product_code` | Internal | `pattern="^(?:[0-9]{6}\|9999AA)$"` |
| `$.records[*].source_market_code` | integer | yes | no | `demo_company_product.source_market_code` | Internal | `minimum=1` |
| `$.records[*].observed_role` | string | yes | no | `demo_company_product.observed_role` | Internal | `enum=["exporter","importer"]` |
| `$.records[*].release_id` | string | yes | no | `demo_company_product.release_id` | Internal | `pattern="^(?:fixture-[a-z0-9-]+\|ti-[a-f0-9]{64})$"` |
| `$.records[*].dataset_fingerprint` | string | yes | no | `demo_company_product.dataset_fingerprint` | Internal | `pattern="^sha256:[0-9a-f]{64}$"` |
| `$.records[*].year` | integer | yes | no | `demo_company_product.year` | Internal | `minimum=1` |

## listings

Source `listings.json`, 932 published rows, SHA-256 `71a98a1c8e47e809f755a0d5d7e10d7408b4a3a5efaeb19ce3e20ad153780035`.

Bind supplier, role, eligible association, product and market in the same release. Preserve variant and logical key. Keep active, out-of-stock and inactive distinct. Inactive is excluded from discovery. All stock and commercial terms are fictional.

| Canonical JSON path | JSON type | Required | Nullable | Proposed Backend target | Disposition | Schema constraints and notes |
| --- | --- | --- | --- | --- | --- | --- |
| `$.schema_version` | string | yes | no | `release_input.schema_version` | Internal | `const="1.0.0"` |
| `$.population_id` | string | yes | no | `release_input.population_id` | Internal | `const="globiq-marketplace-baseline-001"` |
| `$.fixture_only` | boolean | yes | no | `release_input.fixture_only` | Internal | Published manifest requires false |
| `$.artifact` | string | yes | no | `release_input.artifact` | Internal | `const="listings"` |
| `$.records` | array | yes | no | `demo_listing` | Internal | `minItems=1`, Items object, Published rows 932 |
| `$.records[*].external_id` | string | yes | no | `demo_listing.external_id` | Internal | `pattern="^[a-f0-9]{8}-[a-f0-9]{4}-5[a-f0-9]{3}-[89ab][a-f0-9]{3}-[a-f0-9]{12}$"`, `minLength=1` |
| `$.records[*].supplier_external_id` | string | yes | no | `demo_listing.supplier_external_id` | Internal | `pattern="^[a-f0-9]{8}-[a-f0-9]{4}-5[a-f0-9]{3}-[89ab][a-f0-9]{3}-[a-f0-9]{12}$"`, `minLength=1` |
| `$.records[*].product_external_id` | string | yes | no | `demo_listing.product_external_id` | Internal | `pattern="^[a-f0-9]{8}-[a-f0-9]{4}-5[a-f0-9]{3}-[89ab][a-f0-9]{3}-[a-f0-9]{12}$"`, `minLength=1` |
| `$.records[*].variant` | string | yes | no | `demo_listing.variant` | Internal | `const="default"` |
| `$.records[*].logical_key` | array | yes | no | `demo_listing.logical_key` | Internal | `minItems=3`, `maxItems=3`, Items string, `minLength=1` |
| `$.records[*].display_code` | string | yes | no | `demo_listing.display_code` | Internal | `pattern="^LST-[0-9]{6}$"`, `minLength=1` |
| `$.records[*].population_id` | string | yes | no | `demo_listing.population_id` | Internal | `minLength=1` |
| `$.records[*].supplier_role_external_id` | string | yes | no | `demo_listing.supplier_role_external_id` | Internal | `pattern="^[a-f0-9]{8}-[a-f0-9]{4}-5[a-f0-9]{3}-[89ab][a-f0-9]{3}-[a-f0-9]{12}$"`, `minLength=1` |
| `$.records[*].supplier_product_association_external_id` | string | yes | no | `demo_listing.supplier_product_association_external_id` | Internal | `pattern="^[a-f0-9]{8}-[a-f0-9]{4}-5[a-f0-9]{3}-[89ab][a-f0-9]{3}-[a-f0-9]{12}$"`, `minLength=1` |
| `$.records[*].source_product_code` | string | yes | no | `demo_listing.source_product_code` | Internal | `pattern="^([0-9]{6}\|9999AA)$"`, `minLength=1` |
| `$.records[*].market_code` | integer | yes | no | `demo_listing.market_code` | Internal | `minimum=1` |
| `$.records[*].title` | string | yes | no | `demo_listing.title` | Internal | `minLength=1` |
| `$.records[*].description` | string | yes | no | `demo_listing.description` | Internal | `minLength=1` |
| `$.records[*].language` | string | yes | no | None | Excluded | `const="en"` |
| `$.records[*].image` | null | yes | yes | None | Excluded | `const=null` |
| `$.records[*].tags` | array | yes | no | None | Excluded | `minItems=0`, Items string, `minLength=1` |
| `$.records[*].pricing_provenance` | string | yes | no | `demo_listing.pricing_provenance` | Internal | `const="synthetic"` |
| `$.records[*].quantity_provenance` | string | yes | no | `demo_listing.quantity_provenance` | Internal | `const="synthetic"` |
| `$.records[*].price` | object | yes | no | `demo_listing.price` | Internal | Closed object |
| `$.records[*].price.amount` | string | yes | no | `demo_listing.price.amount` | Internal | `pattern="^(?:0\|[1-9][0-9]*)\\.[0-9]{2}$"`, Two decimal USD scale |
| `$.records[*].price.currency` | string | yes | no | `demo_listing.price.currency` | Internal | `pattern="^[A-Z]{3}$"`, `minLength=1` |
| `$.records[*].price.basis_quantity` | string | yes | no | `demo_listing.price.basis_quantity` | Internal | `pattern="^-?(0\|[1-9][0-9]*)(\\.[0-9]+)?$"`, `minLength=1`, Exact product-specific lexical scale and unit |
| `$.records[*].price.basis_unit` | string | yes | no | `demo_listing.price.basis_unit` | Internal | `pattern="^[A-Z][A-Z0-9]{0,8}$"`, `minLength=1` |
| `$.records[*].unit` | string | yes | no | `demo_listing.unit` | Internal | `pattern="^[A-Z][A-Z0-9]{0,8}$"`, `minLength=1` |
| `$.records[*].stock` | string | yes | no | `demo_listing.stock` | Internal | `pattern="^-?(0\|[1-9][0-9]*)(\\.[0-9]+)?$"`, `minLength=1`, Exact product-specific lexical scale and unit |
| `$.records[*].moq` | string | yes | no | `demo_listing.moq` | Internal | `pattern="^-?(0\|[1-9][0-9]*)(\\.[0-9]+)?$"`, `minLength=1`, Exact product-specific lexical scale and unit |
| `$.records[*].quantity_increment` | string | yes | no | `demo_listing.quantity_increment` | Internal | `pattern="^-?(0\|[1-9][0-9]*)(\\.[0-9]+)?$"`, `minLength=1`, Exact product-specific lexical scale and unit |
| `$.records[*].maximum_order_quantity` | string / null | yes | yes | `demo_listing.maximum_order_quantity` | Internal | `pattern="^-?(0\|[1-9][0-9]*)(\\.[0-9]+)?$"`, `minLength=1`, Exact product-specific lexical scale and unit |
| `$.records[*].status` | string | yes | no | `demo_listing.status` | Internal | `enum=["active","inactive","out_of_stock"]` |
| `$.records[*].planning_listing_id` | string | yes | no | `demo_listing.planning_listing_id` | Internal | `minLength=1` |
| `$.records[*].provenance` | object | yes | no | `demo_listing.provenance` | Internal | Closed object |
| `$.records[*].provenance.source_release` | string | yes | no | `demo_listing.provenance.source_release` | Internal | `minLength=1` |
| `$.records[*].provenance.structural_plan_id` | string | yes | no | `demo_listing.provenance.structural_plan_id` | Internal | `minLength=1` |
| `$.records[*].provenance.company_stage_id` | string | yes | no | `demo_listing.provenance.company_stage_id` | Internal | `minLength=1` |
| `$.records[*].provenance.commercial_plan_id` | string | yes | no | `demo_listing.provenance.commercial_plan_id` | Internal | `minLength=1` |
| `$.records[*].provenance.configuration_fingerprint` | string | yes | no | `demo_listing.provenance.configuration_fingerprint` | Internal | `pattern="^sha256:[a-f0-9]{64}$"`, `minLength=1` |
| `$.records[*].provenance.configuration_version` | string | yes | no | `demo_listing.provenance.configuration_version` | Internal | `const="1.0.0"` |
| `$.records[*].is_synthetic` | boolean | yes | no | `demo_listing.is_synthetic` | Internal | `const=true` |
| `$.records[*].specification_key` | string | yes | no | `demo_listing.specification_key` | Internal | `minLength=1` |
| `$.records[*].physical_form` | string | yes | no | `demo_listing.physical_form` | Internal | `enum=["area_material","bulk_net_mass","length_material","liquid","retail_pack","saleable_pair","solid_volume","standalone_device","standalone_item","tool_assortment"]` |
| `$.records[*].suitability` | string | yes | no | `demo_listing.suitability` | Internal | `const="marketplace_allowed"` |

## rfqs

Source `rfqs.json`, 558 published rows, SHA-256 `b11fc967ddec18196c6cc69a5a303272c4f7bab96df8588c3be653fcff53f4cd`.

Bind importer, role, association, product and destination market. Open RFQs require null target supplier, target role and bilateral evidence. Targeted RFQs require all three and the exact directed Category A reference. Target quotes remain non-binding.

| Canonical JSON path | JSON type | Required | Nullable | Proposed Backend target | Disposition | Schema constraints and notes |
| --- | --- | --- | --- | --- | --- | --- |
| `$.schema_version` | string | yes | no | `release_input.schema_version` | Internal | `const="1.0.0"` |
| `$.population_id` | string | yes | no | `release_input.population_id` | Internal | `const="globiq-marketplace-baseline-001"` |
| `$.fixture_only` | boolean | yes | no | `release_input.fixture_only` | Internal | Published manifest requires false |
| `$.artifact` | string | yes | no | `release_input.artifact` | Internal | `const="rfqs"` |
| `$.records` | array | yes | no | `demo_rfq_scenario` | Internal | Items object, Published rows 558 |
| `$.records[*].external_id` | string | yes | no | `demo_rfq_scenario.external_id` | Internal | `pattern="^[0-9a-f]{8}-[0-9a-f]{4}-5[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$"` |
| `$.records[*].product_external_id` | string | yes | no | `demo_rfq_scenario.product_external_id` | Internal | `pattern="^[0-9a-f]{8}-[0-9a-f]{4}-5[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$"` |
| `$.records[*].source_product_code` | string | yes | no | `demo_rfq_scenario.source_product_code` | Internal | `pattern="^(?:[0-9]{6}\|9999AA)$"` |
| `$.records[*].specification_key` | string | yes | no | `demo_rfq_scenario.specification_key` | Internal | `minLength=1` |
| `$.records[*].physical_form` | string | yes | no | `demo_rfq_scenario.physical_form` | Internal | `minLength=1` |
| `$.records[*].unit` | string | yes | no | `demo_rfq_scenario.unit` | Internal | `pattern="^[A-Z][A-Z0-9_]*$"` |
| `$.records[*].is_synthetic` | boolean | yes | no | `demo_rfq_scenario.is_synthetic` | Internal | `const=true` |
| `$.records[*].provenance` | object | yes | no | `demo_rfq_scenario.provenance` | Internal | Closed object |
| `$.records[*].provenance.commercial_plan_id` | string | yes | no | `demo_rfq_scenario.provenance.commercial_plan_id` | Internal | `pattern="^sm04ac-[0-9a-f]{64}$"` |
| `$.records[*].provenance.listing_stage_id` | string | yes | no | `demo_rfq_scenario.provenance.listing_stage_id` | Internal | `pattern="^sm04b-[0-9a-f]{64}$"` |
| `$.records[*].provenance.company_stage_id` | string | yes | no | `demo_rfq_scenario.provenance.company_stage_id` | Internal | `pattern="^sm03b-[0-9a-f]{64}$"` |
| `$.records[*].provenance.structural_plan_id` | string | yes | no | `demo_rfq_scenario.provenance.structural_plan_id` | Internal | `pattern="^sm02-[0-9a-f]{64}$"` |
| `$.records[*].provenance.trade_release_id` | string | yes | no | `demo_rfq_scenario.provenance.trade_release_id` | Internal | `pattern="^ti-[0-9a-f]{64}$"` |
| `$.records[*].provenance.dataset_fingerprint` | string | yes | no | `demo_rfq_scenario.provenance.dataset_fingerprint` | Internal | `pattern="^sha256:[0-9a-f]{64}$"` |
| `$.records[*].provenance.commercial_provenance` | string | yes | no | `demo_rfq_scenario.provenance.commercial_provenance` | Internal | `enum=["synthetic_rfq_planning_values","synthetic_offer_planning_values"]` |
| `$.records[*].display_code` | string | yes | no | `demo_rfq_scenario.display_code` | Internal | `pattern="^RFQ-[0-9]{6}$"` |
| `$.records[*].planning_rfq_id` | string | yes | no | `demo_rfq_scenario.planning_rfq_id` | Internal | `pattern="^RFQ-PLAN-[0-9]{4}$"` |
| `$.records[*].importer_external_id` | string | yes | no | `demo_rfq_scenario.importer_external_id` | Internal | `pattern="^[0-9a-f]{8}-[0-9a-f]{4}-5[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$"` |
| `$.records[*].importer_role_external_id` | string | yes | no | `demo_rfq_scenario.importer_role_external_id` | Internal | `pattern="^[0-9a-f]{8}-[0-9a-f]{4}-5[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$"` |
| `$.records[*].importer_product_association_external_id` | string | yes | no | `demo_rfq_scenario.importer_product_association_external_id` | Internal | `pattern="^[0-9a-f]{8}-[0-9a-f]{4}-5[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$"` |
| `$.records[*].destination_market` | integer | yes | no | `demo_rfq_scenario.destination_market` | Internal | `minimum=1` |
| `$.records[*].requested_quantity` | string | yes | no | `demo_rfq_scenario.requested_quantity` | Internal | `pattern="^(?:0\|[1-9][0-9]*)(?:\\.[0-9]+)?$"`, Exact product-specific lexical scale and unit |
| `$.records[*].quantity_precision` | integer | yes | no | `demo_rfq_scenario.quantity_precision` | Internal | `minimum=0` |
| `$.records[*].quantity_increment` | string | yes | no | `demo_rfq_scenario.quantity_increment` | Internal | `pattern="^(?:0\|[1-9][0-9]*)(?:\\.[0-9]+)?$"`, Exact product-specific lexical scale and unit |
| `$.records[*].target_price` | object | yes | no | `demo_rfq_scenario.target_price` | Internal | Closed object |
| `$.records[*].target_price.amount` | string | yes | no | `demo_rfq_scenario.target_price.amount` | Internal | `pattern="^(?:0\|[1-9][0-9]*)\\.[0-9]{2}$"`, Two decimal USD scale |
| `$.records[*].target_price.currency` | string | yes | no | `demo_rfq_scenario.target_price.currency` | Internal | `const="USD"` |
| `$.records[*].target_price.basis_quantity` | string | yes | no | `demo_rfq_scenario.target_price.basis_quantity` | Internal | `pattern="^(?:0\|[1-9][0-9]*)(?:\\.[0-9]+)?$"`, Exact product-specific lexical scale and unit |
| `$.records[*].target_price.basis_unit` | string | yes | no | `demo_rfq_scenario.target_price.basis_unit` | Internal | `pattern="^[A-Z][A-Z0-9_]*$"` |
| `$.records[*].target_price_binding` | boolean | yes | no | `demo_rfq_scenario.target_price_binding` | Internal | `const=false` |
| `$.records[*].type` | string | yes | no | `demo_rfq_scenario.type` | Internal | `enum=["open","targeted"]` |
| `$.records[*].status` | string | yes | no | `demo_rfq_scenario.status` | Internal | `const="synthetic_scenario"` |
| `$.records[*].target_supplier_external_id` | string / null | yes | yes | `demo_rfq_scenario.target_supplier_external_id` | Internal | `pattern="^[0-9a-f]{8}-[0-9a-f]{4}-5[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$"`, Null for open, populated for targeted |
| `$.records[*].target_supplier_role_external_id` | string / null | yes | yes | `demo_rfq_scenario.target_supplier_role_external_id` | Internal | `pattern="^[0-9a-f]{8}-[0-9a-f]{4}-5[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$"`, Null for open, populated for targeted |
| `$.records[*].bilateral_evidence` | object / null | yes | yes | `demo_rfq_scenario.bilateral_evidence` | Internal | Closed object, Null for open, populated for targeted |
| `$.records[*].bilateral_evidence.relationship_id` | string | yes | no | `demo_rfq_scenario.bilateral_evidence.relationship_id` | Internal | `pattern="^2024:[0-9]+:(?:[0-9]{6}\|9999AA):[0-9]+$"` |
| `$.records[*].bilateral_evidence.category` | string | yes | no | `demo_rfq_scenario.bilateral_evidence.category` | Internal | `const="A"` |
| `$.records[*].bilateral_evidence.year` | integer | yes | no | `demo_rfq_scenario.bilateral_evidence.year` | Internal | `const=2024` |
| `$.records[*].bilateral_evidence.product_code` | string | yes | no | `demo_rfq_scenario.bilateral_evidence.product_code` | Internal | `pattern="^(?:[0-9]{6}\|9999AA)$"` |
| `$.records[*].bilateral_evidence.exporter_market` | integer | yes | no | `demo_rfq_scenario.bilateral_evidence.exporter_market` | Internal | `minimum=1` |
| `$.records[*].bilateral_evidence.importer_market` | integer | yes | no | `demo_rfq_scenario.bilateral_evidence.importer_market` | Internal | `minimum=1` |
| `$.records[*].bilateral_evidence.trade_release_id` | string | yes | no | `demo_rfq_scenario.bilateral_evidence.trade_release_id` | Internal | `pattern="^ti-[0-9a-f]{64}$"` |
| `$.records[*].bilateral_evidence.dataset_fingerprint` | string | yes | no | `demo_rfq_scenario.bilateral_evidence.dataset_fingerprint` | Internal | `pattern="^sha256:[0-9a-f]{64}$"` |

## offers

Source `offers.json`, 835 published rows, SHA-256 `13becaa8f246be1af918dbcc8802e0278f4149164897859a9dd3746b53979b42`.

Bind the exact RFQ, listing, supplier, role, association and product. Product and supplier must agree across the joins and satisfy the target where present. Preserve fulfillment and offered quantity independently. No inventory reservation or commercial acceptance.

| Canonical JSON path | JSON type | Required | Nullable | Proposed Backend target | Disposition | Schema constraints and notes |
| --- | --- | --- | --- | --- | --- | --- |
| `$.schema_version` | string | yes | no | `release_input.schema_version` | Internal | `const="1.0.0"` |
| `$.population_id` | string | yes | no | `release_input.population_id` | Internal | `const="globiq-marketplace-baseline-001"` |
| `$.fixture_only` | boolean | yes | no | `release_input.fixture_only` | Internal | Published manifest requires false |
| `$.artifact` | string | yes | no | `release_input.artifact` | Internal | `const="offers"` |
| `$.records` | array | yes | no | `demo_offer_scenario` | Internal | Items object, Published rows 835 |
| `$.records[*].external_id` | string | yes | no | `demo_offer_scenario.external_id` | Internal | `pattern="^[0-9a-f]{8}-[0-9a-f]{4}-5[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$"` |
| `$.records[*].product_external_id` | string | yes | no | `demo_offer_scenario.product_external_id` | Internal | `pattern="^[0-9a-f]{8}-[0-9a-f]{4}-5[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$"` |
| `$.records[*].source_product_code` | string | yes | no | `demo_offer_scenario.source_product_code` | Internal | `pattern="^(?:[0-9]{6}\|9999AA)$"` |
| `$.records[*].specification_key` | string | yes | no | `demo_offer_scenario.specification_key` | Internal | `minLength=1` |
| `$.records[*].physical_form` | string | yes | no | `demo_offer_scenario.physical_form` | Internal | `minLength=1` |
| `$.records[*].unit` | string | yes | no | `demo_offer_scenario.unit` | Internal | `pattern="^[A-Z][A-Z0-9_]*$"` |
| `$.records[*].is_synthetic` | boolean | yes | no | `demo_offer_scenario.is_synthetic` | Internal | `const=true` |
| `$.records[*].provenance` | object | yes | no | `demo_offer_scenario.provenance` | Internal | Closed object |
| `$.records[*].provenance.commercial_plan_id` | string | yes | no | `demo_offer_scenario.provenance.commercial_plan_id` | Internal | `pattern="^sm04ac-[0-9a-f]{64}$"` |
| `$.records[*].provenance.listing_stage_id` | string | yes | no | `demo_offer_scenario.provenance.listing_stage_id` | Internal | `pattern="^sm04b-[0-9a-f]{64}$"` |
| `$.records[*].provenance.company_stage_id` | string | yes | no | `demo_offer_scenario.provenance.company_stage_id` | Internal | `pattern="^sm03b-[0-9a-f]{64}$"` |
| `$.records[*].provenance.structural_plan_id` | string | yes | no | `demo_offer_scenario.provenance.structural_plan_id` | Internal | `pattern="^sm02-[0-9a-f]{64}$"` |
| `$.records[*].provenance.trade_release_id` | string | yes | no | `demo_offer_scenario.provenance.trade_release_id` | Internal | `pattern="^ti-[0-9a-f]{64}$"` |
| `$.records[*].provenance.dataset_fingerprint` | string | yes | no | `demo_offer_scenario.provenance.dataset_fingerprint` | Internal | `pattern="^sha256:[0-9a-f]{64}$"` |
| `$.records[*].provenance.commercial_provenance` | string | yes | no | `demo_offer_scenario.provenance.commercial_provenance` | Internal | `enum=["synthetic_rfq_planning_values","synthetic_offer_planning_values"]` |
| `$.records[*].display_code` | string | yes | no | `demo_offer_scenario.display_code` | Internal | `pattern="^OFR-[0-9]{6}$"` |
| `$.records[*].planning_offer_id` | string | yes | no | `demo_offer_scenario.planning_offer_id` | Internal | `pattern="^OFFER-PLAN-[0-9]{4}$"` |
| `$.records[*].rfq_external_id` | string | yes | no | `demo_offer_scenario.rfq_external_id` | Internal | `pattern="^[0-9a-f]{8}-[0-9a-f]{4}-5[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$"` |
| `$.records[*].supplier_external_id` | string | yes | no | `demo_offer_scenario.supplier_external_id` | Internal | `pattern="^[0-9a-f]{8}-[0-9a-f]{4}-5[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$"` |
| `$.records[*].supplier_role_external_id` | string | yes | no | `demo_offer_scenario.supplier_role_external_id` | Internal | `pattern="^[0-9a-f]{8}-[0-9a-f]{4}-5[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$"` |
| `$.records[*].supplier_product_association_external_id` | string | yes | no | `demo_offer_scenario.supplier_product_association_external_id` | Internal | `pattern="^[0-9a-f]{8}-[0-9a-f]{4}-5[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$"` |
| `$.records[*].listing_external_id` | string | yes | no | `demo_offer_scenario.listing_external_id` | Internal | `pattern="^[0-9a-f]{8}-[0-9a-f]{4}-5[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$"` |
| `$.records[*].offered_quantity` | string | yes | no | `demo_offer_scenario.offered_quantity` | Internal | `pattern="^(?:0\|[1-9][0-9]*)(?:\\.[0-9]+)?$"`, Exact product-specific lexical scale and unit |
| `$.records[*].price` | object | yes | no | `demo_offer_scenario.price` | Internal | Closed object |
| `$.records[*].price.amount` | string | yes | no | `demo_offer_scenario.price.amount` | Internal | `pattern="^(?:0\|[1-9][0-9]*)\\.[0-9]{2}$"`, Two decimal USD scale |
| `$.records[*].price.currency` | string | yes | no | `demo_offer_scenario.price.currency` | Internal | `const="USD"` |
| `$.records[*].price.basis_quantity` | string | yes | no | `demo_offer_scenario.price.basis_quantity` | Internal | `pattern="^(?:0\|[1-9][0-9]*)(?:\\.[0-9]+)?$"`, Exact product-specific lexical scale and unit |
| `$.records[*].price.basis_unit` | string | yes | no | `demo_offer_scenario.price.basis_unit` | Internal | `pattern="^[A-Z][A-Z0-9_]*$"` |
| `$.records[*].extended_product_value` | string | yes | no | `demo_offer_scenario.extended_product_value` | Internal | `pattern="^(?:0\|[1-9][0-9]*)\\.[0-9]{2}$"`, Two decimal USD scale |
| `$.records[*].fulfillment` | string | yes | no | `demo_offer_scenario.fulfillment` | Internal | `const="full_independent_no_reservation"` |
| `$.records[*].status` | string | yes | no | `demo_offer_scenario.status` | Internal | `const="fictional_quotation"` |
| `$.records[*].bilateral_evidence` | object | yes | no | `demo_offer_scenario.bilateral_evidence` | Internal | Closed object |
| `$.records[*].bilateral_evidence.relationship_id` | string | yes | no | `demo_offer_scenario.bilateral_evidence.relationship_id` | Internal | `pattern="^2024:[0-9]+:(?:[0-9]{6}\|9999AA):[0-9]+$"` |
| `$.records[*].bilateral_evidence.category` | string | yes | no | `demo_offer_scenario.bilateral_evidence.category` | Internal | `const="A"` |
| `$.records[*].bilateral_evidence.year` | integer | yes | no | `demo_offer_scenario.bilateral_evidence.year` | Internal | `const=2024` |
| `$.records[*].bilateral_evidence.product_code` | string | yes | no | `demo_offer_scenario.bilateral_evidence.product_code` | Internal | `pattern="^(?:[0-9]{6}\|9999AA)$"` |
| `$.records[*].bilateral_evidence.exporter_market` | integer | yes | no | `demo_offer_scenario.bilateral_evidence.exporter_market` | Internal | `minimum=1` |
| `$.records[*].bilateral_evidence.importer_market` | integer | yes | no | `demo_offer_scenario.bilateral_evidence.importer_market` | Internal | `minimum=1` |
| `$.records[*].bilateral_evidence.trade_release_id` | string | yes | no | `demo_offer_scenario.bilateral_evidence.trade_release_id` | Internal | `pattern="^ti-[0-9a-f]{64}$"` |
| `$.records[*].bilateral_evidence.dataset_fingerprint` | string | yes | no | `demo_offer_scenario.bilateral_evidence.dataset_fingerprint` | Internal | `pattern="^sha256:[0-9a-f]{64}$"` |

## identity_registries

Source `identity_registries.json`, 2,825 published rows, SHA-256 `fc546363aac1f001341b3f3b54c759556dbf815d2ad40e3f4da182b910575411`.

Reconcile all company, listing, RFQ and offer groups to exact UUIDs, reserved display codes and logical/original planning keys. Treat collisions, reassignment or semantic reuse across releases as conflicts pending publisher review.

| Canonical JSON path | JSON type | Required | Nullable | Proposed Backend target | Disposition | Schema constraints and notes |
| --- | --- | --- | --- | --- | --- | --- |
| `$.schema_version` | string | yes | no | `release_input.schema_version` | Internal | `const="1.0.0"` |
| `$.population_id` | string | yes | no | `release_input.population_id` | Internal | `const="globiq-marketplace-baseline-001"` |
| `$.fixture_only` | boolean | yes | no | `release_input.fixture_only` | Internal | Published manifest requires false |
| `$.artifact` | string | yes | no | `release_input.artifact` | Internal | `const="identity_registries"` |
| `$.records` | object | yes | no | `demo_identity_reservation` | Internal | Closed object, Published rows 2825, Grouped counts company 500, listing 932, RFQ 558, offer 835 |
| `$.records.company` | array | yes | no | `demo_identity_reservation.company` | Internal | Items object |
| `$.records.company[*].population_id` | string | yes | no | `demo_identity_reservation.company[*].population_id` | Internal | `pattern="^(?:fixture-[a-z0-9-]+\|globiq-marketplace-baseline-001)$"` |
| `$.records.company[*].persistent_company_key` | string | yes | no | `demo_identity_reservation.company[*].persistent_company_key` | Internal | `pattern="^identity-(?!000000)[0-9]{6}$"` |
| `$.records.company[*].originating_planning_slot_id` | string | yes | no | `demo_identity_reservation.company[*].originating_planning_slot_id` | Internal | `pattern="^(?:SUP\|IMP)-SLOT-[0-9]{4}$"` |
| `$.records.company[*].originating_plan_id` | string | yes | no | `demo_identity_reservation.company[*].originating_plan_id` | Internal | `pattern="^(?:fixture-[a-z0-9-]+\|sm02-[a-f0-9]{64})$"` |
| `$.records.company[*].external_id` | string | yes | no | `demo_identity_reservation.company[*].external_id` | Internal | `pattern="^[0-9a-f]{8}-[0-9a-f]{4}-5[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$"` |
| `$.records.company[*].display_code` | string | yes | no | `demo_identity_reservation.company[*].display_code` | Internal | `pattern="^CMP-[0-9]{6}$"` |
| `$.records.company[*].identity_status` | string | yes | no | `demo_identity_reservation.company[*].identity_status` | Internal | `enum=["active","retired"]` |
| `$.records.company[*].reserved_brand` | string | yes | no | `demo_identity_reservation.company[*].reserved_brand` | Internal | `pattern="^[A-Za-z]{4,24}$"` |
| `$.records.company[*].reserved_name` | string | yes | no | `demo_identity_reservation.company[*].reserved_name` | Internal | `minLength=1`, `maxLength=100` |
| `$.records.listing` | array | yes | no | `demo_identity_reservation.listing` | Internal | `minItems=1`, Items object |
| `$.records.listing[*].external_id` | string | yes | no | `demo_identity_reservation.listing[*].external_id` | Internal | `pattern="^[a-f0-9]{8}-[a-f0-9]{4}-5[a-f0-9]{3}-[89ab][a-f0-9]{3}-[a-f0-9]{12}$"`, `minLength=1` |
| `$.records.listing[*].supplier_external_id` | string | yes | no | `demo_identity_reservation.listing[*].supplier_external_id` | Internal | `pattern="^[a-f0-9]{8}-[a-f0-9]{4}-5[a-f0-9]{3}-[89ab][a-f0-9]{3}-[a-f0-9]{12}$"`, `minLength=1` |
| `$.records.listing[*].product_external_id` | string | yes | no | `demo_identity_reservation.listing[*].product_external_id` | Internal | `pattern="^[a-f0-9]{8}-[a-f0-9]{4}-5[a-f0-9]{3}-[89ab][a-f0-9]{3}-[a-f0-9]{12}$"`, `minLength=1` |
| `$.records.listing[*].variant` | string | yes | no | `demo_identity_reservation.listing[*].variant` | Internal | `minLength=1` |
| `$.records.listing[*].logical_key` | array | yes | no | `demo_identity_reservation.listing[*].logical_key` | Internal | `minItems=3`, `maxItems=3`, Items string, `minLength=1` |
| `$.records.listing[*].display_code` | string | yes | no | `demo_identity_reservation.listing[*].display_code` | Internal | `pattern="^LST-[0-9]{6}$"`, `minLength=1` |
| `$.records.listing[*].population_id` | string | yes | no | `demo_identity_reservation.listing[*].population_id` | Internal | `minLength=1` |
| `$.records.listing[*].originating_plan_id` | string | yes | no | `demo_identity_reservation.listing[*].originating_plan_id` | Internal | `minLength=1` |
| `$.records.listing[*].originating_planning_listing_id` | string | yes | no | `demo_identity_reservation.listing[*].originating_planning_listing_id` | Internal | `minLength=1` |
| `$.records.listing[*].identity_status` | string | yes | no | `demo_identity_reservation.listing[*].identity_status` | Internal | `enum=["active","retired"]` |
| `$.records.rfq` | array | yes | no | `demo_identity_reservation.rfq` | Internal | Items object |
| `$.records.rfq[*].external_id` | string | yes | no | `demo_identity_reservation.rfq[*].external_id` | Internal | `pattern="^[0-9a-f]{8}-[0-9a-f]{4}-5[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$"` |
| `$.records.rfq[*].display_code` | string | yes | no | `demo_identity_reservation.rfq[*].display_code` | Internal | `pattern="^RFQ-[0-9]{6}$"` |
| `$.records.rfq[*].planning_reference` | string | yes | no | `demo_identity_reservation.rfq[*].planning_reference` | Internal | `pattern="^RFQ-PLAN-[0-9]{4}$"` |
| `$.records.rfq[*].logical_key` | array | yes | no | `demo_identity_reservation.rfq[*].logical_key` | Internal | `minItems=2`, Items forbidden, No value permitted |
| `$.records.rfq[*].origin_allocation_id` | string | yes | no | `demo_identity_reservation.rfq[*].origin_allocation_id` | Internal | `pattern="^sm02-[0-9a-f]{64}$"` |
| `$.records.rfq[*].population_id` | string | yes | no | `demo_identity_reservation.rfq[*].population_id` | Internal | `pattern="^[a-z][a-z0-9-]+$"` |
| `$.records.rfq[*].identity_status` | string | yes | no | `demo_identity_reservation.rfq[*].identity_status` | Internal | `const="active"` |
| `$.records.offer` | array | yes | no | `demo_identity_reservation.offer` | Internal | Items object |
| `$.records.offer[*].external_id` | string | yes | no | `demo_identity_reservation.offer[*].external_id` | Internal | `pattern="^[0-9a-f]{8}-[0-9a-f]{4}-5[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$"` |
| `$.records.offer[*].display_code` | string | yes | no | `demo_identity_reservation.offer[*].display_code` | Internal | `pattern="^OFR-[0-9]{6}$"` |
| `$.records.offer[*].planning_reference` | string | yes | no | `demo_identity_reservation.offer[*].planning_reference` | Internal | `pattern="^OFFER-PLAN-[0-9]{4}$"` |
| `$.records.offer[*].logical_key` | array | yes | no | `demo_identity_reservation.offer[*].logical_key` | Internal | `minItems=3`, Items forbidden, No value permitted |
| `$.records.offer[*].origin_allocation_id` | string | yes | no | `demo_identity_reservation.offer[*].origin_allocation_id` | Internal | `pattern="^sm02-[0-9a-f]{64}$"` |
| `$.records.offer[*].population_id` | string | yes | no | `demo_identity_reservation.offer[*].population_id` | Internal | `pattern="^[a-z][a-z0-9-]+$"` |
| `$.records.offer[*].identity_status` | string | yes | no | `demo_identity_reservation.offer[*].identity_status` | Internal | `const="active"` |

## planning_mappings

Source `planning_mappings.json`, 2,825 published rows, SHA-256 `9ec5242957142b0d7f507600c80be7a7894848a04252559d64c2101699d1db69`.

Reconcile the same four groups one-to-one with canonical entities. Keep original planning references, role and market joins, and eligible product-code lists. Preserve exclusions rather than filling portfolio holes from historical records.

| Canonical JSON path | JSON type | Required | Nullable | Proposed Backend target | Disposition | Schema constraints and notes |
| --- | --- | --- | --- | --- | --- | --- |
| `$.schema_version` | string | yes | no | `release_input.schema_version` | Internal | `const="1.0.0"` |
| `$.population_id` | string | yes | no | `release_input.population_id` | Internal | `const="globiq-marketplace-baseline-001"` |
| `$.fixture_only` | boolean | yes | no | `release_input.fixture_only` | Internal | Published manifest requires false |
| `$.artifact` | string | yes | no | `release_input.artifact` | Internal | `const="planning_mappings"` |
| `$.records` | object | yes | no | `demo_planning_reference` | Internal | Closed object, Published rows 2825, Grouped counts company 500, listing 932, RFQ 558, offer 835 |
| `$.records.company` | array | yes | no | `demo_planning_reference.company` | Internal | Items object |
| `$.records.company[*].planning_slot_id` | string | yes | no | `demo_planning_reference.company[*].planning_slot_id` | Internal | `pattern="^(?:SUP\|IMP)-SLOT-[0-9]{4}$"` |
| `$.records.company[*].plan_id` | string | yes | no | `demo_planning_reference.company[*].plan_id` | Internal | `pattern="^(?:fixture-[a-z0-9-]+\|sm02-[a-f0-9]{64})$"` |
| `$.records.company[*].company_external_id` | string | yes | no | `demo_planning_reference.company[*].company_external_id` | Internal | `pattern="^[0-9a-f]{8}-[0-9a-f]{4}-5[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$"` |
| `$.records.company[*].identity_slot_key` | string | yes | no | `demo_planning_reference.company[*].identity_slot_key` | Internal | `pattern="^identity-(?!000000)[0-9]{6}$"` |
| `$.records.company[*].display_code` | string | yes | no | `demo_planning_reference.company[*].display_code` | Internal | `pattern="^CMP-[0-9]{6}$"` |
| `$.records.company[*].market_code` | integer | yes | no | `demo_planning_reference.company[*].market_code` | Internal | `minimum=1` |
| `$.records.company[*].role_external_id` | string | yes | no | `demo_planning_reference.company[*].role_external_id` | Internal | `pattern="^[0-9a-f]{8}-[0-9a-f]{4}-5[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$"` |
| `$.records.company[*].product_codes` | array | yes | no | `demo_planning_reference.company[*].product_codes` | Internal | `minItems=1`, `uniqueItems=true`, Items string, `pattern="^(?:[0-9]{6}\|9999AA)$"` |
| `$.records.company[*].initial_role` | string | yes | no | `demo_planning_reference.company[*].initial_role` | Internal | `enum=["supplier","importer"]` |
| `$.records.listing` | array | yes | no | `demo_planning_reference.listing` | Internal | `minItems=1`, Items object |
| `$.records.listing[*].planning_listing_id` | string | yes | no | `demo_planning_reference.listing[*].planning_listing_id` | Internal | `minLength=1` |
| `$.records.listing[*].listing_external_id` | string | yes | no | `demo_planning_reference.listing[*].listing_external_id` | Internal | `pattern="^[a-f0-9]{8}-[a-f0-9]{4}-5[a-f0-9]{3}-[89ab][a-f0-9]{3}-[a-f0-9]{12}$"`, `minLength=1` |
| `$.records.listing[*].display_code` | string | yes | no | `demo_planning_reference.listing[*].display_code` | Internal | `pattern="^LST-[0-9]{6}$"`, `minLength=1` |
| `$.records.rfq` | array | yes | no | `demo_planning_reference.rfq` | Internal | Items object |
| `$.records.rfq[*].planning_reference` | string | yes | no | `demo_planning_reference.rfq[*].planning_reference` | Internal | `pattern="^RFQ-PLAN-[0-9]{4}$"` |
| `$.records.rfq[*].external_id` | string | yes | no | `demo_planning_reference.rfq[*].external_id` | Internal | `pattern="^[0-9a-f]{8}-[0-9a-f]{4}-5[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$"` |
| `$.records.rfq[*].display_code` | string | yes | no | `demo_planning_reference.rfq[*].display_code` | Internal | `pattern="^RFQ-[0-9]{6}$"` |
| `$.records.offer` | array | yes | no | `demo_planning_reference.offer` | Internal | Items object |
| `$.records.offer[*].planning_reference` | string | yes | no | `demo_planning_reference.offer[*].planning_reference` | Internal | `pattern="^OFFER-PLAN-[0-9]{4}$"` |
| `$.records.offer[*].external_id` | string | yes | no | `demo_planning_reference.offer[*].external_id` | Internal | `pattern="^[0-9a-f]{8}-[0-9a-f]{4}-5[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$"` |
| `$.records.offer[*].display_code` | string | yes | no | `demo_planning_reference.offer[*].display_code` | Internal | `pattern="^OFR-[0-9]{6}$"` |
