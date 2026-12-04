# WP-M3-07 — S2 exact mapping qualification and O22/O23 integration plan

**Status:** `FOUNDER_IDENTIFIERS_APPROVED — PLANNING_ONLY — NOT_AUTHORIZED_TO_IMPLEMENT`  
**Decision date:** 2026-12-04 (Africa/Cairo)  
**Repository:** `globiqq/globiq-platform`  
**Planning baseline:** `main@5dbe661ff827ccb67aca9e38a21ff621d298740c`  
**Risk:** P0 / R3-PROTECTED-STATE  
**Purpose:** qualify the existing deterministic S2 scenario as an exact, mapped, reviewed synthetic version pair, then prove a persisted O23 demo ComparisonRun before WP-M3-09 is considered.

> This document records the approved S2 test identifiers and the proposed bounded qualification/execution plan only. It grants no fixture qualification, mapping attestation, implementation GO, operational authority, customer-data use, public route, production or deployment permission. No application code or existing evidence is changed by this plan.

## 1. Founder decision recorded — S2 identifiers

The Founder approved the following identifiers for the S2 synthetic test scenario:

| Attribute | Approved value |
|---|---|
| Mapping reference | `syn-m307-mapping-b` |
| Mapping-attestation reference | `syn-m307-mapping-attestation-s2-r1` |
| Shipment reference | `SYN-SHIP-M307-03` |
| Invoice line reference | `SYN-INV-LINE-03` |
| Packing List line reference | `SYN-PL-LINE-03` |
| Lot reference | `LOT-SYN-A` |

The line references are assigned synthetic test identifiers. They are not present in, OCR-extracted from, or discovered in the original IV-03/PV-03 structured content. The future attestation must explicitly bind these assigned identifiers to the exact source versions and selectors below.

This decision approves the identifiers for S2 planning. It is **not** the S2 mapping attestation, GQ-02 fixture qualification, BE-M06 implementation authorization, O22 implementation authorization, or O23 acceptance.

## 2. Exact source pins and source-derived facts

The existing L-018 first-party synthetic fixtures are the only source inputs for this S2 plan:

| Endpoint | Fixture / version | Raw source SHA-256 | Expected-extraction SHA-256 |
|---|---|---|---|
| Invoice | `IV-03-content` / `dv-syn-iv-03` / version 1 | `b5c551a4074d52f321a4f189c06ee31a6748c999576e98cd288c67ef295f1544` | `0d67ff73b2a4fb7d32b62e428d16ec846f627180147063352e3efe50a08aaf98` |
| Packing List | `PV-03-content` / `dv-syn-pv-03` / version 1 | `9c2462c4c73c946321174179a77d9ccdc2bdc983fd6ad25df96d7599f77ab13d` | `ea5ce0a626ea4e88dcdaa28d01bfca03d0fcc4260589fa426d12c9c338692f1a` |

Both source files declare `LOT-SYN-A`. The structured source selectors proposed for each assigned line are exactly:

- `/fields/item_description`
- `/fields/quantity`
- `/fields/uom`

Source-derived field values:

| Field | IV-03 | PV-03 |
|---|---|---|
| `item_description` | `Illustrative oranges, fresh` | `Illustrative oranges, fresh` |
| `quantity` | `100` | `110` |
| `uom` | `carton` | `carton` |

L-018 qualifies these source fixtures for its stated Backend test/interface scope. L-018 does not qualify a shipment/line mapping, mapped-line review coverage, O22 link, or persisted S2 comparison. The new S2 evidence must be qualified independently; L-041/L-042 and S1's mapping A are not inherited.

The existing S2 oracle in `tests/fixtures/synthetic/invoice_pl/scenarios.json` is pinned by the L-018 inventory (raw SHA-256 `88b407ad6946f2fd79c2d73ecf095ef203b2bfebd4b6cd59907476cbb703580f`). Its expected demo result is:

- `comparison_outcome = POTENTIAL_DISCREPANCY`
- `freshness = CURRENT`
- `current_reliance = UNKNOWN`
- Difference: quantity 100 versus 110, UOM `carton`

This existing oracle is the expected result, not proof that S2 already has a qualified link or persisted ComparisonRun.

## 3. Existing implementation boundary discovered at the pinned baseline

