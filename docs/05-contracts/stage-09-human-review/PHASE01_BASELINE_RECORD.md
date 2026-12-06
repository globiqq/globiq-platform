# Phase 01 — baseline record

**Status: RECORD OF WHAT WAS INSPECTED. Not an approval, verification or risk acceptance.** The architecture package was written against `a0d33c0`. This manifest records the baseline Phase 01 actually used, how it was reached, what was preserved, and which of the package's statements no longer match the repository.

## 1. Baseline and working branch

| Item | Value |
|---|---|
| Repository | `globiqq/globiq-platform` (origin), local checkout `globiq-platform` |
| Base branch | `main` (`origin/main`) |
| **Baseline commit** | **`2ea8f5e5ca13aeb23c514afd9ddb02ef4b77e113`** — "Merge pull request #80 from globiqq/feat/asmaa-ai-modules-separation", 2026-12-06 09:19:19 +02:00 |
| Working branch | `docs/stage-09-human-review-architecture` (the branch the package was written on) |
| Working HEAD at inspection | `2ea8f5e5ca13aeb23c514afd9ddb02ef4b77e113` (equal to `origin/main`; no Phase 01 commit exists) |
| Branch HEAD when the task began | `a0d33c0a6848a8c40f72f52db4d6615f854c59aa` (PR #77 merge, 2026-12-05 14:40:22 +02:00); `a0d33c0` is an ancestor of the baseline, **107 commits behind** it |
| Why this baseline | the latest **merged** state of `main`; no Draft or unapproved PR is included |

## 2. How the baseline was reached (no destructive command was used)

1. Read-only inspection: repository root, active branch, working tree, worktrees, local and remote branches, merge history.
2. `git fetch --prune origin`. Result: `origin/main` = `2ea8f5e`; one remote branch not previously known locally, `test/wp-m5-01-storage-commit-recovery` (1 commit ahead of `main`, not merged, **not part of the baseline**). `--prune` only removes remote-tracking refs for branches already deleted on GitHub; it changes no local branch.
3. `git merge --ff-only origin/main` on `docs/stage-09-human-review-architecture` (the branch had no commits of its own, so this was a pure fast-forward). The untracked package was not affected.
4. Not executed: `git reset --hard`, `git clean`, force push, destructive checkout, a blind `git pull`, any merge of a Draft or unapproved PR, any commit or push.

PR state could not be queried from the GitHub API (`gh` is not installed and no network API was used); merged PRs below come from merge commits in `main`. Draft/open PRs are therefore **not enumerated** and none was treated as a dependency.

## 3. Local changes preserved

| Item | State |
|---|---|
| Stage 09 architecture package (12 files, untracked) | **preserved unchanged**: SHA-256 verified identical before and after the whole task |
| `globiq-brand-refresh.patch` (untracked, repository root) | untouched |
| Local `main` | still `a0d33c0` (stale, not modified) |
| Other local branches | not modified: `asmaa-ocr-import` (`0ce791a`), `backup/nlp-10-commit-draft` (`7d6d3ef`), `docs/brand-visual-refresh` (`9ba6d26`), `feat/asmaa-ai-modules-separation` (`6c26c1a`), `feat/nlp-document-pipeline-stages-01-07` (`c3927fe`) |
| Extra worktree `D:/gq_asmaa_wt` (`asmaa-ocr-import`) | untouched |

Phase 01 added files only (all untracked, **not staged, not committed**): `scripts/stage09_readiness/**` and the `PHASE01_*` documents next to the package.

Package fingerprints (SHA-256, first 16 hex characters of each original file):

| File | SHA-256 (prefix) | File | SHA-256 (prefix) |
|---|---|---|---|
| `AUTHORIZATION_AND_AUDIT.md` | `19cd12b9f79a98f5` | `INTEGRATION_GAP_ANALYSIS.md` | `8c409342ab907ee2` |
| `CURRENT_BACKEND_CAPABILITIES.md` | `729c348fd52a2842` | `OPEN_DECISIONS.md` | `c3b2f6a967cbed03` |
| `DOCUMENT_VERSION_AND_FRESHNESS.md` | `b8227c7f7d18018d` | `README.md` | `13a4467d61d5a61d` |
| `HUMAN_REVIEW_ARCHITECTURE.md` | `982884cf6f1f06be` | `REVIEW_STATES_AND_TRANSITIONS.md` | `66b3d15a3bee7781` |
| `HUMAN_REVIEW_WORKFLOW.md` | `e2c190f2bfdf0550` | `STAGE08_TO_BACKEND_CONTRACT_MAPPING.md` | `07f9c195dcc07250` |
| `IMPLEMENTATION_PLAN.md` | `b0b7d3071137b2d1` | `TEST_AND_ACCEPTANCE_PLAN.md` | `cc70ba1669fad0a6` |

## 4. Merged PRs since the package's baseline (from `main` merge commits)

| PR | Merged | Content | Ledger / evidence |
|---|---|---|---|
| #76 | 2026-12-05 | WP-M4-02 O24 explicit recheck | L-077 to L-082 (`FOUNDER_VERIFIED`, `ACCEPTED_WITH_LIMITATIONS`, `TASK_ACCEPTED_WITH_LIMITATIONS`); `evidence/product-runtime/wp-m4-02.md` |
| #78 | 2026-12-05 | WP-M4-03 O31 late-maker provenance | L-083 to L-086; `wp-m4-03.md` |
| #79 | 2026-12-06 | WP-M4-06 idempotency recovery | L-087 to L-090; `wp-m4-06.md` (record reads `FINAL_CI_PENDING`) |
| #80 | 2026-12-06 | OCR module import (`services/document-processor/globiq-ocr/`) | no Backend ledger entry; no NLP or Backend code touched |
| (earlier, in the package's baseline) #75 | 2026-12-05 | WP-M4-01 O36 freshness | L-073 to L-076 |

No M4 exit/closure record exists, and WP-M4-04, M4-05 and M4-07 have no ledger rows.

## 5. The reported baseline, checked independently

| Reported in the task | Result on `2ea8f5e` | How checked |
|---|---|---|
| `main` at `a0d33c0` containing PR #77 | **superseded**: `a0d33c0` is 107 commits behind `main` | git |
| Stage 08 output contract `cmp-0.1` | **confirmed**: `ragab_nlp/comparison/contracts/cmp-0.1.schema.json`, version const `cmp-0.1`, `independently_verified` const `false` | tool `DISC-02` |
| Backend-owned review/link/comparison/finding lifecycle; O20/O21, O22, O23, O27/O28, O35, O36, O41 | **confirmed present in code**; O24 (recheck) now also present and accepted with limitations | tool `DISC-03`; O35 in `platform/decision_qualification/`, O41 in `platform/audit/` (file listing, not tool) |
| No production HTTP integration for Human Review | **confirmed**: only `auth/`, `membership/`, trade-case and document-upload routes | tool `DISC-05` |
| No real NLP ingestion contract | **confirmed**: 0 Backend files reference `out-0.1`, `cmp-0.1` or `globiq.document_comparison` | tool `CMP-02` and a text search |
| Frontend uses mock review data | **confirmed**: `apps/web/src/pages/dashboard/dashboardData.js` and `documents/docData.js` hold static review data; the only network calls are authentication and the contact form | text search (not the tool) |
| Package of twelve documents under `docs/05-contracts/stage-09-human-review/` | **confirmed**, untracked, unchanged | tool `DISC-04`, hashes above |
| Previous commit still the latest baseline | **no**: see §4 | git |

## 6. Statements in the package that no longer match (reported, **not edited**)

The package is preserved unchanged. These items are for a later revision decided by the Founder (D-12, D-17):

1. `README.md`: "Integration baseline `a0d33c0`" and "Not in the baseline: Draft PR #76" — the baseline moved; PR #76 is merged and accepted (L-077 to L-082).
2. `CURRENT_BACKEND_CAPABILITIES.md` §3 lists O24 as documented-only (Draft PR #76) and WP-M4-03 … M4-07 as "not started" — O24 (`comparison/recheck.py`) and O31 late provenance, and idempotency recovery (WP-M4-06), exist and are accepted with limitations. WP-M4-04, M4-05, M4-07 have no ledger rows.
3. `IMPLEMENTATION_PLAN.md` S09-WP-10 is "BLOCKED until PR #76 accepted" — that condition is now met, but nothing authorizes S09-WP-10, and O24 is qualified for the approved synthetic lineage only.
4. `OPEN_DECISIONS.md` D-12 refers to PR #76 acceptance — see the updated question in `PHASE01_DECISION_REVIEW.md` (D-12).
5. Still accurate on this baseline: no review/link/comparison/finding HTTP route; no NLP ingress; Backend `Family` has only `COMMERCIAL_INVOICE` and `PACKING_LIST`; `Finding` is `OPEN`/`quantity` only; the stale `apps/api/README.md` and `docs/README.md` sentences (D-17).
6. Paths: the package cites `services/document-processor/ragab_nlp/`, which is still correct on this baseline (PR #80 added `globiq-ocr/` beside it and did not rename it). The readiness tool discovers the NLP root and also accepts `.../nlp/`, so a later rename will not break it.

## 7. Related material examined and found unrelated
`docs/10-backend-implementation/source-of-truth/WP-M5-05_*` and `WP-M5-07_*` concern the Marketplace catalog contract; they contain no reference to NLP, `out-0.1` or `cmp-0.1` and change no decision.

## 8. Relevant PR dependencies
None are required to read the baseline. Unmerged remote branches (`docs/m1-formal-exit`, `docs/wp-m3-07-s2-b2-readiness-review`, `docs/wp-m3-07-s2-qualification-plan-20261204`, `test/wp-m5-01-storage-commit-recovery`) were not used. WP-M5-01 (storage lifecycle) is a dependency of S09-WP-6 and is **not** in the baseline (only a deferred-QA stub and an unmerged test branch exist).
