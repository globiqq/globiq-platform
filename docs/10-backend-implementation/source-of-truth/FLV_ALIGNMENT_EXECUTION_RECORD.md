# Repository-guidance alignment with Founder-Led Verification — execution record

**Status:** accepted on Founder verification (`FOUNDER_VERIFIED`), recorded as [L-026](APPROVAL_LEDGER.md). Independent review **NOT_PERFORMED (not required under v1.1)**. This is **not** a Work Package, and not WP-M1-01.

## Task

| Field | Value |
| --- | --- |
| Task | Align live repository guidance with Plan v1.1 Amendment A1 (L-024), and scope Founder-Led Verification to Backend changes |
| Authorization | The maintainer's instructions in a recorded Claude Code session, 2026-11-29. No separate authorization event was recorded before the work. |
| Delivery | [PR #26](https://github.com/globiqq/globiq-platform/pull/26), branch `docs/flv-governance-alignment`, from `main` `cea58b8` |
| Commits | `2a2d534` (alignment) and `19939fb` (Backend scoping), plus the closeout commit that adds this record |

## Changes (against `main` `cea58b8`)

| File | Change |
| --- | --- |
| [`CONTRIBUTING.md`](../../../CONTRIBUTING.md#review-rules) | Rules for every change; the definition of a Backend change, including mixed and unclear cases; the Backend-only FLV-1 to FLV-9 summary; what v1.1 leaves unchanged |
| [`CLAUDE.md`](../../../CLAUDE.md) | The same scoping and rules for the agent |
| [PR template](../../../.github/PULL_REQUEST_TEMPLATE.md) | Workstream choice, FLV-7 checklist (Backend only), merge gate split into "Every change" and "Backend only" |
| [Plan README](../README.md), [approval record](../plan-amendments/v1.1/APPROVAL_RECORD.md), [source-of-truth README](README.md), ledger summary row for R-001 | Status and navigation |

Unchanged: the protected originals, the approved amendment files and manifest (`abe159866bae322c857b38dee181072f064e8a99d92b697cde302d3acb892779`), source and decision pins, workflows, `.claude/`, CODEOWNERS, `MIGRATION_STATUS.md`, and every past ledger event.

## Verification on `19939fb`

| Check | Result |
| --- | --- |
| CI: Docs integrity [46227267260](https://github.com/globiqq/globiq-platform/actions/runs/46227267260) | `docs-integrity` success ("Main guard" skipped on a PR) |
| CI: Backend harness [46227267209](https://github.com/globiqq/globiq-platform/actions/runs/46227267209) | `backend-harness` and `test-db-lifecycle` success |
| Local docs-integrity | 29 self-tests OK; six checks exit 0 |
| Local harness | `REFERENCE_CHECKS_PASSED; PRODUCT_NOT_RUN`: 21 PASS; contract 58 PASS, 1 XFAIL; fixtures 74 PASS; environment 24 PASS, 1 SKIP (Windows symlink, `BLOCKED_ENV`); product 103 NOT_RUN |

The closeout commit changes records only. Its CI result is reported on PR #26, because a commit cannot contain its own run.

**Founder verification (FLV-3):** [comment 7251051370](https://github.com/globiqq/globiq-platform/pull/26#issuecomment-7251051370), 2026-11-29 05:06:12 UTC, by `mohamedayman12oo54-cmd`, unedited when checked. It names head `19939fb42ca06c7a29861bcf1d924b5b1c63b428` and both runs.

## Guidance versus enforcement

**What this task delivered is written guidance.** It is not a technical control.

| Rule area | How it is applied | Technically enforced? |
| --- | --- | --- |
| Backend, mixed and non-Backend classification; unclear defaults to Backend | Author and maintainer judgement | **No** |
| Founder verification, honest labels, ledger acceptance, FLV-7 evidence | Manual, through the PR template and merge gate; agent guidance in `CLAUDE.md` | **No** |
| Green CI before merge | CI runs and reports; the maintainer checks it by hand | **No**: GitHub Free has no required checks |
| No direct push to `main` | Agent deny rules; the `main-guard` step | **Not prevented**: `main-guard` only detects it afterwards |
| Merge commits only | Repository setting (WP-M0-02) | Yes; recorded in WP-M0-02 and not re-tested here |

**Not exercised:** no bad-input or mutation test of the new wording, no deny-rule test, no repository-settings check, and no later PR has used the updated template. Docs integrity and the harness do not test these rules.

## Open items and residual risks

- Backend classification and merge checks stay manual.
- No independent technical reviewer (accepted in L-024). AG-16 stays **OPEN** as a fact.
- Two other accounts hold admin access (L-012).
- All 103 planned product tests are **NOT_RUN**; FLV-7 evidence has never been produced, because no product code exists.
- Conflicts C-1 to C-6 and the open gates are unchanged.
- Cloudflare Pages previews deploy for every PR.
- M1 entry still needs a WP-M1-01 authorization event, a decision on QA approval of test oracles (C-3) and fixture rights for any wider use (L-015, L-018). **WP-M1-01 is NOT AUTHORIZED.**