The current S1 implementation is intentionally pinned to mapping A and the exact IV-01/PV-01 pair:

- `scope_review_authority.py` currently has one attestation, mapping digest, evidence digest and endpoint-line map for IV-01/PV-01.
- `documents/scope_review.py` validates the mapping facts against those single global authority constants.
- `links/services.py` currently defines one static `ENDPOINTS` pair and validates one static mapping relation/attestation in O22 and LINK_READ.
- `link_authority.py` currently exposes one mapping reference and one shipment/lot/line relation.
- O23 consumes the exact O22 link and currently reads the lot from the single mapping relation.

The existing data model already stores the relevant mapping identity on `VersionScopeLink` (`mapping_ref`, issuer, attestation reference and digest) and stores exact line, source digest, mapping digest and attestation digest on `ScopeReviewCoverage`. The first implementation choice should therefore be an additive, profile-driven extension using the existing schema. **Do not add a migration by default.** If implementation analysis proves a schema change is necessary, it must be additive and separately justified with the complete migration safety proof.

## 4. S2 evidence package to prepare

Create a new S2-only fixture set, separate from the frozen S1 files, under:

`tests/integration/postgres/wp_m3_07/fixtures/s2/`

Required artifacts:

1. `shipment_line_mapping.json`
   - Fixture ID distinct from S1.
   - Mapping reference `syn-m307-mapping-b`, revision 1.
   - Exact shipment, lot, invoice-line and packing-line identifiers from Section 1.
   - Exact IV-03/PV-03 version references, source SHA-256 values, family/profile/version and the three selectors for each endpoint.
   - Explicit statement that the line labels are assigned fictional test constructs.
   - Negative variants: absent mapping despite shared context; wrong endpoint/version/digest; ambiguous line target; wrong shipment/lot; stale mapping revision; expired/revoked/superseded attestation.

2. `maker_review_authority.json`
   - Separate exact-version Maker Sets for IV-03 and PV-03.
   - Current fictional actor/person/membership evidence and an ACTIVE operational Reviewer.
   - Reviewer independence from every maker across both exact versions.
   - Separate current O20/O21-derived review evidence as required by the existing BE-M06 boundary; no reuse of S1 maker qualification.

3. `scope_review_evidence.json`
   - One exact endpoint expectation for IV-03 and one for PV-03.
   - Three required fields per endpoint: item description, quantity and UOM.
   - Exact source digest, completed attempt/revision/result digest, candidate references, evidence references, selectors, assigned line, field values and expected no-correction disposition.
   - Coverage must be complete on both endpoints. A single field decision, missing field, ambiguous field, unsupported field or `NOT_APPLICABLE` required field cannot qualify the mapped line.

4. `o35_pair_coverage.json`
   - Separate exact-source endpoint evidence for IV-03 and PV-03.
   - Disposable-runner-only positive CLEAR histories and negative HELD, UNKNOWN, incomplete, history-gap, revoked, expired and stale histories on each endpoint.
   - The live O35 authority remains uncommissioned and fail-closed. Synthetic CLEAR is not operational clearance.

5. `link_authority.json`
   - Separate exact-scope `O22` and `LINK_READ` grants.
   - Bind actor, person, membership, organization/case, both exact documents and versions, both coverage records, mapping B, attestation, shipment/lot/line relation, purpose, revisions, validity, expiry and revocation.
   - LINK_READ may disclose only the existing allowlisted reference, revision and disposition.
   - No evidence-rights inheritance, no supersession inheritance and no shared-PO/party/quantity inference.

6. `fixture_inventory_s2.json`
   - Pin each S2 fixture's raw SHA-256, fixture ID, ownership/origin, exact qualification scope and all cross-fixture dependencies.
   - Freeze after review. Any byte change requires renewed GQ-02 qualification.

Also prepare `WP-M3-07_MAPPING_ATTESTATION_S2_R1.md` after the mapping fixture is frozen. It must pin the mapping fixture raw digest, both exact L-018 source digests, all six source selectors, mapping B identifiers, issuer, revision, purpose and validity. Use the established disposable-test validity window `[run_epoch - 60 seconds, run_epoch + 900 seconds)`; missing, mismatched, conflicting, stale, expired, superseded or revoked evidence fails closed. The record is first-party fictional mapping evidence only, not a cryptographic signature or external shipment verification.

