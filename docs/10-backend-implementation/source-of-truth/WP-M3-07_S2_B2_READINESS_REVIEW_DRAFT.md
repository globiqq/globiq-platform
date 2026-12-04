# WP-M3-07 S2 — B2 / BE-M06 readiness review

**Status:** `DRAFT — READINESS REVIEW ONLY — SEPARATE FOUNDER B2 GO PENDING`  
**Review date:** 2026-12-04 (Africa/Cairo)  
**Repository baseline:** `globiqq/globiq-platform@fcf655a27a760f090a3ae8b8a815447541fe970f`  
**Scope under review:** `WP-M3-07_S2_DISPOSABLE_POSTGRESQL_TEST_ONLY`  
**Prior qualification:** L-050  
**Mapping attestation:** L-051 / `syn-m307-mapping-attestation-s2-r1`  
**Prior S1 B2 implementation authorization:** L-043 (IV-01/PV-01 only; not inherited by S2)

> This document records a technical readiness assessment and a proposed execution boundary. It is not a Founder B2 GO, does not authorize implementation or product tests, and does not change any source, fixture, prior decision, or approval record.

## 1. Executive disposition

**Readiness result: `CONDITIONALLY_READY_FOR_SEPARATE_FOUNDER_B2_GO`.**

The two prerequisite decisions required by L-050 are now present:

1. L-050 qualifies the five exact S2 fixture files for disposable PostgreSQL testing only.
2. L-051 separately attests Mapping B for the exact first-party fictional test relationship, exact source versions, digests and six selectors.

The existing BE-M06 implementation and migration are already present and were verified for S1. The remaining work is a bounded S2 test adaptation and dedicated disposable PostgreSQL evidence. S2 product tests remain `NOT_RUN`.

**No B2 GO exists for S2.** L-043 is explicitly limited to IV-01/PV-01. L-051 approves the mapping attestation only; it does not authorize BE-M06/B2 implementation. A separate Founder decision must be recorded before the S2 runner or S2 product tests are executed.

## 2. Verified S2 evidence and exact pins

### 2.1 Governing decisions

- **L-050:** `QUALIFIED_FOR_SCOPE` for the five exact files below, only under `WP-M3-07_S2_DISPOSABLE_POSTGRESQL_TEST_ONLY`. The dated record is [WP-M3-07 S2 GQ-02 qualification L-050](WP-M3-07_S2_GQ02_QUALIFICATION_L-050.md).
- **L-051:** `FOUNDER_MAPPING_ATTESTATION_APPROVED_FOR_SYNTHETIC_TEST_ONLY`. The issued record is [WP-M3-07 S2 Mapping B attestation L-051](WP-M3-07_MAPPING_ATTESTATION_S2_R1_L-051.md), raw SHA-256 `67c4d590e2b883e98e822f0c13e4953e5996f207e9557f2002de38c20aa1d2da`.
- The original [S2 mapping-attestation draft](WP-M3-07_MAPPING_ATTESTATION_S2_R1.md) and the original S2 fixture inventory remain unchanged historical snapshots.
- The fixture inventory's internal `PROPOSED / NOT_QUALIFIED` label is retained as part of its pre-approval snapshot. L-050 is the separate qualification decision; do not rewrite the inventory to simulate an approval.
- The S2 mapping fixture's internal `PROPOSED_NOT_SIGNED` label is also preserved. L-051 is the separate issued attestation record and controlling Founder decision for this exact test scope.

### 2.2 Five qualified S2 fixture files

| Fixture | Fixture ID | Raw SHA-256 |
|---|---|---|
| `fixtures/s2/link_authority.json` | `wp-m3-07-s2-link-authority-v1` | `3be1aa51b41691f45ca26238521ee9544e8e2aee910b917c67500a7ee026987c` |
| `fixtures/s2/maker_review_authority.json` | `wp-m3-07-s2-maker-review-authority-v1` | `42b15632e645f2ab776b8332a7723eca2d1ab899be37b9093e767735d2d4ebe9` |
| `fixtures/s2/o35_pair_coverage.json` | `wp-m3-07-s2-o35-pair-coverage-v1` | `9e980e90486aa01f54893cb53fca020097ab6f83c152de8e0dbd2b3b149ea636` |
| `fixtures/s2/scope_review_evidence.json` | `wp-m3-07-s2-scope-review-evidence-v1` | `8b507a3ad378411ce38e4e0e9c5569fc051940215808a02b55b0c39dc35b9938` |
| `fixtures/s2/shipment_line_mapping.json` | `wp-m3-07-s2-shipment-line-mapping-v1` | `a9d4b00686ac7704637b6f9a9b659cfa1b48d0785211ecdc49211586cee3c636` |

