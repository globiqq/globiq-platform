# Stage 09 Phases 02 + 03 — implementation report

**Status: `PHASE_02_03_PARTIALLY_IMPLEMENTED`.**
Not a verification, an approval or a risk acceptance. No ledger entry, work-package id or Founder verification is created or pre-filled. Technical completion would not equal Founder acceptance in any case.

Why partial, in one paragraph: **Phase 02 is implemented and verified** (pure code, 44 contract tests, real fixtures, mutation-checked). **Phase 03 is implemented for five of the seven proposed reads** and verified at the HTTP-layer level (23 tests, no database), but its **PostgreSQL-backed verification did not run** (no PostgreSQL or Docker in the authoring environment; the CI cases are authored and unexecuted), and **three proposed capabilities were not implemented** because the existing Backend offers no safe authoritative read for them. The task requires reporting a required test that could not run as `NOT_RUN` and not calling the package fully verified.

## 1. Baseline
| Item | Value |
|---|---|
| Authoritative baseline | `main` = `origin/main` = `2ea8f5e5ca13aeb23c514afd9ddb02ef4b77e113` (PR #80); unchanged by `git fetch --prune` at the start |
| Working branch | `feat/stage-09-phase-02-03-contract-and-read-api`, created locally from `b617f26` (the Phase 01 commit, which is one commit ahead of `main` and already on `origin/docs/stage-09-human-review-architecture`) |
| Git safety | no `reset --hard`, `clean`, force push, blind pull, merge of a Draft PR, commit, stage or push; no PR opened |
| Preserved, untouched | `globiq-brand-refresh.patch`, `report.json`, `report.md` (untracked, yours); Phase 01 documents and tool (committed in `b617f26`; one Phase 01 test file edited, see §2); the local worktree `D:/gq_asmaa_wt` |
| PRs considered | #76, #78, #79, #80 are merged (L-077 to L-090 in the ledger). `gh` is not installed, so Draft/open PRs were not enumerated and none was treated as a dependency |
| Phase 01 findings re-verified on the latest code | still true: no review route before this work; `Finding` is `OPEN` / `quantity` only; the Backend ComparisonRun rule is the demo rule; Backend vocabulary constants (now asserted by a test) |

## 2. File-change inventory
**Modified (3, all additive):** `apps/api/src/globiq/config/urls.py` (+1 line, includes the new routes) · `.github/workflows/backend-harness.yml` (+29 lines, one new job `product-reviewer-reads-s09` modelled exactly on the existing projections job) · `scripts/stage09_readiness/tests/test_check_readiness.py` (the Phase 01 `DISC-05` assertion was pinned to the pre-Phase-03 route table; it now accepts the truthful result and gains two tests of both behaviors).
**Deliberately not modified:** NLP Stages 01-08 and the Stage 08 snapshot test, `ragab_nlp/**`, `globiq-ocr/**`, every Backend model, migration, service, authority and settings file, the approval ledger, the protected plan and architecture folders.

**New, Phase 02 (candidate contract):** `packages/contracts/stage09_advisory/` (`__init__.py`, `vocabulary.py`, `source.py`, `adapter.py`, `advisory-boundary.schema.json`, `README.md`) · `tests/contracts/stage09_advisory/` (`test_advisory_contract.py`, `demo_ip03.py`, `README.md`, `fixtures/ip03.cmp.json`) · docs `phase02/` (3 files).
**New, Phase 03:** `apps/api/src/globiq/capabilities/trade_execution/reviewer_reads/` (`__init__.py`, `views.py`, `projections.py`, `urls.py`) · `tests/integration/stage09_reviewer_reads/` (`test_reviewer_read_routes.py`, `README.md`) · `tests/integration/postgres/wp_s09_03/` (`reader_cases.py`, `run.py`, `README.md`) · docs `phase03/` (3 files).
**New, combined:** `PHASE02_03_INTEGRATION_ARCHITECTURE.md`, this report.

## 3. Phase 02 — what was implemented
A candidate, versioned, machine-verifiable advisory contract (`stage09-advisory/1`) and a pure adapter. Details and examples: `phase02/ADVISORY_CONTRACT_SPECIFICATION.md`, `phase02/MAPPING_RULES_AND_UNRESOLVED_CASES.md`.
* `validate_source()`: rejects unknown source versions first, then bad ids, missing or malformed digests, bad evidence ids, a claimed-verified relationship and any approval-like key, with stable error codes.
* `adapt()`: deterministic, no I/O. Preserves every original value; maps with the five-status taxonomy; leaves Backend version ids `UNRESOLVED` and never generates one; returns errors and **no** document on invalid input.
* A closed JSON Schema that forbids fabricated authority or verification and approval-like attributes, and a versioning policy (any change is breaking).
* Mapping decisions taken: `invoice` `MAPPED` (recorded NLP-owner decision, Backend acceptance open); `packing_slip` `POLICY_BLOCKED` (Q8 preserved, never `PACKING_LIST`); other types `UNSUPPORTED`; outcomes always `UNSUPPORTED` (no Backend outcome derived); value states `REQUIRES_DECISION` with the D-04 proposal quoted; missing units `POLICY_BLOCKED`; lot versus item scope `UNMAPPED`; evidence `REQUIRES_DECISION` or `UNMAPPED`.

## 4. Phase 03 — endpoints actually implemented
All `GET`, allowlisted, neutral `404` for every denial, `503` when unavailable, `no-store`:
1. `/api/v1/comparison-runs/<id>/revisions/<n>/detail` (O25)
2. `/api/v1/comparison-runs/<id>/revisions/<n>/lifecycle-summary` (O26)
3. `/api/v1/findings/<id>/revisions/<n>` (O28)
4. `/api/v1/trade-cases/<case>/documents/<doc>/versions/<ver>/metadata` (O31 read)
5. `/api/v1/trade-cases/<case>/version-scope-links?…` (O22 read, default profile)

**Not implemented, with the reason (stop conditions applied):** case document inventory (no authoritative list read), field-review state (the existing read needs internal revision selectors), review history (no safe audit projection). **Not built because not authorized:** any write, annotation, decision, clarification, disposition, or an endpoint for the advisory (nothing persists it).

## 5. Verification matrix (actual commands in the test-results documents)
| Check | Result |
|---|---|
| Advisory contract tests (44; 7 injected defects caught) | **pass** |
| Contract versus the real Stage 08 JSON Schema (7 real results) | **pass** |
| Phase 03 view-layer tests, no database (23; 7 injected defects caught) | **pass** |
| `manage.py check` with the new routes | **no issues** |
| Phase 01 readiness tool (32) | pass |
| Stage 08 suite | 144 passed, **1 failed: the known deferred snapshot regression, untouched** |
| Docs-integrity unit tests (29) and the six pre-push checks including every new file | pass (see §10) |
| **PostgreSQL integration, Backend authorization and tenancy over HTTP** | **NOT_RUN** (cases authored in `wp_s09_03`, never executed) |
| Backend harness `tests/harness/run.py` | **NOT_RUN** (crashes on the non-ASCII repository path, as in Phase 01) |
| Stale-lineage over HTTP; metadata and link routes over HTTP against PostgreSQL | **no case exists**; view layer only |

## 6. Security and tenant-isolation findings
No cross-tenant disclosure, write, audit mutation or path acceptance was found in the layer built here (limited to the evidence above). One finding in **existing** code, not changed: **F-1** — `get_finding` and `qualify_finding_run` load their rows by primary key before comparing the actor's organization; the response is still the neutral denial. Recommended Backend follow-up with its own GO. F-2 to F-4 in `phase03/SECURITY_TEST_RESULTS.md`.

## 7. Synthetic demonstration
`tests/contracts/stage09_advisory/demo_ip03.py` (runs locally): the IP03 result is validated, shown as advice with `packing_slip` blocked, both Backend bindings unresolved, `MISMATCH` mapped `UNSUPPORTED`, units `POLICY_BLOCKED`, nothing persisted. The CI case `test_demonstration_advisory_artifact_is_separate_from_backend_records` (NOT_RUN) reads the same advisory next to the Backend's own detail for a synthetic run and asserts separation and unchanged record counts. **No live ingestion path exists or was fabricated.**

## 8. Policy and contract blockers
`WP-G-01` finding disposition · `WP-G-03` real data · `WP-G-04` rule publisher · `WP-G-07` reviewer confidentiality · owner Q8 (`packing_slip`) · D-01, D-04, D-05 (OPEN) · WP-M5-01/02/03/04 (storage, dispatcher, extraction contract, provider boundary; none has a record) · M4 closure not recorded (M4-04/05/07 have no ledger rows).

## 9. Next-phase dependency matrix (a proposal; nothing here authorizes Phase 04)
| Candidate next package | Needs first |
|---|---|
| Run the new CI job and fix whatever the first real PostgreSQL run reveals | a CI run (or Docker), no new authority |
| Add PostgreSQL cases for the metadata and link routes and for a stale lineage | the same, plus a choice of the S1 or S2 link profile for the link route |
| S09-WP-4 advisory persistence (a protected write) | D-01, D-03/Q8 handling, M4 closure position, migration, FLV-7 evidence |
| Field-review read | a DTO contract that hides internal revision selectors |
| Reviewer UI | the above reads verified on PostgreSQL; no write controls until WP-G-01 |
| Real evidence viewer | WP-M5-01/03 |

## 10. Documentation integrity
The six docs-integrity checks (`source_inventory`, `embedded_manifests`, `source_pins`, `links`, `secrets`, `files`, each with `--root .`) were run against a temporary Git index containing all 30 new and modified paths, with the real index verified unchanged: **6 of 6 OK** (no file over 5 MiB, no secret finding, no broken link). The 29 docs-integrity self-tests also pass. `scripts/docs_integrity` was not edited.

## 11. Known limitations
* Python 3.14 locally (outside the repository's supported range); results are not CI results.
* The O25 `freshness: CURRENT` is a service-produced constant whose truth rests on the service's own O36 check (confirmed by code reading, not by execution here).
* The link route serves only the service's default profile; S2 links read as not found.
* A hand-written source validator is used because the Backend lock has no `jsonschema`; a test proves agreement with the real schema.
* The IP03 fixture has one redacted field (documented).

## 12. Founder acceptance requirements
1. Decide whether the **PostgreSQL CI evidence** (job `product-reviewer-reads-s09`) is a precondition for accepting Phase 03. It has never run; expect it to need fixes.
2. Decide D-01, D-04, D-05 before treating the advisory contract as more than a candidate; keep D-03/Q8 as is.
3. Decide whether F-1 is to be fixed (a Backend change under FLV-7).
4. Decide whether the two unverified routes (metadata, link) stay in this slice or wait for their PostgreSQL cases.
5. Decide how and where these files are committed. **Nothing was committed or pushed.**
