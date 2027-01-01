# Contributing to Globiq

Globiq is a **public**, early-stage engineering repository. Anyone can read committed contents; do not commit credentials, customer documents, personal data, confidential notes, or unapproved/licensed datasets. These are **proposed team working conventions**, not a substitute for business approval, data authorization, or production readiness.

## Before starting
1. Read the root [README](README.md), [documentation index](docs/README.md), and [governance guide](docs/00-governance/README.md).
2. Confirm the change's **scope, source, status, owning capability, and review authority**.
3. If a rule or architecture is only a conditional baseline or proposal, label the work accordingly. Do not implement sensitive or legal/commercial decisions without appropriate approval.
4. Confirm that all input datasets, trade documents and third-party code are legitimately usable and shareable.

## Development workflow (solo maintainer)
The Backend currently has a single maintainer, who works with Claude Code. Every change follows these steps:

1. **One branch per task, from an up-to-date `main`:** `feat/`, `fix/`, `test/`, `docs/`, `ci/` or `chore/<wp-id-or-topic>`. Nobody pushes directly to `main`, and history on `main` is never rewritten.
2. **A few meaningful, cohesive commits.** Use Conventional Commit prefixes (`feat:`, `fix:`, `test:`, `docs:`, `ci:`, `refactor:`, `chore:`). Avoid both trivial micro-commits and one oversized commit.
3. **A Draft PR into `main`.** Complete the [PR template](.github/PULL_REQUEST_TEMPLATE.md), and link the relevant sources, decisions and evidence. A Backend change also links its WP.
4. **Green CI on the final head commit.** If a later commit is pushed, the earlier green run no longer counts.
5. **Review recorded in the PR.** See the review rules below. A Backend change needs Founder verification (FLV-3) and, for a task delivery, acceptance in the approval ledger (FLV-4).
6. **Human-controlled merge.** After green CI on the final commit, and for a Backend task delivery after its acceptance, the maintainer merges with a **merge commit**; squash and rebase merges are disabled. The branch is then deleted. Claude Code never merges.

Never claim a skipped or unimplemented check has passed.

### Review rules

#### Every change
- The workflow above: a task branch, a PR, green CI on the final head and a human merge by merge commit. No direct push to `main`, and no agent merge or deploy.
- A dated maintainer review comment on the PR. AI review is assistive only and never counts as a human review.
- A skipped, blocked or unrun check is never reported as passed.
- **Changes to CI, permissions, agent settings or merge controls.** This covers `.github/workflows/`, `scripts/docs_integrity/`, `CODEOWNERS`, `.claude/`, `CLAUDE.md`, this file, the PR template and repository or Actions settings. The maintainer's comment must state what was **exercised and observed**, for example that a check was run and seen to fail on bad input, that a deny rule was seen to block, or that a setting was confirmed via the API. A plain "looks good" is not enough.

#### Which changes are Backend changes
A change is a **Backend change** if any part of it:
- changes server-side behaviour, authorization, tenancy, persistence, migrations, audit, worker command paths or job and storage handling, or the contracts the Backend serves, **wherever the file is**;
- touches `apps/api/`, `packages/contracts/`, `tests/harness/`, `tests/fixtures/`, `scripts/dev/`, `scripts/docs_integrity/` (it guards the Backend sources and pins), `infra/`, `.github/workflows/backend-harness.yml`, `docs/09-backend-architecture/` or `docs/10-backend-implementation/`;
- changes the Backend rules in this file, `CLAUDE.md` or the PR template.

A **mixed** PR (Backend plus another workstream) meets the Backend rules below for its Backend part, including every security gate that part triggers. If it is unclear whether a change is Backend, treat it as Backend until the maintainer records otherwise in the PR.

A change with **no Backend part** needs only the rules under "Every change". It needs no Backend Work Package ID, GQ-12 status, FLV item or Backend approval-ledger entry. This document defines no further review policy for other workstreams.

