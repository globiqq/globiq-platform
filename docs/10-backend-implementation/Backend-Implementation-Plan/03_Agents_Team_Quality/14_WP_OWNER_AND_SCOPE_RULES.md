# Work-package classification and boundaries

The **source** Stage12.2 WBS is unchanged, and this package adds oversight, not new delivery scope. Any source WP with external FE or AI/Data owner remains a **Backend interface/acceptance** dependency, not a full AI/FE implementation work plan.

Classification by risk:
- `R0-DOCS` source pins, planning, documentation, no protected effects; still integrity review.
- `R1-TEST-TOOL` test harness, synthetic fixtures, isolated setup; ensure secrets/provider egress absent.
- `R2-BACKEND-BEHAVIOR` business logic, API, state changes; actual tests & independent review.
- `R3-PROTECTED-STATE` tenant/role/rights/maker/review/link/compare/hold/audit/migrations/worker impacts; P0 negative tests, QA+independent domain/security-capable human and explicit fallback no-go.
- `R4-POLICY-AUTHORITY` `WP-G-*` and decisive release/ADR/rights gates; **human authority only**, no AI implementation or auto-approval.

See `registers/WP_AGENT_GOVERNANCE_MAP.csv` for all 62 work packages with copied owner/reviewer/status from Stage12.2, agent role recommendation, approval authority and required checks. No agent is assigned to a real person without authorization.
