# Contributing to Globiq

Globiq is a private, early-stage engineering repository. These are **proposed team working conventions**, not a substitute for business approval, data authorization, or production readiness.

## Before starting
1. Read the root [README](README.md), [documentation index](docs/README.md), and [governance guide](docs/00-governance/README.md).
2. Confirm the change's **scope, source, status, owning capability, and review authority**.
3. If a rule or architecture is only a conditional baseline or proposal, label the work accordingly. Do not implement sensitive or legal/commercial decisions without appropriate approval.
4. Confirm that all input datasets, trade documents and third-party code are legitimately usable and shareable.

## Development workflow (solo maintainer)
The Backend currently has a single maintainer, who works with Claude Code. Every change follows these steps:

1. **One branch per task, from an up-to-date `main`:** `feat/`, `fix/`, `test/`, `docs/`, `ci/` or `chore/<wp-id-or-topic>`. Nobody pushes directly to `main`, and history on `main` is never rewritten.
2. **A few meaningful, cohesive commits.** Use Conventional Commit prefixes (`feat:`, `fix:`, `test:`, `docs:`, `ci:`, `refactor:`, `chore:`). Avoid both trivial micro-commits and one oversized commit.
3. **A Draft PR into `main`.** Complete the [PR template](.github/PULL_REQUEST_TEMPLATE.md), and link the WP, sources, decisions and evidence.
4. **Green CI on the final head commit.** If a later commit is pushed, the earlier green run no longer counts.
5. **Owner review recorded in the PR.** See the review rules below.
6. **Human-controlled merge.** The maintainer merges with a **merge commit**; squash and rebase merges are disabled. The branch is then deleted. Claude Code never merges.

Never claim a skipped or unimplemented check has passed.

### Review rules
- **Ordinary R0 documentation changes.** These are docs, planning and source-of-truth records that touch nothing in the next bullet. The maintainer's dated self-review, as a PR comment, is the standard review. Independent review (GQ-12) is recorded honestly as **NOT_PERFORMED**, not as passed. No per-PR waiver is needed.
- **Changes to CI, permissions, agent settings or merge controls.** This covers `.github/workflows/`, `scripts/docs_integrity/`, `CODEOWNERS`, `.claude/`, `CLAUDE.md` and repository or Actions settings. These need **explicit owner verification** in the PR: state what was exercised and what was observed, for example that a check was run and seen to fail on bad input, that a deny rule was seen to block, or that a setting was confirmed via the API. A plain "looks good" is not enough.
- **All other work (R1 and above).** The Backend Implementation Plan's existing safety gates apply unchanged. These include P0 negative tests, the maker-checker and tenant gates, and the GQ-12 wording. How a solo maintainer satisfies them is decided **per task, based on risk**, when that work is authorized. This document neither relaxes those gates nor adds a blanket blocker.
- An AI review is assistive only and never counts as a human review.

## Design boundaries
- Keep supplier sourcing (RJ-01) independent from trade execution (RJ-02). Any handoff is explicit, authorized, and optional.
- Organize core backend responsibilities around domain boundaries. A logical module is **not automatically a separately deployed microservice**.
- AI output is candidate information with provenance and uncertainty. It does not grant permissions, commit a commercial transaction or produce a binding regulatory/compliance determination.
- Business rules, human decisions and tenant/purpose authorization must be enforced by trusted code, not by prompts, frontend-only checks, or monitoring.
- Version externally visible contracts and coordinate breaking changes across producers/consumers.
- Make failures and ambiguous/unknown results observable instead of silently assuming success.

## Tests and evidence
- Add or update relevant tests with implementation changes: unit tests local to code; integration, E2E, architecture, authorization and AI evaluation as appropriate.
- Include negative, missing, inconsistent and ambiguous inputs where relevant.
- For AI changes, document evaluation data rights, benchmark design, measured results and limitations. Synthetic fixtures are not evidence of real-world performance.
- Mark `Not run`, `Not implemented`, or `N/A` honestly in PR descriptions. The scaffold has no runnable application or application test suite yet.

## Continuous integration
Two workflows run on pull requests and on pushes to `main`. GitHub Free cannot make either one a required check, so the merge gate checks both by hand.

- **Backend harness** ([`.github/workflows/backend-harness.yml`](.github/workflows/backend-harness.yml), job `backend-harness`; WP-M0-03):
  - Runs [`tests/harness/run.py`](tests/harness/README.md) with hash-pinned dependencies.
  - Checks the harness self-tests, plus the Stage 6 candidate contracts and fixtures and the Stage 11 OpenAPI draft, all statically.
  - Enforces the negative-test convention.
  - Reports the 103 planned product tests as **NOT_RUN**.
  - A green run is `EXECUTED_REFERENCE_ONLY` evidence, never a product pass. A missing dependency is `BLOCKED_ENV` and fails the job.
  - The same workflow has a second job, `test-db-lifecycle` (WP-M0-05). It creates, smoke-tests and drops a disposable database on a job-local, digest-pinned `postgres` service, with no password, schema or migrations. It is not PostgreSQL or product evidence. See [infra/local/README.md](infra/local/README.md).