## 5. Bounded implementation design — after separate GO

Use an immutable mapping-profile registry keyed by explicit `mapping_ref`, with two independent profiles:

- Mapping A: existing S1 IV-01/PV-01, current identifiers, digests and attestation unchanged.
- Mapping B: new S2 IV-03/PV-03, only after its fixture inventory and attestation are qualified.

The internal BE-M06 and O22 commands must select the profile explicitly (for example, a required `mapping_ref` on the internal pair/command context). Do not infer a mapping from shared PO, parties, lot label or quantity. The selected profile must provide the endpoint fixture IDs, families, exact source digests, assigned lines, mapping digest, attestation reference/digest, evidence digest and shipment/lot/line relation.

The profile must be carried through all protected checks:

- BE-M06 validates exact source, attempt, candidates, all three field evidence records, maker independence, current rights, mapping attestation, O35 decision and effect-time revisions for each endpoint.
- O22 and LINK_READ validate the same selected mapping profile and exact pair; preserve sorted actor locks, organization lock, deterministic exact-version locks, effect-time requalification, atomic effect/audit/receipt, idempotent replay and the restricted read projection.
- The stored link must retain mapping B and its exact attestation snapshot. Mapping A records and history remain unchanged.
- O23 must consume the newly qualified S2 link, not a synthetic shortcut. The lot used by the comparison must be bound to the selected exact mapping/link, even though S2 intentionally retains `LOT-SYN-A`.
- Live authority adapters remain fail-closed; only disposable test adapters may supply positive synthetic facts.

Do not create public routes, widen production permissions, alter O35 live commissioning, weaken authorization or change the meaning of existing demo outcomes.

## 6. Required S2 execution and regression evidence

### BE-M06 mapped-line coverage

- Confirm all three fields independently on IV-03 and PV-03 without corrections.
- Verify exact source/attempt/result/candidate/evidence/selector/line/mapping/attestation bindings.
- Reject incomplete, ambiguous, NOT_APPLICABLE, missing, stale, wrong-source, wrong-line, wrong-mapping and mismatched-attestation evidence.
- Reject same-person maker/reviewer, incomplete Maker Sets, missing/expired/revoked rights and stale identity/membership/provenance/policy revisions.
- Exercise CLEAR, HELD and UNKNOWN O35 behavior independently for both endpoints.
- Prove transactional audit/receipt atomicity, replay behavior and immutable predecessor evidence.

### O22 and LINK_READ

- Create exactly one S2 link for the exact IV-03/PV-03 pair and mapping B.
- Verify same-key replay returns the same effect; changed intent/authority conflicts; reconcile-only without a receipt creates nothing.
- Verify separate O22 and LINK_READ grants, tenant isolation, current identity/membership, exact coverage, mapping and attestation.
- Reject wrong mapping, wrong endpoint/digest, wrong shipment/lot/line, ambiguous mapping, missing coverage, stale/expired/revoked/superseded authority and non-CLEAR/UNKNOWN O35 decisions.
- Prove concurrent confirmation serialization, audit rollback, append-only history and no protected disclosure on denied reads.

### O23 actual S2 ComparisonRun

Using the S2 link created by the same disposable PostgreSQL run, execute the existing demo rule:

- Rule ID: `demo_quantity_lot`
- Rule version: `demo-v0.1-not-qualified-for-trade`
- Expected outcome: `POTENTIAL_DISCREPANCY`
- Expected difference: quantity 100 versus 110, UOM `carton`
- Freshness: `CURRENT`
- Current reliance: `UNKNOWN`

Assert the run references the exact S2 link and exact IV-03/PV-03 versions/digests, and that same-intent replay creates only one immutable ComparisonRun/audit/receipt. Do not create any Finding, disposition or closure event in this prerequisite.

### S1 and existing-suite regression

Re-run the existing S1 suites without changing their fixtures or expected results:

- BE-M06 S1 coverage suite.
- O22 S1 link and LINK_READ suite.
- Existing membership reset/authorization suite.
- Existing WP-M3-08 O23 S1–S5 and value-state suite.
- Existing Backend Harness and Docs Integrity jobs.

