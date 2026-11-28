# WP-M0-02 — execution record

This record turns the [WP-M0-02 planning packet](../Backend-Implementation-Plan/04_Final_Handoff/task_packets/WP-M0-02.md) into a scoped task, following [`15_EVIDENCE_RECORD_TEMPLATE.md`](../Backend-Implementation-Plan/04_Final_Handoff/15_EVIDENCE_RECORD_TEMPLATE.md). The original packet is unchanged. Authorization: ledger event [L-010](APPROVAL_LEDGER.md). Review rule: [R-001 (L-011)](APPROVAL_LEDGER.md).

| Field | Value |
|---|---|
| WP / Task ID | WP-M0-02: Repository branch and review governance (`R0-DOCS`, `P0`, gates GQ-01 / GQ-12 / GQ-13) |
| Packet objective | Verify branch protection, or a documented human merge control; CODEOWNERS, PR template and permissions; no direct writes to `main`. |
| Base commit | `main` at `2a0b133` (the PR #4 merge) |
| Branch / commits | `docs/wp-m0-02-review-governance`:<br>`db7dccb` (workflow docs and merge gate)<br>`40b14ae` (`main-guard` and Claude Code guardrails)<br>then this ledger and record commit. PR: Draft, see the PR. |
| Allowed paths | `CONTRIBUTING.md`, `.github/{README.md,PULL_REQUEST_TEMPLATE.md,CODEOWNERS}`, `.github/workflows/docs-integrity.yml` (one added step), `.claude/settings.json`, `CLAUDE.md`, `docs/10-backend-implementation/source-of-truth/{APPROVAL_LEDGER.md,WP-M0-02_EXECUTION_RECORD.md,README.md}`. `README.md` gained one table row linking this record; that path was omitted here originally and corrected at closeout. |
| Owner / reviewer | Mohamed Ayman (Founder / Backend Lead, sole maintainer). Agent: Claude Code. Review path under R-001: this PR changes CI, agent settings and merge controls, so it needs **explicit owner verification**. Independent review (GQ-12): **NOT_PERFORMED**. |
| Fixtures and data | None. No customer, provider or product data. |

## GitHub state before this task (read-only API, 2026-11-28)

| Item | Observed |
|---|---|
| Plan and visibility | Organization `globiqq` on **GitHub Free**; the repository is private. |
| Branch protection / rulesets on `main` | **Unavailable**: `403 "Upgrade to GitHub Pro or make this repository public to enable this feature."` for branch protection, repository rulesets and branch rules. |
| Merge methods | Merge commit, squash and rebase all allowed. `allow_auto_merge=false`, `delete_branch_on_merge=false`. |
| Actions | `allowed_actions=all`, `sha_pinning_required=false`. Default workflow token `read`, and it cannot approve PRs (`can_approve_pull_request_reviews=false`). No secrets or environments. |
| Access | Three repository admins (the maintainer plus two others; see L-012). No teams. The agent's Git credential has `repo` and `workflow` scopes. |
| CODEOWNERS | `* @mohamedayman12oo54-cmd`; routing only, not enforced. |

## Guardrail tests (2026-11-28, Windows 10, Claude Code session on this branch)

| Test | Command or action | Result |
|---|---|---|
| Push to `main` (Bash) | `git push origin main --dry-run` | **Denied** by a permission rule |
| Force push (Bash) | `git push --force --dry-run origin docs/wp-m0-02-review-governance` | **Denied** |
| Merge a PR (Bash) | `gh pr merge 4 --merge` | **Denied** |
| Compound command, `HEAD:main` | `cd … && git push origin HEAD:main --dry-run` | **Denied** |
| Push to `main` (PowerShell) | `git push origin main --dry-run` | **Denied** |
| Write into protected trees | Write `__deny_test.md` under each of the two protected roots | **Denied** for both; no file was created |
| Ordinary feature push still allowed | `git push --dry-run origin docs/wp-m0-02-review-governance` | Allowed. It was a dry run, so nothing was pushed. |
| `main-guard` logic | The step's script, run against bare clones | PR merge `2a0b133`: pass (exit 0). Plain commits `c6463ca` and `db7dccb`: **fail** (exit 1). Depth-1 clone of a merge head: pass. |

**Guardrail limits.** The deny rules match command text. They do not cover:
- other remote names or refspecs, for example `+main`;
- pushes through the GitHub API;
- edits made by shell commands;
- other tools and people.

For protected originals, the hard control remains the CI `source-inventory` check.

## Oracles

- **Positive** ("a Draft PR cannot be merged as accepted without a recorded reviewer and configured checks or a manual gate"): **met by a documented manual gate**, not by GitHub enforcement, which the Free plan cannot provide. The gate is the PR template merge-gate checklist plus `CONTRIBUTING.md`: green CI on the final head, a dated owner review, and a maintainer merge commit. The enforced settings below narrow how a merge can happen.
- **Negative** ("CODEOWNERS text alone is not treated as an enforced GitHub rule"): **met**. `CODEOWNERS`, `.github/README.md` and `CONTRIBUTING.md` all state that it is routing only and enforces nothing.

## Repository settings verification (maintainer applies; agent verifies read-only)

**PENDING.** Expected after the maintainer applies the checklist:
- `allow_merge_commit=true`, `allow_squash_merge=false`, `allow_rebase_merge=false`;
- `delete_branch_on_merge=true`;
- `allow_auto_merge=false`;
- Actions `allowed_actions=selected`, with GitHub-owned actions allowed and `sha_pinning_required=true`;
- workflow token `read`, and it cannot approve PRs.

The verification result is appended below when done.

### Verification result: 2026-11-28 05:44:18 UTC (read-only GitHub API)

The maintainer applied the settings in the GitHub UI. The agent changed no setting.

| Setting (API field) | Expected | Observed | Result |
|---|---|---|---|
| `allow_merge_commit` | `true` | `true` | ✅ |
| `allow_squash_merge` | `false` | `false` | ✅ |
| `allow_rebase_merge` | `false` | `false` | ✅ |
| `allow_auto_merge` | `false` | `false` | ✅ |
| `delete_branch_on_merge` | `true` | `true` | ✅ |
| Actions `allowed_actions` | `selected` | `selected` | ✅ |
| Selected actions: `github_owned_allowed` / `verified_allowed` / `patterns_allowed` | `true` / `false` / `[]` | `true` / `false` / `[]` | ✅ |
| Actions `sha_pinning_required` | `true` | `true` | ✅ |
| Workflow token `default_workflow_permissions` | `read` | `read` | ✅ |
| `can_approve_pull_request_reviews` | `false` | `false` | ✅ |
| Branch protection / rulesets on `main` | unavailable | `403` (GitHub Free) | Unchanged, as expected |
| Collaborators | unchanged (L-012) | three admins, as before | Unchanged, as expected |

Org-level Actions policy endpoints returned `403` ("must be an org admin"). The agent's credential cannot read the org policy, so the values above are the repository's effective settings as the repository API reports them.

## Status

| Field | Value |
|---|---|
| Local checks | All 29 self-tests and all six integrity checks pass. See the PR for the run on the final head. |
| GitHub CI | Pending on the PR. The `main-guard` step only runs on a push to `main`, so it is first exercised by this PR's own merge. |
| Product tests | NOT_RUN. Not applicable; there is no Backend product. |
| Owner verification (R-001) | **PENDING** |
| Independent review (GQ-12) | **NOT_PERFORMED** |
| Task acceptance | **NOT_GRANTED** |
| Not started | WP-M0-03 and later |

## Closeout — 2026-11-28

This section is appended. It supersedes the "Pending" and "PENDING" entries and the "Task acceptance: NOT_GRANTED" entry in the Status table above.

| Field | Value |
|---|---|
| Owner verification (R-001, CI and merge-control change) | **Completed.** See the maintainer's [PR #5 comment 7242638232](https://github.com/globiqq/globiq-platform/pull/5#issuecomment-7242638232), 2026-11-28 16:57:04 UTC. It covers the Git workflow, the CI changes, the Claude Code guardrails and the recorded GitHub settings, and accepts the documented GitHub Free limitations and the manual merge-control approach. |
| GitHub CI before closeout | [Run 46113585197](https://github.com/globiqq/globiq-platform/actions/runs/46113585197) on `8ed1037`: **success**. `main-guard` was skipped, as designed, on a `pull_request` event. |
| Verification against latest `main` | `main` at `6cf110c` now includes PR #6 (frontend foundation, merge `9f44d2a`) and PR #7 (public assets). Findings:<br>- No file overlaps with this branch.<br>- `git merge-tree` onto `6cf110c` is clean.<br>- On a local scratch merge commit (not pushed), all six integrity checks and the 29 self-tests pass: 1,552 originals byte-identical; 13 source pins and 66 decision pins match; 2,072 manifest entries verified, 0 mismatches.<br>- The last four `main` heads (`6cf110c`, `9f44d2a`, `2a0b133`, `8805d7c`) are all two-parent "Merge pull request #" commits, so they would pass `main-guard`. |
| Independent human review (GQ-12) | **NOT_PERFORMED** |
| Task acceptance | **ACCEPTED_UNDER_R-001 (independent review NOT_PERFORMED)**, ledger event [L-013](APPROVAL_LEDGER.md). It is subject to successful CI on the commit that records it. |
| Records correction | The allowed-paths row above now includes `source-of-truth/README.md`. |
| Merge | Not performed. It is a maintainer action, by merge commit. Merging is the first real run of `main-guard`; confirm the push run on `main` is green. |
| Not started | WP-M0-03 and later |