- **Docs integrity** ([`.github/workflows/docs-integrity.yml`](.github/workflows/docs-integrity.yml), job `docs-integrity`) checks documentation and repository hygiene only:
  - original-source integrity against the SHA-256 inventory;
  - embedded source manifests;
  - Backend source-of-truth pins and decision statuses;
  - relative Markdown links;
  - a credential pattern scan;
  - large-file and archive restrictions;
  - on pushes to `main` only, a **main-guard** step that fails if the new `main` head is not a pull-request merge commit.

  Details and coverage limits are in [scripts/docs_integrity/README.md](scripts/docs_integrity/README.md).
- Neither workflow builds, tests or validates application functionality, AI accuracy, security controls or the MVP. A green run means byte preservation, hygiene and static contract checks only. It is not evidence of implementation, test success, build approval or production readiness.
- If a change touches an original source file, the check fails unless an approved governance decision updates the file and its inventory entry together. Never edit baselines just to make the check pass.

## Privacy and security
- Never commit keys, tokens, passwords, real customer shipment documents, identifying pilot records, unapproved datasets, or confidential research notes.
- A `.gitignore` is not a security control; scan staged changes and history before pushing. If a secret was pushed, revoke/rotate it and coordinate history cleanup.
- Do not send documents to external AI or processing providers without explicit authorization and reviewed data handling.
- Report vulnerabilities privately under [SECURITY.md](SECURITY.md).

## Documentation and architecture decisions
- Preserve source version and approval status. Do not retroactively rewrite conditional baselines.
- Significant design decisions require an ADR drafted from [the template](docs/00-governance/adr/0000-template.md), with alternatives, consequences, status, owner/review and supersession.
- Connect requirements to designs, contracts and executable verification using the [traceability guide](docs/00-governance/traceability/README.md).
- Import project documentation only after checking confidentiality, ownership, license, authenticity, duplicate versions and SHA-256 integrity.

## Ownership and GitHub setup
`.github/CODEOWNERS` routes every review request to the single maintainer. It is **routing only and enforces nothing**. Domain-based team ownership is still a proposal.

**What GitHub can enforce.** The repository is private on a GitHub Free organization, so branch protection and rulesets are **not available**; the API returns 403. As a result, GitHub does not technically block a direct push to `main`, a merge without green CI, or a merge without review. In their place, WP-M0-02 sets up the controls below. The repository settings are applied manually by the maintainer and verified in the WP-M0-02 execution record, in [`docs/10-backend-implementation/source-of-truth/`](docs/10-backend-implementation/source-of-truth/README.md).

| Control | Type |
| --- | --- |
| Merge commits only; head branches deleted on merge; auto-merge off (repository settings) | Enforced by GitHub |
| Only GitHub-owned Actions, pinned to a full commit SHA (Actions settings) | Enforced by GitHub |
| Workflow token read-only and unable to approve PRs | Enforced by GitHub |
| `main-guard` CI step: a push to `main` that is not a PR merge commit turns `main` red | Detective: visible, but does not prevent the push |
| `.claude/settings.json` deny rules and `CLAUDE.md` | Agent guardrails only. They are not a security boundary, and other tools or people can bypass them. |
| The workflow and merge-gate checklist in this file and the PR template | Manual gate, applied by the maintainer |

**Known accepted gap.** Two other accounts currently have admin access to this repository, and nothing technical stops an admin from pushing to `main`. This is recorded as an accepted risk in the [approval ledger](docs/10-backend-implementation/source-of-truth/APPROVAL_LEDGER.md). Revisit it when the team joins Backend work.

**Upgrade path, not adopted.** On a paid GitHub plan, add a ruleset on `main` with these settings:
- require a pull request, with **0 required approvals** so a solo maintainer can still merge;
- require the `docs-integrity`, `backend-harness` and `test-db-lifecycle` status checks;
- block force pushes;
- block branch deletion.

## Definition of done (adapt to the change)
- Scope and relevant business/technical decisions linked.
- Interfaces and security boundaries reviewed.
- Changes tested to an appropriate level, with reproducible results or honest limitations.
- Documentation and open risks updated.
- A reviewer with the relevant authority signs off when required.
- Deployment/rollback and customer-data permissions considered for production-facing changes.

**Current status:** governance scaffold; final team policy and release gates still require explicit approval.
