# WP-M0-03 — execution record

This record turns the [WP-M0-03 planning packet](../Backend-Implementation-Plan/04_Final_Handoff/task_packets/WP-M0-03.md) into a scoped task, following [`15_EVIDENCE_RECORD_TEMPLATE.md`](../Backend-Implementation-Plan/04_Final_Handoff/15_EVIDENCE_RECORD_TEMPLATE.md). The original packet is unchanged.
- Authorization and risk decision: ledger event [L-014](APPROVAL_LEDGER.md).
- Fixture qualification (GQ-02): [L-015](APPROVAL_LEDGER.md).

| Field | Value |
|---|---|
| WP / Task ID | WP-M0-03: Backend test and contract harness baseline (`R1-TEST-TOOL`, `P0`, module BE-M02, ADR `S10-ADR-04` (`RECOMMENDED_UNVALIDATED`, unchanged); gates GQ-01 / 02 / 03 / 12 / 13) |
| Packet objective | "Introduce deterministic CI harness and contract/schema test commands, negative-test convention and explicit skipped-reporting." |
| Oracles | **Positive:** a fresh checkout runs the baseline assertions repeatably and logs their status.<br>**Negative:** product tests show NOT_RUN until a product exists, and CI never shows a false green. |
| Architecture source | Backend Architecture as pinned in [`SOURCE_PINS.csv`](SOURCE_PINS.csv). Read from the Git index, never edited or executed:<br>• Stage 6 `contracts/` (13 schemas and 13 synthetic examples);<br>• the Stage 11 `source_stage6_contracts/` copy;<br>• Stage 11 `proposed_openapi.json`.<br>The oracles are ported from Stage 9 `spikes/test_contract_artifacts.py` and Stage 11 `checks/run_checks.py`. |
| Plan source | Plan v1.0 as pinned: the packet, `TEST_TO_WORK_PACKAGE.csv` (103 planned product tests), `07_QUALITY_GATES_DOR_DOD.md` (status vocabulary) and `13_CI_QA_ARCHITECTURE_DESIGN.md` (`backend-contract` job design). |
| Base commit | `main` at `e35a809` (the PR #11 merge) |
| Branch / commits | `test/wp-m0-03-harness`:<br>`4f258b3` (L-014, L-015 and this record)<br>`0255582` (harness)<br>`19a9b95` (CI workflow and docs)<br>then this evidence commit. Not pushed; no PR yet. |
| Allowed paths | • `tests/harness/**` (new) and `tests/README.md` (one paragraph);<br>• `.github/workflows/backend-harness.yml` (new);<br>• `.github/README.md` and `.github/PULL_REQUEST_TEMPLATE.md` (the merge-gate line names the new check);<br>• `CONTRIBUTING.md` (CI section and upgrade path);<br>• `CLAUDE.md` (one pre-push command);<br>• `docs/10-backend-implementation/source-of-truth/{APPROVAL_LEDGER.md,WP-M0-03_EXECUTION_RECORD.md,README.md}`. |
| Owner / reviewer | Mohamed Ayman (Founder / Backend Lead, sole maintainer). Agent: Claude Code.<br>The packet proposes Aya / QA as the accountable owner. Aya / QA is not involved in this task.<br>Review path (L-014): **explicit owner verification** of what was exercised and observed. Independent review (GQ-12): **NOT_PERFORMED**. |
| Runtime | Python 3 with the standard-library `unittest`, plus the hash-pinned `jsonschema` 4.26.0 stack in a throwaway virtual environment. No framework, database, service, network call from tests, or provider. |
| Fixtures and data | The 13 Stage 6 synthetic examples, qualified under L-015, plus mutations generated in code. No customer, provider, derived or third-party data. |
| Product tests | **NOT_RUN**: no Backend product exists. |
| Task acceptance | **PENDING**, pending owner verification on the PR and green CI on the final head. |

## What was built

[`tests/harness/`](../../../tests/harness/README.md) has a single entry point, `run.py`, with three suites:

| Suite | Result at `19a9b95` | Evidence class |
| --- | --- | --- |
| `harness-selftest` | 20 PASS | `EXECUTED_REFERENCE_ONLY` |
| `contract` | 58 PASS / 1 XFAIL (strict: "a schema cannot prove authorized approval") | `EXECUTED_REFERENCE_ONLY` |
| `product` | **NOT_RUN**: 103 planned tests `DESIGNED_NOT_RUN`; runner `NOT_IMPLEMENTED` | `DESIGNED_NOT_RUN` |

- Overall label: `REFERENCE_CHECKS_PASSED; PRODUCT_NOT_RUN`, exit 0.
- Fixture digest (over `FIXTURES.csv`): `f70b0dedbcb570f2a929e0dfe844cb346f36bf06987bfb74885894e35a7912bc`.

The contract suite's P0 negatives cover:
- the Viewer allowlist, with 6 restricted fields;
- "AI cannot add `approved`";
- "catalog cannot claim `verified_supplier`";
- UNKNOWN origin with a named country;
- no OpenAPI route for blocked mutations O08, O29, O30 or O38, or for O18 (AI review).

Every mutation negative first checks that its unmutated example validates, as a positive control.

The product register uses two not-run values: `DESIGNED_NOT_RUN` (92 tests) and `GATED_NEGATIVE_TEST_DESIGNED_NOT_RUN` (11 tests). Both are accepted as not run. Any other value fails the harness.

## Dependency review (L-014)

| Package | Version | Released | License | OSV advisories (2026-11-28) |
| --- | --- | --- | --- | --- |
| `jsonschema` | 4.26.0 | 2026-01-07 | MIT | none |
| `referencing` | 0.37.0 | 2025-10-13 | MIT | none |
| `jsonschema-specifications` | 2025.9.1 | 2025-09-08 | MIT | none |
| `attrs` | 26.1.0 | 2026-03-19 | MIT | none |
| `rpds-py` | 2026.9.1 | 2026-10-04 | MIT | none |
| `typing-extensions` | 4.16.0 (Python < 3.13 only) | 2026-07-02 | PSF-2.0 | none |

- **Sources.** Versions, licenses and wheel SHA-256 values come from the PyPI JSON API. Advisories come from `api.osv.dev`. Only public package names and versions were sent.
- **Pinning.** `requirements.lock` pins one wheel hash per pure package. For `rpds-py`, the only compiled package, it pins the Linux cp312 (CI) and Windows cp313 (local) wheels.
- **Install.** `pip install --require-hashes --no-deps --only-binary :all:` into a throwaway virtual environment.
- **Not performed:** a source-code audit of the packages, and a transitive license review beyond PyPI metadata.

## Verification runs (2026-11-28, Windows 10, Python 3.13.2, local)

| Check | Command or action | Result |
| --- | --- | --- |
| Harness | `.venv/Scripts/python tests/harness/run.py` | Exit 0; counts as above |
| **Positive oracle:** fresh checkout, repeatable | Clone of the branch at `19a9b95`; two runs with `--json` | Both exit 0. The `results` sections are **identical**; only the metadata timestamp differs. `worktree_dirty=false`. |
| **BLOCKED_ENV** | The same clone, run with a Python that has no `jsonschema` | Contract suite `BLOCKED_ENV`; overall `BLOCKED_ENV`, **exit 2**. The self-tests still ran. |
| Each commit on its own | `4f258b3`, `0255582`, `19a9b95` in the clone | All docs-integrity checks OK. Harness exit 0 where present. |
| Docs integrity | The six checks and 29 self-tests | All pass |
| Protected trees | `git diff --stat e35a809 19a9b95 --` on both roots | No changes |

**Negative oracle: no false green.** Each mutation was staged in the scratch clone only, then reset:

| Mutation | Harness result |
| --- | --- |
| One word changed in a qualified fixture (`catalog_item`) | **Exit 1**: the fixture digest and the Stage 11 copy checks FAIL |
| Viewer schema `comparison.additionalProperties` set to `true` | **Exit 1**: 6 P0 Viewer negatives FAIL, plus the copy check |
| Product register row claims `EXECUTED_PRODUCT` | **Exit 1**: product `FAILED` (violation), and a self-test FAILs |
| L-015 removed from the ledger | **Exit 1**: the fixture-rights check FAILs |
| A test skipped with a bare `unittest.skip` | **Exit 1**: violation "skip without a reason code" |
| A P0 negative skipped with a reason code but no waiver | **Exit 1**: violation "P0 test is SKIP without a WAIVED_WITH_AUTHORITY ledger event" |
| The documented-limitation XFAIL made to pass | **Exit 1**: XPASS |

The self-tests also cover these cases in-process:
- unclassified `test_neg_*`;
- XFAIL without a reason;
- P0 XFAIL without a waiver;
- a waiver that names an event which is missing, or which is not a `WAIVED_WITH_AUTHORITY` event;
- an empty suite; `subTest`;
- a product suite reported as anything but NOT_RUN;
- a registered product command the harness cannot run.

## GitHub CI

*Superseded: see [Closeout](#closeout--2026-11-28) for the verified runs.* At the time of `5b1f4a8`: **NOT_RUN.** The branch has not been pushed. The `backend-harness` workflow is new and has not yet run on GitHub. Python 3.12 on `ubuntu-24.04` and the Linux wheel install are verified only when CI first runs. If either fails, the job fails as `BLOCKED_ENV`.

## What waits for the actual Backend (M1/M2+)

| Item | Status |
| --- | --- |
| Product unit, integration and P0 security-negative suites: tenant/BOLA, maker-checker, revocation, stale version, hold, audit, idempotency | `DESIGNED_NOT_RUN` (103 planned, `TEST_TO_WORK_PACKAGE.csv`) |
| PostgreSQL integration and migration proof | `DESIGNED_NOT_RUN` (WP-M2-01) |
| Lint, format and type checks; coverage | `NOT_IMPLEMENTED`: depends on the M1 framework choice |
| Implementation conformance to the OpenAPI contract | `NOT_IMPLEMENTED`: no API exists |
| Backward-compatibility diffs | `NOT_IMPLEMENTED`: no contract is frozen; Stage 6 schemas are candidates |
| `backend-harness` as a required status check | **Unavailable** on GitHub Free; it stays a manual merge-gate item |

## Limits

- **Static checks only.** A schema checks shape. It cannot prove authority, tenant isolation, rights, authenticity or idempotency. These are documented by the strict XFAIL and stay product tests.
- **Fixtures.** The mutations are hand-picked from the Stage 9 reference oracles. They are not exhaustive.
- **Network in CI.** CI downloads the wheels from PyPI. The hashes guard their integrity, but an outage there blocks the job.
- **Git index.** The harness reads the Git index, so inputs must be staged (`git add`) before a local run reflects them.

## Status

As of `5b1f4a8`. For the final state, see Closeout.

| Item | Status |
| --- | --- |
| Product passed / failed / skipped | **NOT_RUN** |
| Required P0 negative-path tests (product) | **NOT_RUN** |
| DB migration / rollback | N/A (no database) |
| AI external egress | None. The tests make no network calls. |
| Owner verification (L-014 review path) | **PENDING**, on the PR |
| Independent review (GQ-12) | **NOT_PERFORMED** |
| Task acceptance | **PENDING** |
| Synthetic demo release decision | SEPARATE / NOT_GRANTED |

## Closeout — 2026-11-28

**PR.** [Draft PR #14](https://github.com/globiqq/globiq-platform/pull/14), from `test/wp-m0-03-harness` into `main`. It was pushed with the four commits above unchanged. Before pushing, `main` had moved to `68b2da2` (PRs #12 and #13, frontend images only):
- None of the files changed on `main` is changed on this branch.
- `git merge-tree` reported a clean merge.
- A scratch merge passed all docs-integrity checks and the 29 self-tests.
- The harness gave the same counts on that merge.

**GitHub CI on `5b1f4a8`** (`pull_request` event; the tested merge ref was `92d76c5`, merging with `main` `68b2da2`):

| Workflow | Run | Result |
| --- | --- | --- |
| `backend-harness` | [46182328376](https://github.com/globiqq/globiq-platform/actions/runs/46182328376) | **success**.<br>Python 3.12.3 on `ubuntu-24.04`. All six pinned wheels installed with hash checking, and the `BLOCKED_ENV` step was skipped.<br>Harness log: self-tests 20 PASS; contract 58 PASS / 1 XFAIL; product NOT_RUN (103 `DESIGNED_NOT_RUN`).<br>Overall `REFERENCE_CHECKS_PASSED; PRODUCT_NOT_RUN`, exit 0. The fixture digest `f70b0ded…7912bc` matches the Windows runs. |
| `docs-integrity` | [46182328311](https://github.com/globiqq/globiq-platform/actions/runs/46182328311) | **success**. Every check passed; `main-guard` was skipped, as designed for PRs. |

**Result breakdown accepted by the owner:**
- **58 PASS:** static checks of candidate contracts (`EXECUTED_REFERENCE_ONLY`).
- **1 XFAIL:** strict; it documents that a schema cannot prove authority.
- **103 NOT_RUN:** the product tests; no product exists.
- None of these is a product, security or release pass.

**Owner verification and acceptance.** [PR #14 comment 7244869128](https://github.com/globiqq/globiq-platform/pull/14#issuecomment-7244869128) (2026-11-28 19:52:34 UTC) is the owner verification required by the L-014 review path. Acceptance is recorded as [L-016](APPROVAL_LEDGER.md): **ACCEPTED_ON_OWNER_VERIFICATION (independent review NOT_PERFORMED)**, subject to successful CI on the closeout commit. GQ-12 stays **NOT_PERFORMED**.

**Reporting fix in the closeout commit.**
- **Problem:** the report's dependency line in `run.py` omitted `typing-extensions`, which is pinned in `requirements.lock` for Python < 3.13.
- **Fix:** the report now lists every locked package. On Python ≥ 3.13, `typing-extensions` shows as `NOT_REQUIRED (Python >= 3.13)` rather than `NOT_INSTALLED`.
- **New self-test:** `test_report_lists_every_locked_package` fails if the report and the lock file ever disagree. The self-tests now total **21 PASS**.
- **Unchanged:** contract and product results.

**Records correction.** The [GitHub CI](#github-ci) section and the [Status](#status) table above describe the state at `5b1f4a8`, and are kept as historical evidence. This section supersedes them.

**Final state:**

| Item | Status |
| --- | --- |
| Product passed / failed / skipped | **NOT_RUN** |
| Owner verification | **COMPLETED** (PR #14 comment 7244869128) |
| Independent review (GQ-12) | **NOT_PERFORMED** |
| Task acceptance | **ACCEPTED_ON_OWNER_VERIFICATION (independent review NOT_PERFORMED)** (L-016) |
| `S10-ADR-04`, framework selection, Plan v1.0 acceptance | Unchanged: `RECOMMENDED_UNVALIDATED`, **OPEN**, **PENDING** |
| Merge | **Not performed.** A maintainer action by merge commit, after green CI on the closeout commit. |
| WP-M0-04 | **Not started; not authorized** |