S1 mapping A, its fixture hashes, L-041/L-042, historical coverage, links, comparison outcomes and audit history must remain byte-for-byte and semantically unchanged. No existing CI job may be removed, skipped or weakened. Add a dedicated S2 test job or a strictly additive runner invocation.

Use the established disposable environment (PostgreSQL 17.11, CPython 3.12, Django 5.2.19, psycopg 3.3.9 and the existing hash-pinned runner). Keep `synthetic-provider-no-egress` green. No skipped mandatory test is accepted.

## 7. Governance gates and required records

The following gates are separate; approval of the identifiers does not collapse them:

1. **Identifier decision:** recorded by this plan and the proposed L-050 ledger row.
2. **GQ-02:** Founder qualifies the exact S2 fixture inventory and all cross-fixture dependencies. L-041 is S1-only and does not qualify S2 bytes.
3. **Mapping attestation:** Founder approves the exact frozen S2 mapping fixture and the S2 attestation record. L-042 is S1-only and does not attest mapping B.
4. **BE-M06 S2 implementation GO:** separate, scoped authorization after GQ-02 and mapping attestation. L-043 authorizes the original IV-01/PV-01 prerequisite only.
5. **O22 S2 implementation GO:** separate, scoped authorization after the BE-M06 S2 prerequisite is implemented and verified. L-044 authorizes the original IV-01/PV-01 O22 slice only.
6. **O23 S2 integration GO / verification:** extend the existing demo-only O23 test boundary to consume the S2-qualified link and record the expected S2 ComparisonRun. L-047 authorizes the original S1 exact link and demo rule, not mapping B by implication.
7. **Founder acceptance:** record actual commit, PR, automated evidence, defects/waivers and bounded acceptance. Under L-045/L-046, additional human QA remains `NOT_PERFORMED — WAIVED_FOR_SCOPE`; do not claim an independent review.

### WP-M3-08 acceptance reconciliation

PR #58 is present in the current main history. However, L-049 still records Founder acceptance as pending. Do not infer Founder acceptance from merge status. Reconcile that ledger status explicitly before treating WP-M3-08 as accepted for WP-M3-09.

## 8. WP-M3-09 entry gate

WP-M3-09 remains `PLANNED — NOT AUTHORIZED TO IMPLEMENT`.

Do not begin O27/O28 implementation until all of the following are evidenced:

- S2 fixture inventory is GQ-02-qualified at exact hashes.
- S2 mapping B attestation is approved and current.
- S2 BE-M06 review coverage exists for both exact versions.
- S2 O22 link is committed and separately readable under current LINK_READ.
- S2 O23 ComparisonRun is committed in the disposable test environment with the expected `POTENTIAL_DISCREPANCY`, `CURRENT`, `UNKNOWN` result.
- S1 regression and all required automated checks pass.
- WP-M3-08 Founder acceptance status is reconciled.
- Founder issues a separate WP-M3-09 implementation GO.

WP-M3-09 may then use the exact S2 ComparisonRun as a source for testing O27/O28. This plan does not authorize creating findings now.

## 9. Exclusions, rollback and acceptance boundary

Explicitly excluded: real customer documents/data, third-party data, external provider egress, live O35 commissioning, operational human review authority, public API/routes, production settings, customer pilots, commercial compliance claims, autonomous commercial decisions, O29/O30 finding disposition/closure, deployment and production release.

If any source pin, mapping fact, right, identity, membership, Maker Set, coverage, O35 decision, reviewer independence, current revision, runtime or audit dependency is missing or unknown: deny or return the existing safe UNKNOWN/NOT_RUN result; create no protected effect. Never use a permissive fallback.

Rollback is code revert only. Preserve all populated evidence, links, ComparisonRuns, audit records and receipts. Any future migration must prove clean apply, no model drift, empty reverse/reapply with predecessor evidence unchanged, and refusal to reverse populated protected history.

**Plan acceptance:** not yet granted.  
**Implementation status:** NOT_STARTED.  
**Product tests for S2:** NOT_RUN.  
**Human QA:** NOT_PERFORMED — WAIVED_FOR_SCOPE under L-045/W-002.  
**Production / deployment authority:** NOT_GRANTED.
