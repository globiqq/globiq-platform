# WP-M4-02 Founder mapping attestation — revision 1 (L-078)

**Decision:** `FOUNDER_MAPPING_ATTESTATION_APPROVED_FOR_SYNTHETIC_TEST_ONLY`  
**Attestation reference:** `syn-m402-mapping-attestation-r1`  
**Package reference:** `syn-m402-recheck-package-r1`  
**Mapping reference and revision:** `syn-m402-mapping-r1`, revision `1`  
**Issuer:** Mohamed Ayman, Founder / Backend Lead; accountable first-party synthetic evidence authority  
**Decision date:** 2026-12-05 (Africa/Cairo)  
**Repository baseline reviewed:** `globiqq/globiq-platform@826edb48df3da39b1c41d78b1d01499b81e55051`  
**Governing fixture qualification:** L-077, `WP-M4-02_DISPOSABLE_POSTGRESQL_TEST_ONLY`

This record documents the Founder's explicit approval in the 2026-12-05 conversation, after independent review of the exact R2 qualification package, its three-endpoint mapping, two pair profiles, source-version pins, selectors, purpose, validity and limitations. The approval is an authored first-party statement for synthetic testing only. It is not a cryptographic signature, a certificate from an independent third party, or external verification that any real shipment, goods, parties or commercial relationship exists.

## 1. Exact mapping assertion

The Founder assigns and attests the following deliberately fictional relationship, authored by the Founder for the bounded synthetic test purpose:

- Fictional shipment: `SYN-SHIP-M402-01`
- Fictional lot: `LOT-SYN-A`
- Original invoice line: `SYN-INV-LINE-M402-01`
- Successor invoice line: `SYN-INV-LINE-M402-02`
- Packing List line: `SYN-PL-LINE-M402-01`

The assertion holds only between the exact source versions and digests below. The line identifiers are Founder-assigned test labels; they were not discovered in source documents. Shared case, purchase order, party names, lot labels, item descriptions or quantity values do not independently establish or prove this mapping. No inference of a real-world relationship is made.

| Endpoint | Source fixture / exact version | Assigned test line | Raw source SHA-256 |
|---|---|---|---|
| Commercial Invoice, original | `IV-01-content` / `dv-syn-iv-01`, version `1` | `SYN-INV-LINE-M402-01` | `1302f028f0fca6467d082422ae2e7e13f390b2227548bc1017059da438e87b26` |
| Commercial Invoice, successor | `IV-02-content` / `dv-syn-iv-02`, version `2` | `SYN-INV-LINE-M402-02` | `ed36d27597a2413a7548333059bec2b68e958ee9860c0e087d9435e4e5d1f963` |
| Packing List | `PV-01-content` / `dv-syn-pv-01`, version `1` | `SYN-PL-LINE-M402-01` | `f40e5d173f197f84f920a21594bd2815756b2a6229561cde8cb9fefb7538f6da` |

**Exact mapping fixture:** `tests/integration/postgres/wp_m4_02/fixtures/shipment_line_mapping.json`  
**Fixture ID:** `wp-m4-02-shipment-line-mapping-v1`  
**Raw mapping SHA-256:** `0dc06c0f03a427eec084338330dc025f7474cb82f318f17852d2d4b93d778dc1`

## 2. Pair profiles and permitted operations

| Pair profile | Invoice endpoint | Packing endpoint | Permitted command operations |
|---|---|---|---|
| `syn-m402-original-r1` | `dv-syn-iv-01`, version `1` | `dv-syn-pv-01`, version `1` | `O22`, `LINK_READ`, `O23` |
| `syn-m402-recheck-r1` | `dv-syn-iv-02`, version `2` | `dv-syn-pv-01`, version `1` | `O22`, `LINK_READ`, `O24` |

`O23` can never execute on the successor pair and `O24` can never execute on the original pair. Independent result-disclosure grants are restricted to the corresponding qualified command response; an execution grant never discloses a protected result.

`IV-02` is the qualified successor of `IV-01` only, under the approved WP-M4-01 synthetic successor lineage (L-073). `PV-01` remains the same exact version in both profiles, with one qualified `ScopeReviewCoverage` record shared only within this approved package. No committed Mapping A or Mapping B coverage, attestation or fixture is reused, rewritten or reinterpreted, and no S2 successor is qualified.

## 3. Source selectors and evidence boundary

For **each** exact endpoint above, the authored mapping binds only these structured JSON selectors:

- `/fields/item_description`
- `/fields/quantity`
- `/fields/uom`

