# AI coding-agent implementation handbook — future use after signature

## Governing premise
This handbook **does not activate Claude Code**. Source policy is `../03_Agents_Team_Quality/03_CLAUDE_CODE_AGENT_OPERATING_POLICY.md`, and the review-draft instructions live at `../03_Agents_Team_Quality/templates/CLAUDE_MD_REVIEW_DRAFT.md`. Agent instructions are not security enforcement: permissions, branch rules, secrets isolation, CI and human reviews must be real.

## Workflow, one task at a time
1. **PICK:** Backend Lead selects the next eligible WP from the approved dependency-aware WBS; if blocked, do not choose an unrelated higher-risk task as a workaround.
2. **PIN:** Task packet states WP ID, source paths, hashes, approval statuses, exact operation/invariant/ADR refs, rights-qualified synthetic fixtures and known blockers.
3. **PLAN (read-only):** agent proposes specific code/test/diff/DB change and detects contradictions; raises deviation as `CHANGE_REQUEST` not silent edits.
4. **HUMAN SCOPE CHECK:** Backend Lead and proper domain/QA reviewer approve *this task's* allowable scope and test/rollback strategy.
5. **IMPLEMENT:** one coding agent edits allowlisted files in a short-lived branch; protect `main`, no self-merge, no forbidden provider/data access.
6. **VERIFY:** isolated positive + negative + regression tests, exact command/status/commit/environment/fixture SHA; do not claim unrun tests green.
7. **REVIEW:** read-only agent reviewers can find issues, **only independent humans** can satisfy human approval. Author ≠ reviewer for protected PR.
8. **ACCEPT:** QA evidence and human signoff recorded; related docs/trace/risks updated, then authorized human merges when branch/CI controls actually hold.

## Recommended agent roles
- Planning/Discovery: read-only source and task analysis.
- Backend Implementation: bounded product code and tests.
- Architecture Reviewer: diff/ownership/ADR compatibility, non-approving.
- Security/Policy Reviewer: tenant/BOLA/maker-checker/rights/stale/hold/audit, non-approving.
- QA/Test Analysis: independently assess actual oracles/logs and missing cases, non-approving.

Start with **one implementer plus independent reviewer**; parallel agents only if write surfaces/modules and dependencies are independent. Do not run five shared-workspace editors concurrently.

## Standard input/task packet
`wp_id, task_id, repo_sha, architecture_source_sha, source_refs_and_status, owner, independent_human_reviewer, dependencies_acceptance, allowed_paths, forbidden_paths, implementation_mode, relevant_operations, relevant_invariants, positive_oracles, negative_oracles, test_commands, permitted_fixture_sha, migration/rollback, policy_gate_references, approval_link`.

**Missing field ≠ infer default.** Mark `BLOCKED_SOURCE`, `BLOCKED_REVIEWER`, `BLOCKED_POLICY` or `BLOCKED_ENV` as appropriate.

## Standard output/evidence
`changed files, new/changed schema, contract impacts, tests command/exit/UTC/env/SHA, pass/fail/skip/XFAIL, negative paths, security/rights notes, migration/rollback, reviewer comment resolution, open ADR/status changes, PR URL, signer`.

## Prohibited autonomy
No auto-authorizing policies or recovered admin identity, no disabling security checks/tests, no automatic final framework/provider selection, no modifying baseline documentation to hide failures, no auto-merge/deploy, no real PDFs, no unapproved external API calls, no synthetic marketplace real supplier claims, no secret exfiltration/logging. No unreviewed install/update of dependencies.

## First future prompt pattern (PLAN ONLY)
```text
TASK: <WP-ID> | READ-ONLY PLAN
Repository SHA: <PINNED-SHA>
Sources: <PINNED SOURCE IDS/STATUS/HASHES>
Goal: <EXACT BACKEND OUTCOME>
Scope and files: <ALLOWED / FORBIDDEN>
Dependencies: <ACCEPTED PREDECESSORS OR BLOCK>
QA oracles: <POSITIVE, NEGATIVE, TENANT, VERSION, HOLDS, AUDIT>
Safety: no writes / no shell changes / no external calls / no commits.
Output: plan, risks, missing decisions, specific tests, no implementation claim.
If missing source or authority, report BLOCKED; do not guess.
```

## Next steps are not done yet
Root `CLAUDE.md`, `.claude/rules`, hooks, CI jobs, branch review controls and actual agent permissions are **not installed** by this package. Validate exact installed tool/version behaviors in a safe sandbox before enabling any automation.