The S2 source dependencies are the exact version-1 structured fixtures:

| Endpoint | Source version | Raw source SHA-256 | Byte count |
|---|---|---|---:|
| Commercial Invoice | `dv-syn-iv-03` / `IV-03-content` | `b5c551a4074d52f321a4f189c06ee31a6748c999576e98cd288c67ef295f1544` | 2,255 |
| Packing List | `dv-syn-pv-03` / `PV-03-content` | `9c2462c4c73c946321174179a77d9ccdc2bdc983fd6ad25df96d7599f77ab13d` | 2,255 |

The mapping assertion is exactly:

- Mapping: `syn-m307-mapping-b`, revision `1`
- Attestation: `syn-m307-mapping-attestation-s2-r1`
- Fictional shipment / lot: `SYN-SHIP-M307-03` / `LOT-SYN-A`
- Invoice line: `SYN-INV-LINE-03`
- Packing List line: `SYN-PL-LINE-03`
- Selectors on **each** exact endpoint: `/fields/item_description`, `/fields/quantity`, `/fields/uom`

These are Founder-assigned test labels, not source-discovered line identities. Shared PO, party names, lot, description or quantity do not independently establish the mapping.

### 2.3 S2 field expectations

The exact B2 review scope is three fields per endpoint:

| Field | Invoice IV-03 | Packing List PV-03 |
|---|---|---|
| `item_description` | `Illustrative oranges, fresh` | `Illustrative oranges, fresh` |
| `quantity` | `100` | `110` |
| `uom` | `carton` | `carton` |

All six expected fields are `PRESENT`, and the expected disposition is `CONFIRMED_WITHOUT_CORRECTION`. The expected deterministic `mock-syn-v1` result digests in the S2 scope-review fixture are:

- Invoice: `cde824041ad7bcc079119cb49e2da1e5db8e1ac554b92ad87f1cdd1f369092d0`
- Packing List: `813fc27f35eb695477474521a7656ba286ea9da5da2543d5966f850b0ca84d61`

These values were independently recomputed from the exact structured fixture fields using the existing mock result-payload contract. This is deterministic synthetic fixture processing, **not OCR or extraction from an original PDF/image**. Both S2 source fixtures declare `NONE_NO_PDF_OR_IMAGE`; the expected-extraction artifacts remain fixture expectations, not evidence of real extraction.

## 3. Existing BE-M06 implementation baseline