#### Backend changes: Founder-Led Verification
Every Backend change follows **Founder-Led Verification (FLV)**, from [Plan v1.1 Governance Amendment A1](docs/10-backend-implementation/plan-amendments/v1.1/GOVERNANCE_AMENDMENT.md), [approved](docs/10-backend-implementation/plan-amendments/v1.1/APPROVAL_RECORD.md) as ledger event L-024 and effective from 2026-11-29 04:07:35 UTC. Its text still carries the pre-approval banner, because the approved files are kept byte-identical. The amendment is authoritative; this is the working summary.

Independent human **code** review is not a mandatory engineering gate. This does not change who may decide product, business, rights, recovery or release questions.

| Rule | Requirement |
| --- | --- |
| **FLV-1** Reviewable PR | A task branch and a reviewable PR targeting `main`. No direct push to `main`. |
| **FLV-2** Passing CI | All required checks are configured and pass on the final PR head. `SKIP`, `BLOCKED_ENV`, `NOT_RUN` or a failure is never a pass. |
| **FLV-3** Founder verification | A dated PR comment by the Founder / Backend Lead stating what was examined: the diff against the allowed scope, sources and decision statuses, tests and results, CI run IDs and residual risks. A plain "looks good" is not enough. |
| **FLV-4** Evidence-based acceptance | Task acceptance is a ledger event citing the FLV-3 comment, the CI runs and the execution record. `EXECUTED_REFERENCE_ONLY` is never a product pass. |
| **FLV-5** Human-controlled merge | Only a human maintainer merges, by merge commit, after acceptance and green CI on the final commit. Agents never merge, deploy or approve. |
| **FLV-6** Honest labels | The status is `FOUNDER_VERIFIED`. GQ-12 is recorded as "independent review NOT_PERFORMED (not required under v1.1)". Never call owner or AI review `REVIEWED`, independent or peer review. AI review is assistive only. |
| **FLV-7** Security-sensitive code | The mandatory evidence below. |
| **FLV-8** Milestone exit | A Founder milestone verification record and a ledger exit event, labelled `EXITED_ON_FOUNDER_VERIFICATION (independent review NOT_PERFORMED)`. Every other exit and no-go criterion applies. |
| **FLV-9** Founder unavailable | The task is `BLOCKED_REVIEWER`. No auto-accept, and no bypass by admin grant. |

**FLV-7: security-sensitive code.** This covers `R2-BACKEND-BEHAVIOR` work that touches authorization, and all `R3-PROTECTED-STATE` work: tenant, role, membership, rights, maker-checker, Review/Link/Compare, holds, audit, migrations, worker command paths and protected state. In addition to FLV-1 to FLV-6, each of these is mandatory, and **blocks if it fails or is not executed**:
- **(a)** the applicable **P0 negative-path tests** (tenant/BOLA, revocation, maker-checker including the same person across accounts and an unknown maker, rights, stale version, hold, audit, and idempotency or concurrency), executed against the actual product (`EXECUTED_PRODUCT`);
- **(b)** **real PostgreSQL** integration evidence wherever persistence, isolation, migrations, RLS or concurrency is affected; SQLite or mocks are never accepted;
- **(c)** **fail-closed authorization**: unknown or missing membership, role, rights or scope is denied, shown by tests;
- **(d)** **audit verification**: a protected mutation and its audit record commit atomically, and an audit failure produces no effect;
- **(e)** a **per-Work-Package risk acceptance** ledger event, before merge, accepting the residual risk of no independent review and naming the compensating evidence;
- **(f)** for internal **worker command paths**, explicit coverage of their bypass tests and code review in the FLV-3 comment (D1, conflict C-1).

No waiver, reclassification of a P0 test to P1, or "known failure" can unblock FLV-7.

For a Backend change, the FLV-3 comment also serves as the maintainer review comment, including the exercised-and-observed statement where it applies.

**Not changed by v1.1.** These still apply in full:
- product maker-checker and the product's own independent Reviewer role;
- business and commercial-rule authority, legal and data rights, real data and provider egress;
- two-person emergency admin recovery;
- QA-owned approvals (for example, oracles approved before code), handled per task in the Work Package authorization event until decided (C-3);
- protected-state restrictions, P0 no-go rules and release gates;
- the unresolved conflicts C-1 to C-6 in the [approval record](docs/10-backend-implementation/plan-amendments/v1.1/APPROVAL_RECORD.md).

