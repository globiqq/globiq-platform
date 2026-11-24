# GitHub collaboration governance

The proposed governance scaffold in this branch includes:

- [CODEOWNERS](CODEOWNERS): temporary administrative review routing for the connected repository owner; domain teams not yet configured.
- [Pull request template](PULL_REQUEST_TEMPLATE.md): scope, source status, architecture, security/data/AI impact and real test evidence.
- [Bug report template](ISSUE_TEMPLATE/bug_report.md) and [engineering-change template](ISSUE_TEMPLATE/engineering_change.md).
- [Contributor guidance](../CONTRIBUTING.md) and [security policy](../SECURITY.md).
- [Docs integrity workflow](workflows/docs-integrity.yml) (job `docs-integrity`, `contents: read`, no secrets). It runs on pull requests and pushes to `main`. The repository owner reported a successful run on commit `47cfec1`. It checks:
  - documentation source integrity against the SHA-256 inventory;
  - embedded source manifests;
  - relative Markdown links;
  - credential patterns;
  - file-size and archive restrictions.

  See [scripts/docs_integrity/README.md](../scripts/docs_integrity/README.md). It does **not** build or test application functionality, AI behaviour or the MVP, and a passing run is not evidence of implementation, build approval or production readiness.

**Not configured (deferred):**

- branch protection/rulesets;
- required status checks, which means `docs-integrity` is not yet enforced;
- required reviewer enforcement;
- repository secrets;
- deploy permissions;
- automatic CODEOWNERS review enforcement.

Verify account plan features separately. CODEOWNERS on a draft branch is not the same as an active enforced review policy.

**Review status:** this repository foundation PR has **not** received an independent review.

Do not merge this draft PR until the founder reviews and authorizes the repository foundation.
