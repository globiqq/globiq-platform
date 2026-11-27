# Claude Code and general coding-agent operating policy

**Applies after Stage12.4 signed. Not active in any repository today.** Design target: Claude Code or other coding agents, not model-specific business authority.

## Agent roles, NOT approval roles
1. **Planning/Discovery Agent** — read pinned Backend docs and actual repo, detect conflicts, propose bounded task-level steps with exact source IDs; no product write during plan.
2. **Backend Implementation Agent** — edit only approved task file allowlist / branch; implement code plus tests; cannot expand public API or change D1, ADR or permissions without escalation.
3. **Backend Architecture Reviewer Agent** — inspect diff read-only, find violations of domain ownership, application ports, code layout, circular deps, schema drift; produces findings, never 'approved'.
4. **Security/Policy Reviewer Agent** — read-only threat/negative-test review: BOLA, role/tenant rights, human maker independence, stale versions, holds, Viewer redaction, audit. It cannot grant rights.
5. **QA/Test Analysis Agent** — compares actual executed commands, results and test matrix; suggests missing tests; must mark `NOT_RUN`, `XFAIL_REFERENCE`, skipped/failed faithfully.

**Start simple:** Planning + one Backend Implementer + independent read-only reviewer. Multiple subagents only on explicit independent subtasks; not 5 editors sharing workspace. No tool autonomy beyond specifically authorized task mode. Do not use unattended autonomous repo-wide agents for protected changes.

## Modes
`DISCOVER` read-only source inventory; `PLAN` read-only approach and test plan; `IMPLEMENT` only after named human approves scope; `REVIEW` read-only diff + evidence; `VERIFY` execute preapproved safe tests in isolated environment; `REPORT` evidence and escalations. Plan/Review MUST NOT mutate code.

## Mandatory input packet
`wp_id`, task id, objective, module and exact operation refs, source pin + decision status, dependencies, safe synthetic fixtures and rights, allowed/forbidden paths, runtime env, positive+negative oracles, test commands (validated), migration/rollback if relevant, escalation threshold, reviewer name/role and explicit approval ID. No task packet -> no implementation.

## Mandatory output
Change summary, changed-file diff list, explanation of invariant impacts, actual commands with exit code & run environment, tests executed/skipped, CI link once available, hashes for fixtures, security/rights notes, architectural deviations/escalations, rollback, review requests. `Done` never sufficient.

## Absolute 'not allowed' defaults
No direct `main` writes, no automatic merge/approval/release/deploy, no privilege bypass, no disabling tests/CI, no secrets, no real customer data, no external OCR calls without specific rights, no autonomous rule publishing/finding closure/admin recovery, no global migrations, no unreviewed dependency install or license, no invented benchmark/validation evidence, no changing D1 policy/Stage10 statuses to make tests green.

## Reference semantics
A repository `CLAUDE.md` is instructions, **not an enforcement boundary**. Enforcement also requires constrained credentials, actual GitHub controls, filesystem/container boundaries, approval gates and CI. Claude Code settings and hook behavior depend on installed version; verify with official documentation and a safe isolated test before enabling. `templates/CLAUDE_MD_REVIEW_DRAFT.md` is not yet committed or loaded.
