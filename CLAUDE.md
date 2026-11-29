# Globiq — working rules for Claude Code

Guidance for the agent. The real controls are CI, the maintainer's manual merge gate and the GitHub settings described in [CONTRIBUTING.md](CONTRIBUTING.md#development-workflow-solo-maintainer). `.claude/settings.json` adds deny rules as a guardrail; it is not a security boundary.

## Git
- Work only on a task branch created from up-to-date `main` (`docs/`, `feat/`, `fix/`, `test/`, `ci/` or `chore/<wp-id-or-topic>`). Never commit or push to `main`, and never force-push or rewrite pushed history.
- Make a few cohesive Conventional Commits. End every commit with the attribution trailer the session specifies.
- Push, open or update a PR, or change GitHub state only when the maintainer asks. Open PRs as Drafts targeting `main`.
- **Never merge a PR, and never change repository, Actions or permission settings.** The maintainer does both.

## Sources and status
- Cite Backend sources through [`docs/10-backend-implementation/source-of-truth/`](docs/10-backend-implementation/source-of-truth/README.md). A missing or conflicting source means STOP; never assume approval.
- Never edit files under `docs/09-backend-architecture/Backend-Architecture/` or `docs/10-backend-implementation/Backend-Implementation-Plan/`, which hold the protected originals. Never promote a decision status, and never mark a skipped check or a review as passed. Independent review that did not happen is recorded as `NOT_PERFORMED`.
- Work only on a Work Package the maintainer has authorized, within its stated scope. Approval ledger events are appended; never edit or delete a past event.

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