The source fixtures are first-party fictional structured fixtures. They declare `source_file: NONE_NO_PDF_OR_IMAGE`; there is no original PDF, image, OCR output or independently extracted source evidence for this scenario. The expected-extraction artifacts are fixture expectations (`FIXTURE_EXPECTATION_NOT_REAL_EXTRACTION`), not actual extraction results. Accordingly, this attestation does not certify source-document authenticity, extraction accuracy, goods identity, physical contents, shipment identity, quantity correctness or quantity equality.

The approved expected outcome of `MATCHED` with empty differences is derived from 100 cartons recorded on each exact source version within `LOT-SYN-A`. It is a test expectation only. It does not establish that the assigned lines represent the same real shipment, and it creates no commercial, customs, banking, legal or compliance conclusion. Quantity equality is not a qualification of monetary equality or commercial correctness. Existing L-018 source and oracle qualification remains unchanged.

## 4. Purpose, scope and validity

- **Purpose:** `internal_synthetic_version_scope_link`, `internal_synthetic_demo_comparison`, `internal_synthetic_explicit_recheck` and the associated disposable test cases only.
- **Permitted scope:** `WP-M4-02_DISPOSABLE_POSTGRESQL_TEST_ONLY`.
- **Validity clock:** `TEST_RUN_EPOCH`.
- **Validity window:** `[run_epoch - 60 seconds, run_epoch + 900 seconds)` for each controlled disposable test run.
- **Currentness:** the attestation is usable only while the exact mapping and source digests remain unchanged, the attestation has not been superseded or revoked, and all separately required current scope, identity, membership, rights, coverage, provenance, hold and authority checks pass.
- **Failure behavior:** missing, conflicting, mismatched, stale, expired, superseded or revoked evidence must fail closed. No fallback, inheritance or permissive default is permitted, including from Mapping A, Mapping B or from the original pair to the successor pair.
- **Change control:** any change to the mapping bytes, any source version or digest, any assigned shipment/lot/line identifier, either pair profile, the permitted operations, or the approved selectors requires a new revision and a separate append-only decision. Revocation or supersession must be recorded as a separate append-only event; this record must not be rewritten.

## 5. Explicit exclusions — no implied authority

This attestation:

1. does **not** represent a real shipment, real parties, real goods or a verified commercial relationship;
2. does **not** constitute a cryptographic signature or independent external verification;
3. does **not** qualify real customer documents, personal data, commercial data or third-party data;
4. does **not** authorize external provider egress, public API activation, public disclosure, customer pilots, operational decisions, production use or deployment;
5. does **not** itself create or confirm a product-side `VersionScopeLink`, execute `O22`, `O23` or `O24`, grant `LINK_READ`, or authorize any protected product effect; each product effect requires its own current qualified authority at its own effect boundary;
6. does **not** commission live positive authority, live O35, or historical execution-evidence custody; these remain uncommissioned and fail-closed;
7. does **not** alter L-018, L-042, L-050, L-051, L-073 to L-076, the approved source fixtures, the R2 package bytes, the preserved drafts, or any prior ledger event;
8. does **not** broaden the approved command-response projection; the exact disclosure interpretation recorded in L-077 Section 7 is controlling.

The draft `WP-M4-02_MAPPING_ATTESTATION_R1.md` (raw SHA-256 `66e24e981d1bfebf3f54f4729b8b70efdf6356c7b1b50e6611af266ac3d79290`) remains preserved unchanged as a historical draft artifact. Its hash does **not** substitute for this issued record's hash. The fixture inventory and its recorded draft hash remain unchanged. This issued record is separate and is the controlling record of the Founder decision for this exact synthetic test attestation, and its own raw bytes are the attestation digest the product pins.

## 6. Decision and evidence status

**Decision:** `FOUNDER_MAPPING_ATTESTATION_APPROVED_FOR_SYNTHETIC_TEST_ONLY`  
**Mapping status:** Founder-attested for the exact bounded synthetic test purpose above; not a real-world or operational mapping verification.  
**GQ-02:** the eight exact R2 artifacts are qualified only for the L-077 disposable PostgreSQL test scope.  
**Human QA / independent review:** `NOT_PERFORMED — WAIVED_FOR_SCOPE` under L-045/W-002; this attestation is not represented as an independent review.  
**GQ-12:** `NOT_PERFORMED (not required under v1.1)`.

[Approval Ledger](APPROVAL_LEDGER.md) · [WP-M4-02 fixture qualification L-077](WP-M4-02_GQ02_QUALIFICATION_L-077.md) · [Preserved WP-M4-02 draft](WP-M4-02_MAPPING_ATTESTATION_R1.md)
