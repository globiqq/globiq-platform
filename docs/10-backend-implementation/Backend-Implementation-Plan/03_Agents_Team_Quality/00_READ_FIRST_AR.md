# Globiq — Backend Implementation Stage 12.3
## AI Coding Agents, Human Team & Quality Governance (v0.1)

**Scope: Backend implementation plan ONLY.** FE and AI/Data deliver their own systems; this package governs Backend-facing interfaces, acceptance of their input/output, and coordination only.

**Stage status:** `PREPARED_FOR_FOUNDER_REVIEW` — governance proposal; **not deployed, not installed in GitHub, not approved for Claude Code execution**. `Stage12.1` strategy and `Stage12.2` 53 executable-path + 9 gated WPs are unchanged. Stage12.4 will consolidate the final plan before ANY Claude Code product implementation.

### Read order
1. `01_BACKEND_SCOPE_AND_OPERATING_MODEL.md` — authority and out-of-scope boundaries.
2. `02_TEAM_RACI_AND_REVIEW_AUTHORITY.md` — who decides, builds, reviews and signs.
3. `03_CLAUDE_CODE_AGENT_OPERATING_POLICY.md` — AI agent modes and tasks.
4. `04_CONTEXT_PROVENANCE_AND_INSTRUCTION_HIERARCHY.md` — source-of-truth and conflicts.
5. `05_TASK_TO_PR_WORKFLOW.md` — end-to-end task to PR.
6. `06_PERMISSIONS_SANDBOX_AND_SUPPLY_CHAIN.md` — safety and access.
7. `07_QUALITY_GATES_DOR_DOD.md` — acceptance evidence.
8. `08_PARALLEL_AGENTS_AND_BRANCH_STRATEGY.md` — edit isolation.
9. `09_CHANGE_CONTROL_AND_POLICY_EXCEPTIONS.md` — escalation.
10. `10_COST_CONTEXT_AND_REPORTING.md` — agent usage, checkpoints, costs.
11. `11_FOUNDER_EXPLANATION_AR.md` — straightforward explanation.
12. `12_STAGE12_4_HANDOFF.md` — next planning stage and no-go.

### Registers and ready-to-review templates
`registers/WP_AGENT_GOVERNANCE_MAP.csv` maps **all 62** prior WPs without editing their owners or gates. `registers/QUALITY_GATE_REGISTER.csv`, `registers/AGENT_ROLE_MATRIX.csv`, `registers/ESCALATION_AND_AUTHORITY.csv`, `registers/GOVERNANCE_TEST_CASES.csv` are proposals. Templates under `templates/` and case `examples/WP-M3-06_REVIEW_PACKET_EXAMPLE.md` are **offline planning artifacts**; do not copy them into GitHub as active agent configuration until founder signs Stage12 final plan and the team verifies installed Claude Code settings/version and CI controls.

### Explicit non-claims
- No Product Backend code, real PR, GitHub configuration, `CLAUDE.md`, subagent or CI enforcement was created or changed.
- No real customer, provider egress, live catalog source, bank/customs, or commercial approvals.
- No Stage9 product runtime validation gate closure.
- No `S10-ADR-01..11` auto acceptance; D1.31 still RECOMMENDED and separate policy gates remain BLOCKED.
- No artificial estimates, execution evidence or team signoffs.