**History.** The earlier solo-maintainer rule R-001 (L-011) is superseded where it differs from v1.1. Its general expectations, a dated maintainer comment and explicit verification for control changes, stay under "Every change" above. Its original wording is preserved [at commit `cea58b8`](https://github.com/globiqq/globiq-platform/blob/cea58b862eac6ddcb10c88994a2166cb0642af4d/CONTRIBUTING.md#review-rules). Past reviews, waivers and `NOT_PERFORMED` statuses are not relabelled.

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
Three workflows run on pull requests and on pushes to `main`. GitHub Free supports branch protection rules and repository-level rulesets for public repositories, including required status checks. A workflow is not a required check merely because it runs: an active rule targeting `main` must explicitly require it. Until the active `main` configuration is verified, the maintainer checks all three workflows manually.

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
- **Frontend CI** ([`.github/workflows/frontend-ci.yml`](.github/workflows/frontend-ci.yml), job `frontend-ci`) installs `apps/web` from its lockfile, runs its tests and builds it. Commands and failure handling are in [apps/web/README.md](apps/web/README.md#continuous-integration).
- The Backend harness and Docs integrity workflows do not build or test the applications, and Frontend CI covers only the Frontend's own tests and build. A green run of the three is not evidence of AI accuracy, security controls, the MVP, build approval or production readiness.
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

**What GitHub can enforce.** The repository is public on a GitHub Free organization. GitHub Free supports branch protection rules and repository-level branch/tag rulesets for public repositories, including required status checks. These controls apply only when an applicable rule is configured and active. At the time of this update, the repository-level `AI` ruleset exists but is **disabled**; branch-protection settings have not been verified here. Do not assume direct pushes or merges are blocked by GitHub unless the active `main` configuration confirms it. Until a repository admin verifies and records the current protections, the maintainer must apply the manual merge gate described in this document. Reconcile the historical WP-M0-02 execution record with the current settings before relying on it.

| Control | Type |
| --- | --- |
| Merge commits only; head branches deleted on merge; auto-merge off (repository settings) | Enforced by GitHub |
| Only GitHub-owned Actions, pinned to a full commit SHA (Actions settings) | Enforced by GitHub |
| Workflow token read-only and unable to approve PRs | Enforced by GitHub |
| `main-guard` CI step: a push to `main` that is not a PR merge commit turns `main` red | Detective: visible, but does not prevent the push |
| `.claude/settings.json` deny rules and `CLAUDE.md` | Agent guardrails only. They are not a security boundary, and other tools or people can bypass them. |
| The workflow and merge-gate checklist in this file and the PR template | Manual gate, applied by the maintainer |

**Known access risk.** Two other accounts currently have admin access to this repository. Whether an admin can push directly to `main` depends on the active branch-protection/ruleset configuration and bypass permissions; verify those settings rather than assuming admin access is constrained. This risk is recorded as accepted in the [approval ledger](docs/10-backend-implementation/source-of-truth/APPROVAL_LEDGER.md). Revisit it when the team joins Backend work.

**Recommended `main` protection (configuration to verify).** Review the existing disabled `AI` ruleset first, then configure an active branch protection rule or repository-level ruleset on `main` with these settings:
- require a pull request, with **0 required approvals** so a solo maintainer can still merge;
- require the `docs-integrity`, `backend-harness` and `test-db-lifecycle` status checks;
- block force pushes;
- block branch deletion.

## Definition of done (adapt to the change)
- Scope and relevant business/technical decisions linked.
- Interfaces and security boundaries reviewed.
- Changes tested to an appropriate level, with reproducible results or honest limitations.
- Documentation and open risks updated.
- The review is recorded (for a Backend change, Founder verification, FLV-3). Where a business, rights, legal, product maker-checker, recovery or release decision is needed, the person with that authority signs off; engineering verification never substitutes for it.
- Deployment/rollback and customer-data permissions considered for production-facing changes.

**Current status:** governance scaffold; final team policy and release gates still require explicit approval.
