# Contributing to Globiq

Globiq is a private, early-stage engineering repository. These are **proposed team working conventions**, not a substitute for business approval, data authorization, or production readiness.

## Before starting
1. Read the root [README](README.md), [documentation index](docs/README.md), and [governance guide](docs/00-governance/README.md).
2. Confirm the change's **scope, source, status, owning capability, and review authority**.
3. If a rule or architecture is only a conditional baseline or proposal, label the work accordingly. Do not implement sensitive or legal/commercial decisions without appropriate approval.
4. Confirm that all input datasets, trade documents and third-party code are legitimately usable and shareable.

## Development workflow
- Branch from `main` into a short-lived branch: `feat/<topic>`, `fix/<topic>`, `test/<topic>`, `docs/<topic>`, or `chore/<topic>`.
- Keep commits narrow and descriptive, using Conventional Commit prefixes such as `feat:`, `fix:`, `test:`, `docs:`, `refactor:`, or `chore:`.
- Prefer a draft PR while requirements, interfaces, evidence or decisions are unsettled.
- Link associated issues, requirements, decisions and evidence. Complete the [PR template](.github/PULL_REQUEST_TEMPLATE.md).
- The person authoring a PR should seek another authorized reviewer when available; self-review is not independent approval.
- Do not merge until the required human review and **actually configured** checks are satisfied. Never claim a skipped or unimplemented test has passed.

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
- The only CI workflow is **Docs integrity** ([`.github/workflows/docs-integrity.yml`](.github/workflows/docs-integrity.yml), job `docs-integrity`). It runs on pull requests and pushes to `main`. The repository owner reported a successful run on commit `47cfec1`.
- It checks documentation and repository hygiene only:
  - original-source integrity against the SHA-256 inventory;
  - embedded source manifests;
  - relative Markdown links;
  - a credential pattern scan;
  - large-file and archive restrictions.

  Details and coverage limits are in [scripts/docs_integrity/README.md](scripts/docs_integrity/README.md).
- It does **not** build, test or validate application functionality, AI accuracy, security controls or the MVP. A green run means byte preservation and hygiene only. It is not evidence of implementation, test success, build approval or production readiness.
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
`.github/CODEOWNERS` initially uses one administrative account as a **temporary review routing fallback**. Domain-based team ownership is still proposed and must be agreed with the founder, mapped to real GitHub identities and reviewed before activation. The presence of CODEOWNERS does not by itself enforce approval rules; confirm plan/branch policies in repository settings.

**Current state:**
- Branch protection and rulesets for `main` are **deferred** and not yet configured, so the `docs-integrity` check and reviews are not enforced.
- The repository foundation pull request has **not** received an independent review. Self-review is not independent approval.
- Merging still requires explicit founder authorization.

## Definition of done (adapt to the change)
- Scope and relevant business/technical decisions linked.
- Interfaces and security boundaries reviewed.
- Changes tested to an appropriate level, with reproducible results or honest limitations.
- Documentation and open risks updated.
- A reviewer with the relevant authority signs off when required.
- Deployment/rollback and customer-data permissions considered for production-facing changes.

**Current status:** governance scaffold; final team policy and release gates still require explicit approval.
