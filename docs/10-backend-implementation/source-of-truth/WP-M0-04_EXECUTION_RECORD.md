# WP-M0-04 — execution record

This record turns the [WP-M0-04 planning packet](../Backend-Implementation-Plan/04_Final_Handoff/task_packets/WP-M0-04.md) into a scoped task, following [`15_EVIDENCE_RECORD_TEMPLATE.md`](../Backend-Implementation-Plan/04_Final_Handoff/15_EVIDENCE_RECORD_TEMPLATE.md). The original packet is unchanged.
- Authorization and risk decision: ledger event [L-017](APPROVAL_LEDGER.md).
- Fixture qualification (GQ-02): [L-018](APPROVAL_LEDGER.md).
- Catalog source non-qualification: [L-019](APPROVAL_LEDGER.md).

| Field | Value |
|---|---|
| WP / Task ID | WP-M0-04: Permissioned synthetic fixtures and reference oracles (`R1-TEST-TOOL`, `P0`; modules BE-M04, BE-M05, BE-M11; invariants S4-I21, S4-I23, S4-I24; ADRs `S10-ADR-07` and `S10-ADR-11`, both unchanged; gates GQ-01 / 02 / 03 / 10 / 12 / 13 / 15) |
| Packet objective | "Create fixture inventory, provenance/rights label, expected Invoice/PL values and source-evidence unknown states; qualify catalog source separately." |
| Oracles | **Positive:** "Fixtures have exact family/version/scoped fields, checksum and honest origin label."<br>**Negative:** "No invented PDF locator, real supplier verification, or permissioned-source claim without evidence." |
| Sources (pinned, read-only) | • Stage 6 `docs/06_BACKEND_AI_DOCUMENT_PROCESSOR.md`: the 12 baseline fields and value and evidence semantics.<br>• Stage 6 `extraction_result` and `comparison_detail` schemas.<br>• Stage 4 `docs/12_SYNTHETIC_WALKTHROUGHS.md` (W1–W4), `docs/07_PROVENANCE_RIGHTS_AND_AUTHORITY.md` and `docs/09_MARKETPLACE_BROWSE_ONLY.md`. |
| Decisions (L-017) | 1. Backend-owned fixtures. Ragab / AI-Data is not involved; the AI/Data handoff is an open item.<br>2. Structured JSON only, with no PDFs. Every evidence locator is `UNAVAILABLE`.<br>3. The catalog source is **NOT_QUALIFIED**.<br>4. A demo-rule reference oracle, test-only.<br>**Clarification 1:** `OPEN` is never a `comparison_outcome`; outcomes use `NOT_RUN` or `INCONCLUSIVE`.<br>**Clarification 2:** demo outcomes imply no qualified rule, real extraction, human-approved review or confirmed link. Historical outcome, freshness and reliance stay distinct. |
| Base commit | `main` at `cbd0b38` (the PR #15 merge; frontend assets only since `d4d01f1`) |
| Branch | `test/wp-m0-04-synthetic-fixtures`; local only until the maintainer authorizes a push |
| Allowed paths | • `tests/fixtures/synthetic/invoice_pl/**` (new)<br>• `tests/harness/{oracles.py,test_fixtures.py}` (new)<br>• `tests/harness/{run.py,sources.py,README.md}` (the suite entry, path constants and one README row)<br>• `docs/10-backend-implementation/source-of-truth/{APPROVAL_LEDGER.md,WP-M0-04_EXECUTION_RECORD.md,README.md}` |
| Owner / reviewer | Mohamed Ayman (Founder / Backend Lead, sole maintainer). Agent: Claude Code. Review path: **explicit owner verification**. Independent review (GQ-12): **NOT_PERFORMED**. |
| Runtime | The existing WP-M0-03 harness and pinned dependencies. No new dependency, no CI change and no network. |
| Product tests | **NOT_RUN** |
| Task acceptance | **PENDING** |

## What was built

- **Fixtures** in [`tests/fixtures/synthetic/invoice_pl/`](../../../tests/fixtures/synthetic/invoice_pl/README.md):
  - nine fictional document versions: invoices IV-01, IV-02 (v2, supersedes IV-01), IV-03, IV-04 and IV-05; packing lists PV-01, PV-03, PV-04 and PV-05;
  - for each version, a content model and an expected Stage 6 `extraction_result`;
  - `scenarios.json`, with five scenarios;
  - `FIXTURE_INVENTORY.csv`, with 19 file rows and one `catalog-source` row.
- **Test-only oracle** in [`tests/harness/oracles.py`](../../../tests/harness/oracles.py): the demo rule `demo_quantity_lot` / `demo-v0.1-not-qualified-for-trade`.
- **New `fixtures` suite** in [`tests/harness/test_fixtures.py`](../../../tests/harness/test_fixtures.py), run by the existing `run.py`.

**Scenario outcomes** under the demo rule. These are test-only and imply no qualified rule, real extraction, human review or confirmed link:

| Scenario | Inputs | `comparison_outcome` | `freshness` | `current_reliance` |
| --- | --- | --- | --- | --- |
| S1 (W1) | 100 vs 100 carton | `MATCHED` | `CURRENT` | `UNKNOWN` |
| S2 (W3) | 100 vs 110 carton | `POTENTIAL_DISCREPANCY` (one quantity difference) | `CURRENT` | `UNKNOWN` |
| S3 (W2) | S1 after IV-02 supersedes IV-01 | `MATCHED`, historical and unchanged; no re-run | `STALE` | `UNKNOWN` |
| S4 (W4) | carton vs kg | `INCONCLUSIVE` (no qualified conversion) | `CURRENT` | `UNKNOWN` |
| S5 (Stage 6) | PL quantity `MISSING`, invoice number `AMBIGUOUS` | `NOT_RUN` (inputs not eligible) | `CURRENT` | `UNKNOWN` |

`OPEN` is never used as an outcome. Every scenario records `review_status: NOT_PERFORMED`, `link_status: NOT_CONFIRMED` and `extraction_basis: FIXTURE_EXPECTATION_NOT_REAL_EXTRACTION`. Every evidence entry is `UNAVAILABLE` with the reason `FICTIONAL_FIXTURE_NO_SOURCE_PDF`.

**Fixture profile choices** (test-only; these are not qualified family profiles):
- The Packing List has `total_value`, `currency` and `incoterms` as `NOT_APPLICABLE`.
- PV-05 `gross_weight` is `PRESENT` in content but `UNAVAILABLE` in the expected extraction. This shows that extraction-unavailable is not the same as missing.

## Verification runs (2026-11-29, Windows 10, Python 3.13.2, local)

| Check | Result |
| --- | --- |
| Harness at `740a9d3` | self-tests **21 PASS**; contract **58 PASS / 1 XFAIL** (unchanged); fixtures **74 PASS**; product **NOT_RUN** (103 `DESIGNED_NOT_RUN`). Overall `REFERENCE_CHECKS_PASSED; PRODUCT_NOT_RUN`, exit 0. |
| Fresh-clone repeatability | Two runs with `--json` in a clean clone give **identical** `results` sections. |
| Docs integrity | All six checks and 29 self-tests pass on `73bb2f2` and `740a9d3`. |
| Protected trees | `git diff --stat cbd0b38 740a9d3` on both roots shows **no changes**. |
| Latest `main` | `cbd0b38` at the time of the run; the branch contains it. |

**Negative proofs.** Each mutation was staged in the scratch clone only, then reset. Where marked, the inventory SHA-256 values were recomputed, so the semantic check had to catch the mutation rather than the digest check. Every mutation gave **exit 1**:

| Mutation | Inventory rehashed | Check that failed |
| --- | --- | --- |
| An evidence entry given `AVAILABLE`, page 1 and a snippet | yes | P0 `test_neg_iv_01_no_invented_evidence_locator` |
| A fixture byte changed | no | `test_inventory_digests_match`, and the content/expectation consistency check |
| The catalog row set to `QUALIFIED_FOR_SCOPE` | n/a | P0 `test_neg_catalog_source_stays_not_qualified` |
| S4 expected outcome set to `MATCHED` | yes | `test_oracle_reproduces_expected_outcomes` |
| S5 expected outcome set to `OPEN` | yes | P0 `test_neg_open_is_never_a_comparison_outcome`; Stage 6 schema validation (ERROR) |
| S1 reliance set to `QUALIFIED` | yes | P0 `test_neg_reliance_never_qualified_without_review`; P0 `test_neg_supersession_changes_freshness_only` |
| A `PRESENT` field with a null raw value | yes | P0 `test_neg_iv_03_value_state_semantics` |
| The "(fictional)" marker removed from a supplier name | yes | P0 `test_neg_parties_are_marked_fictional` |
| PL quantity 105, so the S1 expectation is wrong | yes | `test_oracle_reproduces_expected_outcomes`; the S3 staleness check |
| "verified" added to a field value | yes | P0 `test_neg_no_verification_or_approval_claim_in_fixture_values` |
| The oracle's supersession also rewrites the outcome | n/a (code) | P0 `test_neg_supersession_changes_freshness_only`; the S3 check |
| An `AMBIGUOUS` value given a normalized value | yes | P0 `test_neg_iv_05_value_state_semantics` |

## GitHub CI

*Superseded: see [Closeout](#closeout--2026-11-29) for the verified runs.* At the time of `4417a38`: **NOT_RUN.** The branch is local only, and no push is authorized yet. No workflow change is needed: `backend-harness` runs `run.py`, which now includes the `fixtures` suite.

## What waits for later work

| Item | Status |
| --- | --- |
| Real extraction, OCR and model metrics on labelled fixtures | `NOT_IMPLEMENTED`: WP-M5-03, with AI/Data. The AI/Data handoff of these fixtures is an **open item**. |
| Product extraction, review, link and comparison tests | `DESIGNED_NOT_RUN` |
| Qualified trade comparison rules and unit conversion | Policy-gated: needs a trade-policy owner (`S10-ADR-07`) |
| Catalog dataset, rights and release | **NOT_QUALIFIED** (L-019): WP-M5-05, gate GQ-15 |
| PDF or image fixtures and evidence locators | Not created (decision 2) |
| The other 13 document families; qualified family profiles | Targets only |
| Real or customer data | Never in this repository |

## Status

As of `4417a38`. For the final state, see Closeout.

| Item | Status |
| --- | --- |
| Product passed / failed / skipped | **NOT_RUN** |
| Owner verification (L-017 review path) | **PENDING**, on the PR once pushed |
| Independent review (GQ-12) | **NOT_PERFORMED** |
| Task acceptance | **PENDING** |
| `S10-ADR-07`, `S10-ADR-11`, Plan v1.0 acceptance | Unchanged: `RECOMMENDED_POLICY_GATED`, `RECOMMENDED_SCOPE_GATED`, **PENDING** |

## Closeout — 2026-11-29

**PR.** [Draft PR #19](https://github.com/globiqq/globiq-platform/pull/19), from `test/wp-m0-04-synthetic-fixtures` into `main`. It was pushed with the three commits above unchanged.

**First CI run** (head `4417a38`; the merge ref was tested against `main` `6e400c9`):

| Workflow | Run | Result |
| --- | --- | --- |
| `backend-harness` | 46200578203 | success: `fixtures` 74 PASS |
| `docs-integrity` | 46200578276 | **failure**, not caused by this branch. The credential scan flagged a `password:` value in `apps/web/src/pages/dashboard/support/settingsData.js:26`, added to `main` by frontend PR #17. `main`'s own `docs-integrity` runs on the #17 and #18 merges failed the same way. The scan of `main` alone gave the identical finding (fingerprint `422d4c50…`). No exception was added and no frontend file was edited. |

**Fix and branch update.**
- Frontend PR #20 removed the plaintext value on `main` (`73ac104`), and both workflows went green on `main`.
- The branch was updated by **merging** `main` into it: merge commit `d36036b`, pushed as a fast-forward with no rebase or force-push. The three WP-M0-04 commits are preserved.
- There were no conflicts, and no WP-M0-04 file changed.
- At `d36036b`, all six docs-integrity checks (including the credential scan), the 29 self-tests and the harness passed locally.

**GitHub CI on head `d36036b`** (`pull_request`; the tested merge ref was `9961985`, against `main` `73ac104`):

| Workflow | Run | Result |
| --- | --- | --- |
| `docs-integrity` | [46202412271](https://github.com/globiqq/globiq-platform/actions/runs/46202412271) | **success**. Every check passed; `main-guard` was skipped, as designed for PRs. |
| `backend-harness` | [46202412372](https://github.com/globiqq/globiq-platform/actions/runs/46202412372) | **success**. Python 3.12.3, `ubuntu-24.04`.<br>Harness log: self-tests 21 PASS; contract 58 PASS / 1 XFAIL; fixtures **74 PASS**; product NOT_RUN (103 `DESIGNED_NOT_RUN`).<br>Overall `REFERENCE_CHECKS_PASSED; PRODUCT_NOT_RUN`, exit 0. |

**Owner verification and acceptance.** [PR #19 comment 7247593763](https://github.com/globiqq/globiq-platform/pull/19#issuecomment-7247593763) (2026-11-28 23:41:02 UTC) is the owner verification required by the L-017 review path. Acceptance is recorded as [L-020](APPROVAL_LEDGER.md): **ACCEPTED_ON_OWNER_VERIFICATION (independent review NOT_PERFORMED)**, subject to successful CI on the closeout commit.

**Scope accepted:**
- 74 fixture checks PASS;
- 58 contract checks PASS, plus 1 strict XFAIL;
- 103 product tests NOT_RUN;
- demo comparison outcomes that are test-only and not qualified for trade decisions.

**Unchanged by closeout:** fixtures, inventory, scenarios, oracle and harness code. This commit changes only the ledger and this record.

**Records correction.** The [GitHub CI](#github-ci) section and the [Status](#status) table above describe the state at `4417a38`, and are kept as historical evidence. This section supersedes them.

**Open items carried forward:**
- the AI/Data handoff of the fixtures;
- the demo rule covers quantity only;
- the fixture profile choices (Packing List `NOT_APPLICABLE` fields; the PV-05 extraction-unavailable case) are test-only and not qualified family profiles;
- the frontend value removed by PR #20 remains in Git history, so rotate it if it was ever real;
- PRs #17 and #18 were merged with failing checks, which is the accepted admin risk L-012 occurring in practice.

**Final state:**

| Item | Status |
| --- | --- |
| Product passed / failed / skipped | **NOT_RUN** |
| Owner verification | **COMPLETED** (PR #19 comment 7247593763) |
| Independent review (GQ-12) | **NOT_PERFORMED** |
| Task acceptance | **ACCEPTED_ON_OWNER_VERIFICATION (independent review NOT_PERFORMED)** (L-020) |
| Catalog source | **NOT_QUALIFIED** (L-019) |
| `S10-ADR-07`, `S10-ADR-11`, Plan v1.0 acceptance | Unchanged: `RECOMMENDED_POLICY_GATED`, `RECOMMENDED_SCOPE_GATED`, **PENDING** |
| Merge | **Not performed.** A maintainer action by merge commit, after green CI on the closeout commit. |
| WP-M0-05 | **Not started; not authorized** |
