# Backend source of truth — pinned index (WP-M0-01)

This folder pins the Backend Architecture and Backend Implementation Plan sources that Backend work may cite. It records path, version, hash and recorded decision status for each one, so a task reader can resolve a citation without guessing. It is a repo-authored overlay: the originals stay byte-identical in their protected trees, and nothing here changes their status.

**Status:** produced under [WP-M0-01](../Backend-Implementation-Plan/04_Final_Handoff/task_packets/WP-M0-01.md) with a task-scoped go-ahead only. Founder acceptance of the plan was **PENDING** at the time; the plan was accepted on 2026-11-29, not retroactively (L-023). Independent review is **NOT_PERFORMED**. See the [approval ledger](APPROVAL_LEDGER.md) and the [execution record](WP-M0-01_EXECUTION_RECORD.md).

**Current WP-M4-02 state (L-077/L-078/L-079):** the eight exact R2 artifacts are qualified for `WP-M4-02_DISPOSABLE_POSTGRESQL_TEST_ONLY` only, and the WP-M4-02 mapping is Founder-attested for that exact first-party synthetic scope. Both WP-M4-02 drafts are preserved unchanged, stay `PROPOSED / NOT_QUALIFIED` and `DRAFT`, and their hashes never substitute for an issued approval-record hash: the product's M402 attestation digest is the raw SHA-256 of the issued L-078 record. The scoped implementation GO (L-079) covers bounded internal O22/O23/O24 synthetic work only. No public API, new or broadened DTO, schema change, migration, live positive authority, live O35, historical custody, operational, pilot, demo-release, production or deployment authority is granted, and no later Work Package is authorized.

**Current WP-M3-07 S2 state (L-050/L-051):** the five exact S2 fixtures are qualified for `WP-M3-07_S2_DISPOSABLE_POSTGRESQL_TEST_ONLY` only. Mapping B is Founder-attested for the exact first-party synthetic test scope under L-051; this is an authored test assignment, not proof of a real shipment or commercial relationship, a cryptographic signature, or external verification. The original S2 draft is preserved unchanged as a historical artifact. No product-side `VersionScopeLink`, B2/BE-M06, B3/O22, `LINK_READ`, live O35, operational, public, production or deployment authority is granted.

