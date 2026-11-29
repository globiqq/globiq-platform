# GitHub collaboration setup

| File | Purpose |
| --- | --- |
| [CODEOWNERS](CODEOWNERS) | Routes review requests to the single Backend maintainer. **Routing only; enforces nothing.** |
| [Pull request template](PULL_REQUEST_TEMPLATE.md) | Scope, source status, security/data/AI impact, real test evidence and the **merge gate** checklist. |
| [Bug report](ISSUE_TEMPLATE/bug_report.md) and [engineering change](ISSUE_TEMPLATE/engineering_change.md) templates | Issue intake. |
| [Docs integrity workflow](workflows/docs-integrity.yml) | Job `docs-integrity`, run on PRs and on pushes to `main`. Token is `contents: read`; no secrets. Covers documentation integrity and hygiene, plus the `main-guard` step on pushes to `main`. See [scripts/docs_integrity/README.md](../scripts/docs_integrity/README.md). |
| [Backend harness workflow](workflows/backend-harness.yml) | Jobs `backend-harness` and `test-db-lifecycle` (WP-M0-05: create, smoke and drop a disposable database on a digest-pinned `postgres` service, with no password or schema), run on PRs and on pushes to `main`. Token is `contents: read`; no secrets. It installs hash-pinned dependencies from PyPI and runs the WP-M0-03 harness: static contract checks, with product tests reported NOT_RUN. See [tests/harness/README.md](../tests/harness/README.md). |

The workflow, the review rules and the list of controls GitHub actually enforces are in [CONTRIBUTING.md](../CONTRIBUTING.md#development-workflow-solo-maintainer).

**Plan limits:**
- The repository is private on GitHub Free, so **branch protection, rulesets and required status checks are not available**. CODEOWNERS approval is not enforced.
- Merges are human-controlled, using the manual merge gate in the PR template.
- A green `docs-integrity` or `backend-harness` run shows documentation integrity, hygiene and static contract checks only. It is not evidence of implementation, test success or production readiness.