S1 BE-M06 was implemented in [PR #56](https://github.com/globiqq/globiq-platform/pull/56), merged as `16957c76b738da5186c2810795c1c306503bbf48`. Its dedicated disposable PostgreSQL suite passed **13/13**; Membership passed **9/9**; the migration proof and the 22-check Backend Harness passed. L-043 authorized that implementation only for IV-01/PV-01.

The existing product service is structurally reusable:

- `scope_review.py` validates the exact document version, mapped line, current attempt and three exact candidates; it requires current Maker/Reviewer, mapping, rights, evidence and O35 facts; it performs the coverage, audit and receipt effects transactionally.
- `ScopeReviewCoverage` and `ScopeReviewFieldDecision` are exact-version, append-only records.
- Migration `0013_scope_review` already provides the required models, composite scope constraints, three-field completeness enforcement and populated-history reversal protection.
- No new schema migration is presently indicated for S2. Migration drift and clean-apply/reverse/reapply/populated-reversal proofs must still run in the S2 verification path.

The current authority seam is intentionally uncommissioned: `scope_review_authority.qualified_facts()` returns `None`. It must remain that way outside the disposable test process.

## 4. Current S1-only test boundaries and S2 adaptation required

The following are concrete S1-only assumptions that prevent the current S1 test runner from proving S2 without a dedicated adaptation:

1. **Authority pins:** `scope_review_authority.py` currently pins the S1 attestation, mapping and evidence digests, and `ENDPOINT_LINES` contains only IV-01/PV-01.
2. **Test cases:** `scope_review_cases.py` creates IV-01/PV-01 and its positive assertion expects quantity 100 on both endpoints. S2 must assert 100 for IV-03 and 110 for PV-03.
3. **Runner qualification:** `tests/integration/postgres/wp_m3_07/run.py` validates the L-041/L-042/L-043 S1 pins and S1 inventory. It does not validate L-050/L-051 or the S2 inventory and fixture set.
4. **CI:** `.github/workflows/backend-harness.yml` has `product-scope-review` for S1 but no dedicated S2 scope-review job.
5. **Synthetic extraction allowlist:** `staging.py` does not include IV-03/PV-03 in `EXTRACTION_FIXTURES`. The existing extraction test deliberately asserts that `intake.start("IV-03", family="COMMERCIAL_INVOICE")` returns 404. This is an existing guard and must not be widened as part of B2.

### Required isolation design

Use a **dedicated S2 disposable runner and S2 test class**, separate from the S1 runner:

- Add a S2-specific runner (proposed path: `tests/integration/postgres/wp_m3_07/run_s2.py`) and S2 test cases (proposed path: `tests/integration/postgres/wp_m3_07/scope_review_cases_s2.py`).
- Before any test-only authority is supplied, the runner must verify the exact L-050 fixture pins, L-051 attestation raw digest and ledger entry, all six mapping selectors, the IV-03/PV-03 L-018 source pins, and the cross-fixture dependencies. It must fail closed on any mismatch.
- The S2 runner may install IV-03/PV-03 into the in-memory `EXTRACTION_FIXTURES` adapter **inside that isolated process only**, so the existing deterministic `mock-syn-v1` source-verification and candidate pipeline can be exercised against the exact structured JSON bytes. Do not edit `staging.py`, do not widen the committed intake allowlist, and do not weaken or remove the existing IV-03 404 test.
- After verifying L-051, the disposable runner may supply the exact S2 endpoint-line and mapping/attestation/evidence constants to the test adapter in memory. The committed runtime authority must remain uncommissioned and return no qualified facts.
- Reuse the existing disposable PostgreSQL lifecycle and migration proof. Add a dedicated `product-scope-review-s2` CI job that runs only the S2 BE-M06 suite.
- Verify all five L-050 fixture hashes as a set, but do not consume `link_authority.json` as a B2 input. It is reserved for the later B3/O22 gate.
- The test adapter must label all S2 extraction outputs as deterministic synthetic/mock fixture processing. It must not claim PDF/OCR extraction or source-document authenticity.
- Preserve the S2 scope-review fixture's `policy_status: NOT_APPROVED` and `evidence_issuer_ref: PROPOSED_SYNTHETIC_EVIDENCE_CUSTODIAN`. These are fixture placeholders, not approved live policy or a commissioned issuer. Any B2 GO must authorize only a disposable, run-bound synthetic facts adapter for this exact test scope; it must not promote or rewrite either fixture value.

This design keeps the S1 runner and product intake guard intact while exercising the existing BE-M06 transaction and database invariants for the exact S2 sources and Mapping B.

## 5. Proposed B2 implementation scope after separate GO

**Allowed only after a separate Founder B2 GO:**

- S2-only disposable test runner and test cases.
- S2 pin/attestation/fixture validation.
- Test-only in-memory authority and extraction-fixture adapters described above.
- Dedicated CI job `product-scope-review-s2`.
- Documentation of actual S2 execution results and any verified deviations.
- Reuse of migration `0013_scope_review` with migration drift, clean apply, empty reverse/reapply and populated-history reversal checks.

### B2 acceptance evidence

The S2 suite must prove, on the exact current IV-03 and PV-03 versions:

1. One immutable `ScopeReviewCoverage` record and exactly three immutable field decisions per endpoint, with the expected values above and no correction.
2. Current and complete separate Invoice and Packing Maker Sets, an independent Reviewer/Confirmer who is not any Maker in either set, exact membership/identity revisions, current rights and bounded validity.
3. Exact Mapping B attestation and source digests; wrong endpoint, digest, selector, line, shipment/lot, stale, expired, revoked, ambiguous or superseded mapping facts fail closed.
4. Each endpoint's own O35 `VERIFIED_NO_HOLD` history is required. `HELD` and each `UNKNOWN` state (unavailable, incomplete, history gap, revoked, expired or stale) must deny coverage.
5. Missing, ambiguous, unsupported, stale or `NOT_APPLICABLE` mandatory field evidence creates no coverage. `NOT_APPLICABLE` is not converted into a discrepancy.
6. Field-only review does not qualify mapped-line coverage; no cross-version inheritance is allowed. Superseding either the Invoice or Packing List prevents new coverage for the historical version.
7. Atomic effect/audit/receipt behavior, rollback on receipt/audit failure, idempotent replay, conflicting replay denial, independent-connection serialization, and effect-time authority requalification.
8. Database constraints enforce exact scope, complete three-field decisions and append-only runtime restrictions. Source fixtures remain byte-identical.

The expected positive B2 output is **two independent endpoint coverage records and six field decisions total**, with the corresponding audit/receipt records. B2 must not create a `VersionScopeLink` or perform any O22/LINK_READ effect. The S2 comparison outcome (`POTENTIAL_DISCREPANCY`) is not a B2 decision and must not be produced or interpreted by this work package.

The S2 fixture variation `ONE-ENDPOINT-UNREVIEWED` is a later pair-link gate and belongs to B3/O22, not B2. It must not be used to pull O22 into this authorization.

## 6. Explicit exclusions and preserved controls

B2 S2 does **not** authorize:

- O22 / B3, `VersionScopeLink`, `LINK_READ`, public routes or link disclosure;
- O23 comparisons or any discrepancy/commercial/customs/bank/compliance conclusion;
- live O35, a live issuer, delegated authority, or operational human review;
- real customer documents, personal data, commercial data, third-party data, external provider egress, pilots, production or deployment;
- changing L-018 sources/oracles, L-050 fixtures, L-051 attestation, the S2 inventory, the historical S2 draft or prior ledger entries.

Preserve the current Membership reset exactly. Do not add `CASCADE`, do not change its assertions, and do not alter the existing additive table list (`identity_versionscopelink`, `identity_scopereviewfielddecision`, `identity_scopereviewcoverage`) under this B2 scope.

Human QA / independent review remains `NOT_PERFORMED — WAIVED_FOR_SCOPE` under L-045/W-002. No independent human review is claimed. Automated tests, security assertions, migration proofs and CI remain mandatory.

## 7. Baseline verification and commands

- Current main baseline: `fcf655a27a760f090a3ae8b8a815447541fe970f`.
- Latest main CI at review time: **24/24 checks passed**, including Docs Integrity and the fixture-publication guard.
- Existing S1 B2 suite: **13/13** passed on PR #56; this is regression evidence for S1, not S2 execution evidence.
- S2 product tests: `NOT_RUN`.

Proposed S2 command after a separate GO and implementation:

```bash
python tests/integration/postgres/wp_m3_07/run_s2.py \
  --run-id "${GITHUB_RUN_ID}_${GITHUB_RUN_ATTEMPT}"
```

The dedicated CI job should use the existing pinned CPython 3.12 x86_64 environment, hash-locked product wheels and disposable PostgreSQL lifecycle. It must publish test counts, migration proof, no-egress result and cleanup status. The command above is a proposed future command, not an executed command.

## 8. Decision gate

**Current state:**
- L-050: satisfied.
- L-051: satisfied.
- Existing generic BE-M06 implementation and migration: present; S1 evidence passed.
- S2 runner, S2 tests and S2 CI job: not yet implemented.
- Separate S2 B2 Founder GO: **PENDING**.
- S2 product tests: **NOT_RUN**.

A separate Founder decision (the next append-only ledger event, expected to follow L-051) must authorize only:

`BE-M06 / ScopeReviewCoverage for IV-03 and PV-03 under WP-M3-07_S2_DISPOSABLE_POSTGRESQL_TEST_ONLY`

It must expressly retain the exclusions in Section 6. Until that decision is recorded, do not create the S2 runner, run S2 product tests, or begin B3/O22 work.

**This readiness review does not itself grant any implementation authority.**