| File | What it pins |
| --- | --- |
| [`SOURCE_PINS.csv`](SOURCE_PINS.csv) | One row per source package or stage: repository path, version, SHA-256 of its original file manifest, upstream ZIP name and SHA-256, the registers that corroborate that hash, import merge commit, and the status recorded by the source. |
| [`DECISION_STATUS_PINS.csv`](DECISION_STATUS_PINS.csv) | The status of each decision as the source records it: all D1 decisions (`BE-D1-*`), all canonical ADRs (`S10-ADR-*`), WP-M0-01's planning status, the plan's founder-acceptance state, and the open architecture gates. |
| [`APPROVAL_LEDGER.md`](APPROVAL_LEDGER.md) | Append-only record of approval events and their scope, starting with WP-M0-01. |
| [`WP-M0-01_EXECUTION_RECORD.md`](WP-M0-01_EXECUTION_RECORD.md) | The planning packet converted into a scoped task, with allowed paths, commands and evidence. |
| [`WP-M0-02_EXECUTION_RECORD.md`](WP-M0-02_EXECUTION_RECORD.md) | WP-M0-02 (branch and review governance): GitHub state before and after, guardrail tests and oracle evidence. |
| [`WP-M0-03_EXECUTION_RECORD.md`](WP-M0-03_EXECUTION_RECORD.md) | WP-M0-03 (Backend test and contract harness): scope, dependency review, fixture qualification, harness runs, and what waits for the product. |
| [`WP-M0-04_EXECUTION_RECORD.md`](WP-M0-04_EXECUTION_RECORD.md) | WP-M0-04 (synthetic fixtures and reference oracles): scope, fixture and catalog qualification, the test-only demo rule, harness runs, and what waits for later work. |
| [`WP-M0-05_EXECUTION_RECORD.md`](WP-M0-05_EXECUTION_RECORD.md) | WP-M0-05 (reproducible local and integration environments): scope, pinned tools and image, synthetic configuration, test-database lifecycle, runs, and what waits for M1 and M2. |
| [`M0_EXIT_RECORD.md`](M0_EXIT_RECORD.md) | M0 exit record: evidence on `main`, exit criteria, the Founder decisions (L-023 to L-025), carried items and unresolved gates. |
| [`FLV_ALIGNMENT_EXECUTION_RECORD.md`](FLV_ALIGNMENT_EXECUTION_RECORD.md) | Repository-guidance alignment with Founder-Led Verification (PR #26, L-026): changes, evidence, and guidance versus technical enforcement. |
| [`WP-M1-02_EXECUTION_RECORD.md`](WP-M1-02_EXECUTION_RECORD.md) | WP-M1-02 (Django/DRF reference slice, L-031): environment, oracle results, mutation proofs and limitations. Candidate evidence only. |
| [`WP-M1-03_EXECUTION_RECORD.md`](WP-M1-03_EXECUTION_RECORD.md) | WP-M1-03 (FastAPI reference slice, L-033): dependencies, oracle results, mutation proofs, differences from the Django candidate and limitations. Candidate evidence only. |
| [`WP-M1-04_DECISION_RECORD.md`](WP-M1-04_DECISION_RECORD.md) | WP-M1-04 (framework evidence and decision, L-035): Founder-directed conditional Django/DRF path for M2, open approvals, gate reconciliation and entry conditions. Draft until verified and accepted. |
| [`WP-M3-07_S2_GQ02_QUALIFICATION_L-050.md`](WP-M3-07_S2_GQ02_QUALIFICATION_L-050.md) | WP-M3-07 S2 GQ-02 qualification: exact five fixture pins, disposable PostgreSQL-only scope, explicit exclusions and next decision gates. |
| [`WP-M3-07_MAPPING_ATTESTATION_S2_R1_L-051.md`](WP-M3-07_MAPPING_ATTESTATION_S2_R1_L-051.md) | Issued L-051 Founder attestation for the exact S2 Mapping B fixture, IV-03/PV-03 digests and six selectors; first-party synthetic disposable-test scope only, with no real-world verification or implementation authority. |
| [`WP-M3-07_MAPPING_ATTESTATION_S2_R1.md`](WP-M3-07_MAPPING_ATTESTATION_S2_R1.md) | Original S2 Mapping B attestation draft, preserved unchanged as a historical review artifact; the issued decision is recorded separately in L-051. |
| [`WP-M4-02_GQ02_QUALIFICATION_L-077.md`](WP-M4-02_GQ02_QUALIFICATION_L-077.md) | Issued L-077 Founder GQ-02 qualification of the eight exact WP-M4-02 R2 artifacts: byte lengths and raw pins, pair profiles and operation separation, the mandatory disclosure-audit requirement, the controlling exact disclosure interpretation, and explicit exclusions. |
| [`WP-M4-02_MAPPING_ATTESTATION_R1_L-078.md`](WP-M4-02_MAPPING_ATTESTATION_R1_L-078.md) | Issued L-078 Founder attestation for the exact WP-M4-02 mapping, the three IV-01/IV-02/PV-01 source digests, both pair profiles and the three selectors; first-party synthetic disposable-test scope only, with no real-world verification or implementation authority. Its own raw bytes are the attestation digest the product pins. |
| [`WP-M4-02_GQ02_QUALIFICATION.md`](WP-M4-02_GQ02_QUALIFICATION.md) | Original WP-M4-02 fixture-qualification draft, preserved unchanged as a historical review artifact; the issued decision is recorded separately in L-077. |
| [`WP-M4-02_MAPPING_ATTESTATION_R1.md`](WP-M4-02_MAPPING_ATTESTATION_R1.md) | Original WP-M4-02 mapping attestation draft, preserved unchanged as a historical review artifact; the issued decision is recorded separately in L-078. |

## Resolving a citation

1. **Source** (for example, "S06" or "D1"): find its `key` in `SOURCE_PINS.csv`. `repo_path` is the folder and `version` is the source version.
   - `manifest_sha256` pins the stage's original `FILE_MANIFEST_SHA256.csv`.
   - The docs-integrity CI verifies every entry in that manifest against the stored files, so the manifest hash transitively pins every file in the stage.
2. **Decision** (for example, `BE-D1-DEC-12` or `S10-ADR-11`): find the `decision_id` in `DECISION_STATUS_PINS.csv`. `status_as_recorded` is copied verbatim from `source_path`.
3. **Upstream archive:** `upstream_zip_sha256` is the hash of the package the source was consolidated from. `zip_registers` lists every register in the repository that records that hash. The ZIPs themselves are not stored in Git.

## STOP rules

Missing or conflicting source means **STOP**, never an assumed approval. Specifically:

- If a cited source, decision ID or status is not pinned here, the task is `BLOCKED_SOURCE`. Add a pin in a reviewed PR first.
- If a pin disagrees with its original, the original wins. The check fails and the task stops until a human reconciles the difference.
- If two originals disagree with each other, both rows are recorded verbatim and the task stops. Known case: `BE-D1-DEC-31` appears twice in the D1 register, as `**RECOMMENDED**` and as `RECOMMENDED`. It is already logged as `S10-SRC-01` in `10_ADRs_and_Conditional_Baseline/registers/SOURCE_QUALITY_ISSUES.csv`. Both rows say *recommended*, and neither is founder-accepted.

## Precedence and status rules

- **This overlay never promotes a status.** A decision becomes `ACCEPTED` only in its original register, through the change process the source defines. After that, this pin is updated in the same reviewed PR.
- The pins agree with the originals at the time of pinning:
  - D1.01–D1.30 are `ACCEPTED` within their documented scope;
  - D1.31 and `BE-D1-E-*` are recommendations;
  - all `S10-ADR-*` are recommended, gated or deferred;
  - framework selection is `OPEN`;
  - the Stage 9 product runtime gate is `OPEN`;
  - Stage 11 SQL/OpenAPI are design-only.
- A green check proves consistency between this index and the stored originals. It does **not** prove approval, implementation, test success or production readiness.

## Enforcement

[`scripts/docs_integrity/check_source_pins.py`](../../../scripts/docs_integrity/check_source_pins.py) runs in the `docs-integrity` workflow. It reads committed blobs from the Git index and fails on any of these:
- a missing pinned file or folder;
- a manifest hash mismatch;
- a ZIP hash that a register contradicts, or that no register corroborates;
- a recorded status that differs from its original;
- a D1 or S10 decision that has no pin;
- a missing required source key (`d1`, `s04`, `s06`, `s10`, `s11`).

Rows backed by Markdown sources (gates and approval records) are checked by an exact evidence phrase. Such rows may not record an approving status.

## Upstream ZIP verification outside CI

On 2026-11-28 the supplied `Backend-Architecture.zip` was hashed locally to `345bf688…3495ca75`, and `Backend-Implementation-Plan.zip` to `1f866ef1…0c9f6496`. Both match their pins. CI cannot repeat this check because the ZIPs are not stored in Git.
