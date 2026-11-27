# Work-package → bounded task → reviewed PR → evidence-based acceptance

## Planning only here
Stage12.2 53 WPs are planning units. During implementation after **Stage12.4 approval**, each WP decomposes into controlled tasks, usually one bounded PR; gate-specific WPs may produce a signed policy decision rather than code. No fixed universal 'one WP = one PR'.

| Step | Actor | Required proof / stopping point |
|---|---|---|
| 0. Scope | Backend Lead | Choose WP from source WBS; verify predecessors and gate status |
| 1. Ready check | Lead + QA | Source refs, reviewed positive/negative oracles, rights and allowed paths, human reviewer, candidate choice status |
| 2. Plan | Planning Agent | Exact files/interfaces/tests, risks and unresolved decisions; read-only |
| 3. Plan approval | Lead | Approve bounded task, branch, mode and risk tier; no auto start |
| 4. Implement | Backend Agent / engineer | One short-lived task branch, no direct main or unapproved edits; implement tests as well as code |
| 5. Verify | QA/CI | Actual commands, P0 negative cases, platform/security and schema/contract checks; source/product distinction |
| 6. Review | Independent human + agent-assisted checks | Architecture, tenancy, policy, migrations, secrets and test diff; resolve comments |
| 7. Merge gate | Authorized human | Required checks actually configured + passed; fallback recorded human-controlled merge when features unavailable |
| 8. Acceptance | Backend Lead / domain authority if needed | Commit SHA, PR ID, evidence IDs, signer/time/scope; `ACCEPTED_TASK` not release |
| 9. Reflect | Backend Lead + QA | Update WP/status, source trace, ADR proposal if changed, test matrix and follow-up |

## Required stop reasons
`SOURCE_MISSING`, `ADR_CONFLICT`, `UNAPPROVED_POLICY`, `TENANT_SECURITY_FAILURE`, `DATA_RIGHTS_UNKNOWN`, `MIGRATION_IRREVERSIBLE`, `UNSAFE_EXTERNAL_EGRESS`, `TEST_ORACLE_INVALID`, `UNAPPROVED_DEPENDENCY`, `CONCURRENT_SHARED_OWNER_EDIT`, `NO_INDEPENDENT_REVIEWER`.

## PR strategy
- Branch: `feat/backend-<taskid-short>` / `test/backend-<taskid-short>` / `chore/backend-<taskid-short>` (proposal; align actual repo conventions when adopted).
- PR body: task/WP, source/ADR status, API/schema impacts, owner and reviewers, positive/negative test logs, skipped/blocked, rollback, rights, privacy.
- Draft PR if policy or contract still conditional. Never transform draft status into accepted by merging documentation alone.
- Require versioned OpenAPI/schema/consumer coordination when altering public DTO. No direct vendor credentials or real customer source document in PR artifacts.
