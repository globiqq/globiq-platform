## Summary
What problem does this change solve? What changed and why?

## Workstream
Which changes are Backend changes is defined in [CONTRIBUTING.md](../CONTRIBUTING.md#which-changes-are-backend-changes). If unsure, tick Backend.
- [ ] **Backend, or mixed with a Backend part.** Complete the "Backend only" items below.
- [ ] **No Backend part** (state the workstream). Skip the "Backend only" items.

## Source and approval status
- Related issue(s) / requirement(s):
- Source baseline / ADR / decision ID:
- Approval status: Draft / Conditional / Founder direction / Approved / N/A
- Affected journey(s): RJ-01 sourcing / RJ-02 trade execution / Shared / N/A

## Scope and architecture
- Changed capability/module(s):
- Any changes to API contracts, persistence ownership, worker/process boundaries or deployment? Explain.
- Does this create a dependency between sourcing and trade execution? If yes, justify and document authorization.

## Security, data and AI impact
- Tenant boundaries / role or rights checks affected:
- Real/private data, third-party datasets, provider calls, retention or confidentiality impact:
- AI output or human-approval behavior affected? Include provenance, unknown states and refusal/failure handling where relevant.

## Validation
State only checks that **actually ran**; list skipped/unavailable ones.
- [ ] Relevant tests passed (list commands/results below)
- [ ] Security / negative / tenant tests reviewed where applicable
- [ ] AI evaluations and dataset permissions documented where applicable
- [ ] Documentation / traceability / ADRs updated where applicable
- [ ] Maintainer review recorded (Backend: Founder verification, FLV-3), or explicitly marked not yet done

**Commands / outputs / evidence:**

**Not run / blocked / N/A:**

## Security-sensitive code (FLV-7, Backend only)
Within a Backend change, applies to `R2-BACKEND-BEHAVIOR` work touching authorization and to all `R3-PROTECTED-STATE` work (tenant, role, membership, rights, maker-checker, Review/Link/Compare, holds, audit, migrations, worker command paths, protected state). Every applicable item **blocks** if it fails or is not executed. See [CONTRIBUTING.md](../CONTRIBUTING.md#review-rules).
- [ ] Not security-sensitive (state why):
- [ ] (a) Applicable P0 negative-path tests executed against the actual product
- [ ] (b) Real PostgreSQL integration evidence, where persistence, isolation, migrations, RLS or concurrency is affected
- [ ] (c) Fail-closed authorization shown by tests
- [ ] (d) Audit verification: atomic with the mutation; audit failure produces no effect
- [ ] (e) Per-Work-Package risk acceptance ledger event, recorded before merge
- [ ] (f) Worker command paths: bypass tests and code review covered in the Founder verification comment

## Rollout, risks and review
- Deployment / migration / rollback implications:
- Open risks and follow-ups:
- Requested reviewer / decision owner (Backend: the Founder verifier), and any product, business, rights, QA or release owner needed:
- [ ] I verified no passwords, access tokens, unauthorized customer documents or restricted datasets are added.
- [ ] I am not representing proposed architecture, draft rules or synthetic tests as production-validated.

## Merge gate (maintainer, before merging)
GitHub Free cannot enforce these items, so the maintainer checks them by hand. See [CONTRIBUTING.md](../CONTRIBUTING.md#development-workflow-solo-maintainer).

**Every change**
- [ ] `docs-integrity`, `backend-harness` and `test-db-lifecycle` are green on the **final** head commit.
- [ ] A dated maintainer review comment is on this PR. For CI, permission, agent-setting or merge-control changes it states what was exercised and observed.
- [ ] The PR is merged with a **merge commit** by a human maintainer, never by an agent.

**Backend only** (skip if there is no Backend part)
- [ ] The comment is a Founder verification (FLV-3): diff against scope, sources and statuses, tests and results, CI run IDs and residual risks.
- [ ] Independent review is recorded honestly: "GQ-12 NOT_PERFORMED (not required under v1.1)". Owner or AI review is never labelled independent.
- [ ] For security-sensitive code, every applicable FLV-7 item above is met.
- [ ] For a task delivery, acceptance is recorded in the approval ledger (FLV-4).
- [ ] The WP ledger and execution record are updated, if this PR delivers a Work Package.

> This PR template is a review aid; unchecked boxes do not themselves enforce merge restrictions.
