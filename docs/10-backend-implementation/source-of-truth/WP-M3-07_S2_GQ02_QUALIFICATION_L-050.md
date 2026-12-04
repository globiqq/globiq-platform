# WP-M3-07 S2 — Founder GQ-02 fixture qualification (L-050)

**Decision:** \`QUALIFIED_FOR_SCOPE\`  
**Decision date:** 2026-12-04 (Africa/Cairo)  
**Issuer:** Mohamed Ayman (Founder / Backend Lead; accountable first-party synthetic test-fixture rights owner)  
**Plan:** A2 v1.2  
**Risk:** P0 / R3-PROTECTED-STATE  
**Qualified scope:** \`WP-M3-07_S2_DISPOSABLE_POSTGRESQL_TEST_ONLY\`  
**Baseline:** \`globiqq/globiq-platform@4a706d2912a7524d7c7598d107f9070df61b4811\` (PR #59 merge commit)

## 1. Founder decision

The Founder explicitly approves GQ-02 qualification of the five exact S2 fixture files listed in Section 2, at their inventory-pinned raw SHA-256 values, for first-party synthetic disposable PostgreSQL tests only.

The recorded Founder instruction is:

> أوافق رسميًا على WP-M3-07 S2 GQ-02 Qualification ضمن النطاق والقيود المحددة، دون منح Mapping أو Implementation Authority.

This is a fixture-and-test-scope qualification only. It does **not** approve Mapping B, issue the S2 mapping attestation, authorize BE-M06/B2 or O22/B3 implementation, commission live O35, or grant operational, customer, public, production or deployment authority.

## 2. Exact qualified fixture bytes

The following five files are qualified only at these exact paths, fixture IDs and raw SHA-256 digests:

| Repository path | Fixture ID | Raw SHA-256 |
| --- | --- | --- |
| \`tests/integration/postgres/wp_m3_07/fixtures/s2/link_authority.json\` | \`wp-m3-07-s2-link-authority-v1\` | \`3be1aa51b41691f45ca26238521ee9544e8e2aee910b917c67500a7ee026987c\` |
| \`tests/integration/postgres/wp_m3_07/fixtures/s2/maker_review_authority.json\` | \`wp-m3-07-s2-maker-review-authority-v1\` | \`42b15632e645f2ab776b8332a7723eca2d1ab899be37b9093e767735d2d4ebe9\` |
| \`tests/integration/postgres/wp_m3_07/fixtures/s2/o35_pair_coverage.json\` | \`wp-m3-07-s2-o35-pair-coverage-v1\` | \`9e980e90486aa01f54893cb53fca020097ab6f83c152de8e0dbd2b3b149ea636\` |
| \`tests/integration/postgres/wp_m3_07/fixtures/s2/scope_review_evidence.json\` | \`wp-m3-07-s2-scope-review-evidence-v1\` | \`8b507a3ad378411ce38e4e0e9c5569fc051940215808a02b55b0c39dc35b9938\` |
| \`tests/integration/postgres/wp_m3_07/fixtures/s2/shipment_line_mapping.json\` | \`wp-m3-07-s2-shipment-line-mapping-v1\` | \`a9d4b00686ac7704637b6f9a9b659cfa1b48d0785211ecdc49211586cee3c636\` |

The source inventory is \`tests/integration/postgres/wp_m3_07/fixtures/s2/fixture_inventory_s2.json\`, whose recorded B1 baseline is \`5dbe661ff827ccb67aca9e38a21ff621d298740c\`. It remains the original pre-approval inventory snapshot; this decision is recorded separately and does not rewrite that snapshot or any fixture bytes. Any change to one of the five qualified files requires renewed GQ-02 qualification.

## 3. Exact source and oracle dependencies

The inventory pins these S2 source-version dependencies:

| Source fixture | Exact version | Raw SHA-256 |
| --- | --- | --- |
| \`tests/fixtures/synthetic/invoice_pl/IV-03.content.json\` | \`dv-syn-iv-03\`, version 1 | \`b5c551a4074d52f321a4f189c06ee31a6748c999576e98cd288c67ef295f1544\` |
| \`tests/fixtures/synthetic/invoice_pl/PV-03.content.json\` | \`dv-syn-pv-03\`, version 1 | \`9c2462c4c73c946321174179a77d9ccdc2bdc983fd6ad25df96d7599f77ab13d\` |

The inventory also pins the existing reference oracles:

| Reference oracle | Raw SHA-256 |
| --- | --- |
| \`tests/fixtures/synthetic/invoice_pl/IV-03.expected_extraction.json\` | \`0d67ff73b2a4fb7d32b62e428d16ec846f627180147063352e3efe50a08aaf98\` |
| \`tests/fixtures/synthetic/invoice_pl/PV-03.expected_extraction.json\` | \`ea5ce0a626ea4e88dcdaa28d01bfca03d0fcc4260589fa426d12c9c338692f1a\` |
| \`tests/fixtures/synthetic/invoice_pl/scenarios.json\` | \`88b407ad6946f2fd79c2d73ecf095ef203b2bfebd4b6cd59907476cbb703580f\` |

These source and oracle files remain governed by their existing L-018 pins. L-050 does not modify or broaden L-018.

## 4. S2 scenario facts — test oracle only

The pinned source fixtures are explicitly fictional and contain no PDF or image source (\`source_file: NONE_NO_PDF_OR_IMAGE\`). Their structured values describe:

- Invoice \`dv-syn-iv-03\`: item description “Illustrative oranges, fresh”; quantity 100; UOM \`carton\`.
- Packing List \`dv-syn-pv-03\`: the same item description; quantity 110; UOM \`carton\`.
- Both source fixtures carry the synthetic lot reference \`LOT-SYN-A\`.

The reference oracle expects S2 to produce \`POTENTIAL_DISCREPANCY\`, with freshness \`CURRENT\` and current reliance \`UNKNOWN\`. The oracle also states \`review_status: NOT_PERFORMED\`, \`link_status: NOT_CONFIRMED\`, and \`extraction_basis: FIXTURE_EXPECTATION_NOT_REAL_EXTRACTION\`.

These are expected test values only. They are not the result of an executed product comparison, not proof that the two assigned lines belong to the same real shipment, and not a commercial, customs, bank, legal or compliance decision.

## 5. Approved test-scope decisions

**A — Exact fixture scope and provenance.** The five qualified files are first-party hand-authored fictional test material. Their use is limited to the named disposable PostgreSQL scope. No real personal, commercial or third-party source data, credentials, external rights assumptions or customer documents are qualified.

**B — Mapping fixture is test input, not an attestation.** The S2 mapping fixture describes the proposed fictional identifiers shipment \`SYN-SHIP-M307-03\`, lot \`LOT-SYN-A\`, Invoice line \`SYN-INV-LINE-03\` and Packing List line \`SYN-PL-LINE-03\`. The line labels are assigned test constructs, not discovered source facts. Qualifying the fixture bytes authorizes testing validation and denial behavior against this input; it does not attest or qualify the asserted relationship. Mapping B remains \`PROPOSED / NOT_QUALIFIED\`.

**C — Scope-review evidence expectations.** The test inputs bind the exact source versions to \`/fields/item_description\`, \`/fields/quantity\` and \`/fields/uom\` on each endpoint. Complete mapped-line coverage is required for both endpoints. A field-only confirmation, one unreviewed endpoint, absent or stale field evidence, ambiguous/unsupported required values, a wrong selector/line/digest, revoked review, or superseded source must not qualify coverage or create a new link. A mandatory NOT_APPLICABLE quantity yields \`COVERAGE_UNQUALIFIED_NO_DISCREPANCY\`, not a discrepancy.

**D — Maker/reviewer independence.** The test inputs include separate Invoice and Packing List Maker Sets and a fictional Reviewer. The maker of either exact version, including another account alias for the same fictional person, must be denied as reviewer/confirmer. Missing or incomplete Maker Sets, unknown/conflicting or stale identity, revoked qualification, absent/revoked review authority and inactive membership must fail closed.

**E — O35 pair coverage.** The O35 fixture is restricted to the disposable PostgreSQL runner. Its paired histories exercise synthetic clear, held, unavailable, incomplete, history-gap, revoked, expired and stale states for each exact endpoint. Only the synthetic complete CLEAR test history expects \`VERIFIED_NO_HOLD\`; held expects \`HELD\`; unavailable or unreliable histories expect \`UNKNOWN\`. This does not commission or qualify the live O35 authority source. Live O35 remains uncommissioned and fail-closed.

**F — Rights and disclosure.** The fixture separates O22 from LINK_READ. Each test grant is bound to its exact fictional actor, person, membership, role, pair, source versions, mapping/attestation references, current coverage and provenance/hold revisions, policy/scope/rights revisions, purpose, expiry and revocation state. Missing O22 authority means no protected effect; missing LINK_READ means no protected disclosure. The presence of a grant-shaped fixture is not itself live or product authorization. The issuer assignment and mapping attestation remain pending.

**G — Negative cases and fail-closed behavior.** The fixtures are qualified to exercise their recorded denials, including missing grants, forged actor, wrong pair or tenant, wrong mapping/attestation, scope or policy revision drift, expired/revoked rights, maker-checker conflicts, same-person aliases, missing/incomplete Maker Sets, stale or revoked identity, incomplete/stale scope evidence, superseded source versions and unavailable/revoked/expired/stale O35 facts. No permissive fallback is authorized.

**H — Exact scope, validity and no inheritance.** Test evidence must remain bound to the exact fixture bytes, source versions and digests, revisions, actor/membership and scope. The fixture's proposed test validity window is \`[run_epoch - 60 seconds, run_epoch + 900 seconds)\`; missing, conflicting, mismatched, stale, expired, superseded or revoked evidence fails closed. S1 evidence does not automatically qualify S2. Preserve prior history; any future revocation or supersession requires a separate append-only record.

## 6. Explicit exclusions

L-050 does **not**:

- approve or issue \`syn-m307-mapping-attestation-s2-r1\`;
- qualify Mapping B or the S2 shipment/lot/line relationship;
- approve the draft \`WP-M3-07_MAPPING_ATTESTATION_S2_R1.md\` (inventory-pinned raw SHA-256 \`21ee0ae584b581649a0e5736bbdbed7f1555907b73849e6e9eb19aecc9d32914\`); it remains \`DRAFT — SEPARATE_FOUNDER_ATTESTATION_PENDING\`;
- grant B2 / BE-M06 or B3 / O22 implementation authority;
- authorize a product-side O22 or LINK_READ effect, or allow S2 to be persisted as a qualified product link;
- authorize O23 to persist a comparison against S2 before the exact S2 link and scope are separately qualified and the applicable implementation gates are approved;
- commission live O35 or any live issuer/authority adapter;
- authorize real customer documents/data, third-party data, external provider egress, public routes, operational commercial decisions, customer pilots, production or deployment;
- change L-018, L-041, L-042, L-043, L-044, L-045, L-046, L-047, L-048 or L-049, or any prior fixture, source or decision record.

## 7. Verification and human-role disposition

PR [#59](https://github.com/globiqq/globiq-platform/pull/59) merged to main as \`4a706d2912a7524d7c7598d107f9070df61b4811\`. On the merge ref, the Backend Harness run [47277648163](https://github.com/globiqq/globiq-platform/actions/runs/47277648163) passed, Docs Integrity run [47277648144](https://github.com/globiqq/globiq-platform/actions/runs/47277648144) passed, and the \`postgres-fixture-publication-guard\` job [144855213197](https://github.com/globiqq/globiq-platform/actions/runs/47277648163/job/144855213197) passed.

Those checks establish the merged fixture-publication/regression state only. They do not mean S2 product tests were executed. WP-M3-07 S2 product tests remain \`NOT_RUN\` at this qualification decision.

Human QA / independent review is \`NOT_PERFORMED — WAIVED_FOR_SCOPE\` under L-045/W-002. No independent human review is claimed. Automated tests, PostgreSQL proofs, migration checks, source pins, security assertions and CI remain mandatory for any separately authorized implementation.

## 8. Next required decisions

1. **Separate Founder mapping attestation:** review and, only if explicitly approved, issue \`syn-m307-mapping-attestation-s2-r1\` against the exact mapping B bytes, exact IV-03/PV-03 source versions and digests, all six source selectors, assigned shipment/lot/line identifiers, accountable issuer, revision, purpose, validity and first-party fictional test-only limitations. The attestation must state that it is neither a cryptographic signature nor external shipment verification. Until then, Mapping B remains unqualified.
2. **Separate B2 GO:** only after the mapping attestation is separately approved, decide whether to authorize the bounded BE-M06 S2 implementation and disposable PostgreSQL tests.
3. **B2 execution evidence:** execute the authorized tests and record actual results; fixture qualification alone is not execution evidence.
4. **Separate B3 GO:** only after the BE-M06 prerequisite is implemented and its required evidence is accepted, decide whether to authorize S2 O22 / LINK_READ implementation and tests.
5. **Later O23 S2 use:** require the exact qualified S2 link/scope and the applicable separate implementation authorization. No S1 evidence inheritance.

**Current disposition:** S2 GQ-02 is \`QUALIFIED_FOR_SCOPE\` for the five exact fixture files and disposable PostgreSQL tests only. Mapping B is not qualified. B2/B3 implementation is not authorized. Product tests are \`NOT_RUN\`. No operational or production authority is granted.
