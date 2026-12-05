# WP-M4-02 — Founder GQ-02 fixture qualification (L-077)

**Decision:** `QUALIFIED_FOR_SCOPE`  
**Decision date:** 2026-12-05 (Africa/Cairo)  
**Issuer:** Mohamed Ayman (Founder / Backend Lead; accountable first-party synthetic test-fixture rights owner)  
**Plan:** A2 v1.2  
**Risk:** P0 / R3-PROTECTED-STATE  
**Qualified scope:** `WP-M4-02_DISPOSABLE_POSTGRESQL_TEST_ONLY`  
**Package reference:** `syn-m402-recheck-package-r1`  
**Baseline:** `globiqq/globiq-platform@826edb48df3da39b1c41d78b1d01499b81e55051` (PR #75 merge commit)

## 1. Founder decision

The Founder explicitly approves GQ-02 qualification of the eight exact R2 artifacts listed in Section 2, at their approved raw SHA-256 values and byte lengths, for first-party hand-authored fictional synthetic disposable PostgreSQL tests only.

The qualification checkpoint was satisfied by the independently reviewed R2 package. The Founder verified the archive `Globiq_WP-M4-02_Qualification_Review_R2.zip`, archive SHA-256 `110e4bd2a3f67cb31522f647efe86494bd9aa26c388895f2de10b474988fba68`, archive size 117602 bytes, containing 81952 raw artifact bytes across the eight artifacts. The earlier R1 package is superseded as a proposed review artifact and is **not** qualified. The review manifest contained in the archive is auxiliary review evidence, not an authorized repository artifact.

This record qualifies fixture bytes and the bounded test scope. The separate Founder mapping attestation is issued as L-078, and the scoped implementation GO is recorded as L-079.

## 2. Exact qualified artifact bytes

The following eight files are qualified only at these exact paths, byte lengths and raw SHA-256 digests:

| Repository path | Bytes | Raw SHA-256 |
| --- | --- | --- |
| `tests/integration/postgres/wp_m4_02/fixtures/shipment_line_mapping.json` | 5665 | `0dc06c0f03a427eec084338330dc025f7474cb82f318f17852d2d4b93d778dc1` |
| `tests/integration/postgres/wp_m4_02/fixtures/scope_review_evidence.json` | 9058 | `6389b91b4c19767336783830492e03ff3356bc6363de6a3a07619fa79f888646` |
| `tests/integration/postgres/wp_m4_02/fixtures/maker_review_authority.json` | 13231 | `af3cc56211da8d220ab189e0025d3d22517fe9c8b3ca12a4ab927a1d5fdc2fad` |
| `tests/integration/postgres/wp_m4_02/fixtures/link_recheck_authority.json` | 27051 | `124c7cf540f94755325a6a9b70e1ca87de2dae3ed08f47c5e38692c6552fae45` |
| `tests/integration/postgres/wp_m4_02/fixtures/o35_pair_coverage.json` | 6750 | `2b53ed9b688afa2e4d77232f047eb2c012a16d07334b49ced183065a487628a2` |
| `tests/integration/postgres/wp_m4_02/fixture_inventory.json` | 14851 | `be9bc991d4e37bcffff87dda5157353acb23e57a3a2e38a101425f33097c55c1` |
| `docs/10-backend-implementation/source-of-truth/WP-M4-02_MAPPING_ATTESTATION_R1.md` | 3012 | `66e24e981d1bfebf3f54f4729b8b70efdf6356c7b1b50e6611af266ac3d79290` |
| `docs/10-backend-implementation/source-of-truth/WP-M4-02_GQ02_QUALIFICATION.md` | 2334 | `9fb64dac338cf4379dee703d42c66cc1c98632ccd6a3ebf77d829a0187dcfa37` |

The last two files are **preserved draft artifacts**. They remain `PROPOSED / NOT_QUALIFIED` and `DRAFT — SEPARATE_FOUNDER_ATTESTATION_PENDING` in their own bytes, and their draft hashes do **not** substitute for the issued approval-record hashes. The product's M402 attestation digest is the raw SHA-256 of the issued record `WP-M4-02_MAPPING_ATTESTATION_R1_L-078.md`, never the preserved draft hash `66e24e98…`. Any change to one of the eight qualified files requires renewed GQ-02 qualification.

The inventory records the baseline `826edb48df3da39b1c41d78b1d01499b81e55051` and the R2 package revision note. It remains the pre-approval inventory snapshot; this decision is recorded separately and rewrites no fixture bytes, no preserved record and no prior ledger event.

## 3. Exact source dependencies

The package pins these exact source-version dependencies, which remain governed by their existing L-018 pins:

| Source fixture | Exact version | Raw SHA-256 |
| --- | --- | --- |
| `tests/fixtures/synthetic/invoice_pl/IV-01.content.json` | `dv-syn-iv-01`, version 1 | `1302f028f0fca6467d082422ae2e7e13f390b2227548bc1017059da438e87b26` |
| `tests/fixtures/synthetic/invoice_pl/IV-02.content.json` | `dv-syn-iv-02`, version 2 | `ed36d27597a2413a7548333059bec2b68e958ee9860c0e087d9435e4e5d1f963` |
| `tests/fixtures/synthetic/invoice_pl/PV-01.content.json` | `dv-syn-pv-01`, version 1 | `f40e5d173f197f84f920a21594bd2815756b2a6229561cde8cb9fefb7538f6da` |

The approved scenario oracle `tests/fixtures/synthetic/invoice_pl/scenarios.json` (`88b407ad6946f2fd79c2d73ecf095ef203b2bfebd4b6cd59907476cbb703580f`) is unchanged. L-077 does not modify or broaden L-018.

These artifacts are preserved byte-identically and are not qualified by this decision beyond their existing scope:

| Preserved record | Raw SHA-256 |
| --- | --- |
| `docs/10-backend-implementation/source-of-truth/WP-M3-07_MAPPING_ATTESTATION_R1.md` | `5c925c32f82f66f4c072d62a29691e4dde3f9ebff70c4d2c25ae266723ac6ce6` |
| `docs/10-backend-implementation/source-of-truth/WP-M3-07_MAPPING_ATTESTATION_S2_R1.md` | `21ee0ae584b581649a0e5736bbdbed7f1555907b73849e6e9eb19aecc9d32914` |
| `docs/10-backend-implementation/source-of-truth/WP-M3-07_MAPPING_ATTESTATION_S2_R1_L-051.md` | `67c4d590e2b883e98e822f0c13e4953e5996f207e9557f2002de38c20aa1d2da` |

## 4. Scenario facts — test oracle only

The pinned source fixtures are explicitly fictional and contain no PDF or image source (`source_file: NONE_NO_PDF_OR_IMAGE`). Their structured values record item description “Illustrative oranges, fresh”, quantity 100 and UOM `carton` on each of `dv-syn-iv-01`, `dv-syn-iv-02` and `dv-syn-pv-01`, all carrying the synthetic lot reference `LOT-SYN-A`.

The approved expected oracle, under the existing deterministic synthetic rule `demo_quantity_lot` / `demo-v0.1-not-qualified-for-trade`, is:

- Original pair `IV-01`/`PV-01`: `MATCHED`, empty differences, `CURRENT` at creation, reliance `UNKNOWN`.
- After qualified `IV-02` commitment: the original run remains immutable, its derived freshness becomes `STALE`, there is no inherited `IV-01` review or link, and no automatic comparison occurs.
- Explicit qualified `O24` on `IV-02`/`PV-01`: a distinct new `ComparisonRun`, `MATCHED`, empty differences, `CURRENT`, reliance `UNKNOWN`.

These are expected test values only. The outcome must be computed through the actual deterministic product rule; a seeded outcome is not acceptable. This expectation does not establish executed evidence, trade qualification, monetary equality or commercial correctness, and it is not proof that the assigned lines belong to the same real shipment.

## 5. Approved test-scope decisions

**A — Exact artifact scope and provenance.** The eight qualified files are first-party hand-authored fictional test material. Their use is limited to the named disposable PostgreSQL scope. No real personal, commercial or third-party source data, credentials, external rights assumptions or customer documents are qualified. The inventory's `fictional_trade_fields_definition` governs the per-artifact `contains_fictional_trade_fields` classification: structured source field values such as item description, quantity and UOM are fictional trade fields, while fictional shipment, lot, line, actor and scope references are identifiers.

**B — Mapping, pair profiles and operation separation.** The mapping describes the proposed fictional identifiers shipment `SYN-SHIP-M402-01`, lot `LOT-SYN-A`, invoice lines `SYN-INV-LINE-M402-01` and `SYN-INV-LINE-M402-02`, and packing line `SYN-PL-LINE-M402-01`. The line labels are Founder-assigned test constructs, not discovered source facts. The original pair `syn-m402-original-r1` permits `O22`, `LINK_READ` and `O23` only; the successor pair `syn-m402-recheck-r1` permits `O22`, `LINK_READ` and `O24` only. Only the `IV-01` to `IV-02` successor lineage is permitted. No existing Mapping A or Mapping B coverage is rewritten or reinterpreted, and no S2 successor is qualified.

**C — Scope-review evidence expectations.** The test inputs bind each exact source version to `/fields/item_description`, `/fields/quantity` and `/fields/uom`. Complete mapped-line coverage is required for every endpoint of a pair. Each exact document version carries exactly one `ScopeReviewCoverage` row under the existing `scope_review_one_per_version` constraint. `PV-01` version 1 is reviewed once under this package, and that single coverage row supports both pair profiles only because both profiles share this package's attestation, mapping and evidence digests and mapping revision. A field-only confirmation, one unreviewed endpoint, absent or stale field evidence, a wrong selector, line or digest, revoked review, superseded source, coverage bound to a foreign package, or any attempt to inherit the `IV-01` review for `IV-02` must not qualify coverage or create a link.

**D — Maker/reviewer independence.** Makers are independent from the qualified scope reviewer and from the link confirmer; a recorded maker of an endpoint can never be its reviewer or confirmer (S4-I10, S4-I13). The same independent Reviewer may perform both the exact-version scope review and the link confirmation; in this package `syn-m402-reviewer-confirmer` performs both roles and is one identity, not two. The `O24` requester is independently authorized for the exact current scope and need not be the historical scope reviewer or the historical link confirmer; historical attribution is proved from committed rows and receipts, so no historical actor needs to retain current rights. No identity-separation rule beyond these source-grounded maker-checker requirements is introduced or enforced.

**E — O35 pair coverage.** The O35 fixture is restricted to the disposable PostgreSQL runner. Its per-endpoint histories exercise synthetic clear, held and unavailable states. Only a complete current `CLEAR` history expects `VERIFIED_NO_HOLD`; held expects `HELD`; an unavailable or unreliable history expects `UNKNOWN`. Any `HELD` or `UNKNOWN` endpoint denies `O22`, `O23` and `O24` for that pair and never yields a positive current reliance. The expected O35 version revision is the approved per-endpoint version number, verified against the persisted exact version under the existing reliance lock: `IV-02` is version 2; `IV-01` and `PV-01` are version 1. Reviewer-only O35 semantics are unchanged, and live O35 remains uncommissioned and fail-closed.

**F — Independent execution and disclosure rights.** Execution authority and result-disclosure authority are separate, separately identified and separately revocable grants. Execution alone never discloses a protected result, a grant reference used for both execution and disclosure is invalid, and every grant is re-qualified at the effect boundary. The package provides independent `O23`/`O23_RESULT` grants on the original pair bound to the qualified Reviewer, and independent `O24`/`O24_RESULT` grants for both an actual Contributor requester and an actual Reviewer requester on the successor pair. The authenticated command requester is the recipient of that command's response in every scenario; there is no separate result-delivery operation and no implicit delivery to any other identity.

**G — Execute-only responses.** An execute-only request, holding a valid execution grant and no valid result-disclosure grant, is authorized to return only the non-disclosing committed acknowledgement and nothing else:

- `O23`: `{"representation":"COMPARISON_COMMITTED","disposition":"COMMITTED"}`
- `O24`: `{"representation":"RECHECK_COMMITTED","disposition":"COMMITTED"}`

No prior or new protected identifier, outcome, freshness, reliance, difference, value or count is returned without current independent disclosure qualification.

**H — Negative cases and fail-closed behavior.** The artifacts are qualified to exercise their recorded denials, including the eighteen recorded link and recheck variations and the recorded mapping, scope-review and maker variations. These cover missing or revoked execution and disclosure grants, revocation at effect time, a shared execute-and-disclose reference, a foreign-actor disclosure grant, no alternate recipient, insufficient operational role, admin-only grants, cross-tenant and cross-case use, changed revision or scope, `O23` on the recheck pair, `O24` on the original pair, an old version-1 link used for version 2, and wrong lot, line, cross-profile line and foreign-predecessor lineage. No permissive fallback is authorized.

**I — Exact scope, validity and no inheritance.** Test evidence must remain bound to the exact artifact bytes, source versions and digests, revisions, actor, membership and scope. The approved test validity window is `[run_epoch - 60 seconds, run_epoch + 900 seconds)`; missing, conflicting, mismatched, stale, expired, superseded or revoked evidence fails closed. No prior milestone's evidence automatically qualifies this package, and the original pair's evidence never qualifies the successor pair. Any future revocation or supersession requires a separate append-only record.

## 6. Mandatory disclosure audit

Both `O23_RESULT` and `O24_RESULT` require mandatory disclosure auditing. The committed command audit alone is **not** sufficient evidence of every later disclosure.

For each protected disclosure the product must qualify the current recipient and the exact nested field rights; bind the actual disclosure grant reference, policy and rights revisions, recipient, purpose and exact committed result to the required audit evidence; commit the mandatory audit before returning protected information; re-evaluate rights and applicable audit requirements on replay; and deny disclosure if the required audit evidence cannot be established.

The audit must use the existing approved audit primitives and contract. No invented database field, weakened audit constraint, forged grant attribution, or substitution of ordinary logging for mandatory audit is authorized. No additional `ComparisonRun` effect and no duplicate original command receipt may be created merely to audit a disclosure: exactly one correctly qualified command receipt is preserved per committed comparison effect, and any separate disclosure-audit representation must be distinguishable from the original execution effect and compatible with the existing receipt cardinality checks.

## 7. Exact disclosure interpretation — controlling

The R2 narrative describes nested fields more broadly than the existing `project()` representation. The Founder explicitly limits the approved command-response projection to the following existing semantics:

| Field | Approved content |
| --- | --- |
| `representation` | the fixed existing representation |
| `comparison_id` | the exact authorized committed run reference |
| `source_versions` | exactly the two authorized version references, in invoice/packing order; no additional version-number fields |
| `link_confirmation_id` | the exact authorized committed link reference |
| `scope` | only `lot_ref`, bound to the qualified lot |
| `comparison_outcome` | the computed qualified synthetic outcome |
| `freshness` | the qualified derived current state |
| `current_reliance` | `UNKNOWN` |
| `differences` | only qualified quantity-rule differences, with the existing permitted `field`, `invoice_value`, `packing_value` and `uom` semantics |

The accepted positive M402 scenario has empty differences. Underlying source selectors and exact version numbers remain mandatory qualification facts, **not** additional disclosed fields.

This issued-record clarification restricts and resolves the R2 narrative against the existing projection. It does **not** authorize a new DTO, a public surface, or broader disclosure. If a conflict remains with the governing source contracts, or if the exact R2 grants cannot be safely qualified under this interpretation, implementation must stop rather than silently broaden them.

## 8. Explicit exclusions

L-077 does **not**:

- qualify the preserved drafts as issued approvals, or allow a draft hash to serve as an issued approval-record hash;
- qualify the superseded R1 package or the auxiliary review manifest as repository artifacts;
- qualify Mapping A, Mapping B, their attestations, prior fixtures or existing committed coverage for any new purpose, or change them in any way;
- qualify an S2 successor or any lineage other than `IV-01` to `IV-02`;
- commission live positive authority, live O35, or historical execution-evidence custody;
- authorize a public API surface, a new or broadened DTO, frontend work, a schema change, a migration, or a change to any accepted fixture bytes;
- authorize real customer documents or data, third-party data, external provider egress, operational commercial decisions, customer pilots, demo release, production or deployment;
- authorize WP-M4-03 or any later Work Package, milestone-level M4 closure, or release authority;
- change L-018, L-042, L-045, L-050, L-051, L-068 to L-076, or any prior fixture, source or decision record.

## 9. Verification and human-role disposition

PR [#75](https://github.com/globiqq/globiq-platform/pull/75) merged to main as `826edb48df3da39b1c41d78b1d01499b81e55051`, with WP-M4-01 accepted under L-073 to L-076. Post-merge, the Backend Harness run [47494772047](https://github.com/globiqq/globiq-platform/actions/runs/47494772047) and the Docs Integrity run [47494772083](https://github.com/globiqq/globiq-platform/actions/runs/47494772083) passed.

Those checks establish the merged baseline state only. They are not WP-M4-02 execution evidence. WP-M4-02 product tests are `NOT_RUN` at this qualification decision; fixture qualification alone is never execution evidence.

Human QA / independent review is `NOT_PERFORMED — WAIVED_FOR_SCOPE` under L-045/W-002. No independent human review is claimed. GQ-12 is `NOT_PERFORMED (not required under v1.1)`. Automated tests, hosted PostgreSQL proofs, mutation checks, migration checks, source pins, security assertions and all mandatory final-head CI remain mandatory for the authorized implementation. A local database result of `BLOCKED_ENV` is never a product pass.

**Current disposition:** WP-M4-02 GQ-02 is `QUALIFIED_FOR_SCOPE` for the eight exact R2 artifacts and disposable PostgreSQL tests only. The separate Founder mapping attestation is issued as [L-078](WP-M4-02_MAPPING_ATTESTATION_R1_L-078.md). The scoped implementation GO is recorded as L-079. Product tests remain `NOT_RUN` until actually executed. No operational, commercial, pilot, release or production authority is granted.

[Approval Ledger](APPROVAL_LEDGER.md) · [Founder mapping attestation L-078](WP-M4-02_MAPPING_ATTESTATION_R1_L-078.md) · [Preserved qualification draft](WP-M4-02_GQ02_QUALIFICATION.md) · [Preserved attestation draft](WP-M4-02_MAPPING_ATTESTATION_R1.md)
