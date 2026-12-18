# Globiq — working rules for Claude Code

Guidance for the agent. The real controls are CI, the maintainer's manual merge gate and the GitHub settings described in [CONTRIBUTING.md](CONTRIBUTING.md#development-workflow-solo-maintainer). `.claude/settings.json` adds deny rules as a guardrail; it is not a security boundary.

## Git
- Work only on a task branch created from up-to-date `main` (`docs/`, `feat/`, `fix/`, `test/`, `ci/` or `chore/<wp-id-or-topic>`). Never commit or push to `main`, and never force-push or rewrite pushed history.
- Make a few cohesive Conventional Commits. End every commit with the attribution trailer the session specifies.
- Push, open or update a PR, or change GitHub state only when the maintainer asks. Open PRs as Drafts targeting `main`.
- **Never merge a PR, and never change repository, Actions or permission settings.** The maintainer does both.

## Sources and status
- Cite Backend sources through [`docs/10-backend-implementation/source-of-truth/`](docs/10-backend-implementation/source-of-truth/README.md). A missing or conflicting source means STOP; never assume approval.
- Never edit files under `docs/09-backend-architecture/Backend-Architecture/` or `docs/10-backend-implementation/Backend-Implementation-Plan/`, which hold the protected originals. Never promote a decision status, and never mark a skipped check or a review as passed. In Backend records, independent review that did not happen is recorded as `NOT_PERFORMED`.
- Backend work needs a Work Package or task the maintainer has authorized, within its stated scope. Approval ledger events are appended; never edit or delete a past event.

## Engineering conventions
@docs/10-backend-implementation/source-of-truth/ENGINEERING_CONVENTIONS.md

Follow it for structure, naming, locks, audit, tests and migrations. It records how the code works today; it grants no authority and changes no rule above.

## Verification and review
For **every** change: use a reviewable PR; never report a skipped, blocked or unrun check as passed; never approve, merge or deploy; AI review is assistive only; never write, imply or pre-fill a maintainer's verification, approval or risk acceptance.

### Backend changes only (Plan v1.1, Founder-Led Verification)
A change is Backend if any part is, as defined in [CONTRIBUTING.md](CONTRIBUTING.md#which-changes-are-backend-changes); a mixed PR meets these rules for its Backend part, and an unclear case counts as Backend. For a change with no Backend part, do not add Work Package IDs, GQ-12 statuses, FLV items or Backend ledger entries.

Rules FLV-1 to FLV-9 come from [Amendment A1](docs/10-backend-implementation/plan-amendments/v1.1/GOVERNANCE_AMENDMENT.md) (L-024). The working summary is in [CONTRIBUTING.md](CONTRIBUTING.md#review-rules). Do not require or claim independent human code review.
- Deliver every change as a reviewable PR (FLV-1) with all required checks passing on the final head (FLV-2). A skipped, blocked or unrun check is never a pass.
- The Founder / Backend Lead verifies in a dated PR comment (FLV-3). Record task acceptance only from that comment, in the ledger (FLV-4). Never write, imply or pre-fill a verification, approval or risk acceptance.
- Never approve, merge or deploy (FLV-5). AI review is assistive only.
- Use `FOUNDER_VERIFIED`, never `REVIEWED`, "independent" or "peer-reviewed", for owner or AI review; GQ-12 is "NOT_PERFORMED (not required under v1.1)" (FLV-6). Do not relabel historical records.
- Security-sensitive code (FLV-7): authorization, tenant, role, membership, rights, maker-checker, Review/Link/Compare, holds, audit, migrations, worker command paths, protected state. STOP unless the task provides, and passes, every applicable item: product P0 negative-path tests, real PostgreSQL evidence, fail-closed authorization, audit verification, a per-WP risk acceptance recorded before merge, and explicit worker-path coverage. Never skip, downgrade or waive one.
- Milestones exit only on a recorded Founder verification and ledger event (FLV-8). If the Founder is unavailable, the task is `BLOCKED_REVIEWER` (FLV-9).
- Unchanged: product maker-checker and the product Reviewer role, business, legal and data rights, two-person recovery, QA-owned approvals, release gates and conflicts C-1 to C-6. If a task depends on one and it is not recorded, STOP.

## Before pushing
Run these from the repository root. All must pass:

```sh
python3 -m unittest discover -s scripts/docs_integrity/tests
python3 scripts/docs_integrity/check_source_inventory.py
python3 scripts/docs_integrity/check_embedded_manifests.py
python3 scripts/docs_integrity/check_source_pins.py
python3 scripts/docs_integrity/check_links.py
python3 scripts/docs_integrity/check_secrets.py
python3 scripts/docs_integrity/check_files.py
.venv/bin/python tests/harness/run.py   # after installing tests/harness/requirements.lock (see its README)
```

`python3 scripts/dev/devenv.py smoke` runs the checks and the harness in one step (see `infra/local/README.md`). A harness, smoke or test-db exit of `2` (`BLOCKED_ENV`) is not a pass. Never read or create a real `.env`. Never change `requirements.lock` without the maintainer's review.

Never commit secrets, `.env` files or real customer documents.
