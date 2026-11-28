# WP-M0-01 — execution record

This record turns the [WP-M0-01 planning packet](../Backend-Implementation-Plan/04_Final_Handoff/task_packets/WP-M0-01.md) into a scoped task. The fields follow [`15_EVIDENCE_RECORD_TEMPLATE.md`](../Backend-Implementation-Plan/04_Final_Handoff/15_EVIDENCE_RECORD_TEMPLATE.md). The original packet is unchanged, and its status is still pinned as `NOT_AUTHORIZED`. The authorization for this run is ledger event [L-002](APPROVAL_LEDGER.md).

| Field | Value |
|---|---|
| WP / Task ID | WP-M0-01: Pin source-of-truth and approval ledger (`R0-DOCS`, `P0`, gates GQ-01 / GQ-12 / GQ-13) |
| Architecture source version + SHA | Backend Architecture v0.1 (2026-11-27).<br>Master manifest `a4273aed…7326a`; `Backend-Architecture.zip` `345bf688…3495ca75`.<br>Per-stage pins are in [`SOURCE_PINS.csv`](SOURCE_PINS.csv). |
| Plan version and SHA | Backend Implementation Plan v1.0 (2026-11-27).<br>Root manifest `d7e0491b…61baece6f4`; `Backend-Implementation-Plan.zip` `1f866ef1…0c9f6496`. |
| Base commit | `main` at `8805d7c` (PR #3 merge), which contains both imported packages |
| Approved constraints and allowed paths | Docs-only. No product code, framework choice, ADR or D1 status change, or edit inside a protected original tree. Allowed paths:<br>`docs/10-backend-implementation/source-of-truth/**`<br>`scripts/docs_integrity/check_source_pins.py`<br>`scripts/docs_integrity/tests/test_checks.py`<br>`scripts/docs_integrity/README.md`<br>`.github/workflows/docs-integrity.yml` (one step)<br>navigation and status pages: `docs/README.md`, `docs/00-governance/{README,source-register}.md`, `docs/09-backend-architecture/SOURCE_INDEX.md`, `docs/10-backend-implementation/{README,SOURCE_INDEX,MIGRATION_STATUS}.md` |
| Named human developer and reviewer | Accountable owner: Mohamed Ayman (Founder / Backend Lead role). Changes were prepared with Claude Code as the agent.<br>Independent reviewer: **PENDING** (proposed: Aya / QA, plus founder architecture review) |
| Git branch / commit SHA / PR | Branch `docs/wp-m0-01-source-pins`. Commits: `8549f57` (pins), `1819640` (checker and CI), then this ledger/record commit. PR: **not opened** |
| Fixtures and rights + SHA | None. No customer, provider or product data is used. The checker's self-tests build synthetic in-memory fixtures. |
| CI workflow checks and enforcement verified | `docs-integrity` gains the step "Backend source-of-truth pins (WP-M0-01)".<br>It ran **locally only** and has **not yet run on GitHub**.<br>Branch protection and required checks belong to WP-M0-02 and were not verified here. |
| Test command, UTC, environment, exit status | 2026-11-28, Windows 10, Python 3.13.2, git 2.54.0, run on the staged tree from the repo root.<br>`python -m unittest discover -s scripts/docs_integrity/tests`: 29 tests, OK (10 new).<br>`check_source_inventory.py`: OK, 1,552 originals byte-identical.<br>`check_embedded_manifests.py`: OK.<br>`check_source_pins.py`: OK. 13 source pins and 36 ZIP-hash corroborations; 66 decision pins (60 CSV statuses matched, 6 evidence phrases, 1 duplicated source ID kept).<br>`check_links.py`: OK, no new broken links.<br>`check_secrets.py`: OK.<br>`check_files.py`: OK.<br>All exit codes are 0, with this record included. |
| Positive oracle | From the pin files alone:<br>- `d1`, `s04`, `s06`, `s10` and `s11` each resolve to a folder, version `v0.1`, manifest SHA, ZIP SHA and recorded status;<br>- `BE-D1-DEC-12` → `ACCEPTED`;<br>- `BE-D1-DEC-31` → `**RECOMMENDED**` and `RECOMMENDED` (two source rows);<br>- `S10-ADR-11` → `RECOMMENDED_SCOPE_GATED`;<br>- `GATE-FRAMEWORK-SELECTION` → `OPEN`;<br>- `PLAN-V1-FOUNDER-ACCEPTANCE` → `PENDING`.<br>Result: **met**. |
| Negative oracle | Self-tests cover each failure mode: hash mismatch, status change, collapsed duplicate, missing or unpinned decision, untracked source, conflicting or uncorroborated ZIP register, approving evidence-only pin, and missing required key.<br>On real data, a temporarily staged change of `S10-ADR-11` to `ACCEPTED` failed with "status ['ACCEPTED'] differs from source ['RECOMMENDED_SCOPE_GATED']". The change was then restored. Result: **met**. |
| Product passed / failed / skipped | NOT_RUN: not applicable to a docs-only WP, and no Backend product exists |
| Required P0 negative-path tests | NOT_RUN (product); the documentation-level negative oracle is listed above |
| DB migration / rollback if applicable | Not applicable. To roll back, revert the three commits. No original or historical decision is touched. |
| AI external egress disabled or authorized evidence | No external service was called. The ZIP hashes were computed locally. |
| Security, tenant/hold/rights/audit impact | None to product behaviour. The CI check is stdlib-only and reads Git blobs. |
| Unresolved ADR/policy gates | Plan founder acceptance is PENDING. All S10 ADRs are unaccepted. Framework selection and the Stage 9 product runtime gate are OPEN. Source issue `S10-SRC-01` (duplicate `BE-D1-DEC-31`) is OPEN. |
| Reviewer evidence | **PENDING** (GQ-12) |
| Acceptance authority/decision | **NOT_GRANTED**. This is pending independent review and the Founder / Backend Lead decision. |
| Synthetic demo release decision | SEPARATE / NOT_GRANTED |

**Carried-forward observations:**
- The plan's [`10_GITHUB_IMPORT_AND_BRANCH_PLAN.md`](../Backend-Implementation-Plan/04_Final_Handoff/10_GITHUB_IMPORT_AND_BRANCH_PLAN.md) records `main.protected=false` at planning time. Verifying that is WP-M0-02's job.
- Stale "not yet pushed" wording about the plan import was corrected in the navigation pages, because the import was merged in PR #3.

## Post-PR verification update — 2026-11-28

This section is appended after the PR was opened. The table above is the original pre-PR evidence and is left unchanged. Where they differ, the facts below supersede its "PR: **not opened**" and "has **not yet run on GitHub**" entries.

| Field | Value |
|---|---|
| PR | [globiqq/globiq-platform#4](https://github.com/globiqq/globiq-platform/pull/4): **Draft**, open, not merged, base `main` at `8805d7c` |
| Verified head commit | `1ca6c2a0047d01d224fa70825e0a2f12793fb3d3`, branch `docs/wp-m0-01-source-pins` |
| GitHub CI | Workflow "Docs integrity", run [46106602516](https://github.com/globiqq/globiq-platform/actions/runs/46106602516), event `pull_request`, job `docs-integrity` on `ubuntu-24.04`.<br>2026-11-28 04:14:31–04:14:50 UTC; conclusion **success**.<br>All steps passed, including "Self-test integrity checkers" and "Backend source-of-truth pins (WP-M0-01)". |
| Coverage of that run | The run covers the three WP-M0-01 commits (`8549f57`, `1819640`, `1ca6c2a`). The commit that adds this section creates a new PR head, which gets its own CI run. |
| Owner check | The accountable owner (Mohamed Ayman) reviewed the changes and confirmed CI passed. As the authorizing owner of this task, this does **not** count as the independent review required by GQ-12. |
| Independent human review (GQ-12) | **PENDING**. No review has been submitted and no reviewer requested yet. |
| Task acceptance | **NOT_GRANTED** |
| Not started | WP-M0-02 and every later Work Package |

## Review path update under W-001 — 2026-11-28

This section is appended after the post-PR update and changes nothing above it. It supersedes the "Independent human review (GQ-12): PENDING" entries and the proposed reviewer (Aya / QA). This applies to PR #4 only.

| Field | Value |
|---|---|
| Waiver | [W-001](APPROVAL_LEDGER.md#waivers), granted in L-006. Solo-maintainer review for WP-M0-01 / PR #4 **only**. Expires when PR #4 is merged or on 2026-12-15, whichever comes first. |
| Independent human review (GQ-12) | **NOT_PERFORMED**. No second eligible reviewer exists. This is not a pass and not a waived pass. |
| Owner final self-review | **PENDING** (L-007). To be performed by Mohamed Ayman against the PR #4 reviewer checklist, on a final head with green CI. |
| Task acceptance | **NOT_GRANTED**. L-008 is a separate later decision. |
| Not started | WP-M0-02 and every later Work Package; W-001 does not cover them |

## Closeout — 2026-11-28

This section is appended and changes nothing above it. It supersedes the "Task acceptance: NOT_GRANTED" and "Owner final self-review: PENDING" entries.

| Field | Value |
|---|---|
| Owner final self-review | Completed on `bd5825f` (CI run [46108383447](https://github.com/globiqq/globiq-platform/actions/runs/46108383447): success). See [PR #4 comment 7234200720](https://github.com/globiqq/globiq-platform/pull/4#issuecomment-7234200720), 2026-11-28 04:41:44 UTC. |
| Independent human review (GQ-12) | **NOT_PERFORMED**. Queued for retrospective review under the W-001 retest. |
| Acceptance authority/decision | **ACCEPTED_UNDER_W-001 (independent review NOT_PERFORMED)**. Ledger event [L-008](APPROVAL_LEDGER.md), by Mohamed Ayman (Founder / Backend Lead). |
| Merge | Not performed. It is a separate owner action, subject to successful CI on the commit that records L-008. Merging PR #4 ends W-001. |
| Not authorized | WP-M0-02 and every later WP. Plan v1.0 founder acceptance stays PENDING. |
