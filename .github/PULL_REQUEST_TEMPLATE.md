## Summary
What problem does this change solve? What changed and why?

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
- [ ] Manual review performed, or explicitly marked not yet done

**Commands / outputs / evidence:**

**Not run / blocked / N/A:**

## Rollout, risks and review
- Deployment / migration / rollback implications:
- Open risks and follow-ups:
- Requested reviewer / decision owner:
- [ ] I verified no passwords, access tokens, unauthorized customer documents or restricted datasets are added.
- [ ] I am not representing proposed architecture, draft rules or synthetic tests as production-validated.

## Merge gate (maintainer, before merging)
GitHub Free cannot enforce these items, so the maintainer checks them by hand. See [CONTRIBUTING.md](../CONTRIBUTING.md#development-workflow-solo-maintainer).
- [ ] `docs-integrity`, `backend-harness` and `test-db-lifecycle` are green on the **final** head commit.
- [ ] A dated owner review comment is on this PR:
  - for an ordinary R0 docs change, a self-review, with GQ-12 recorded as NOT_PERFORMED;
  - for a change to CI, permissions, agent settings or merge controls, an explicit verification stating what was exercised and what was observed;
  - for R1 and above, the review required by the task's own risk decision.
- [ ] The WP ledger and execution record are updated, if this PR delivers a Work Package.
- [ ] The PR is merged with a **merge commit** by the maintainer, never by an agent.

> This PR template is a review aid; unchecked boxes do not themselves enforce merge restrictions.
