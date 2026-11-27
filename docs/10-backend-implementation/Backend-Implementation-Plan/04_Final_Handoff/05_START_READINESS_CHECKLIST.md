# Start-of-implementation readiness checklist — **not executed**

`Stage12.4 COMPLETE_AS_DOCUMENTATION` **does not check any box below**. Before telling Claude Code to write Backend product code, the Backend Lead must review/record:

- [ ] Founder signed `00_GOVERNANCE/FOUNDER_APPROVAL_RECORD.md`, with exact plan/architecture hashes.
- [ ] `globiqq/globiq-platform` HEAD reconfirmed and any unrelated changes reconciled; no stale docs/repo mismatch silently overridden.
- [ ] Verified Backend Architecture source import (D1, Stage4, Stage5, Stage6, Stage10, Stage11) with hashes/status labels; Stage9 gate OPEN visible.
- [ ] GitHub permissions and review enforcement actually verified; `main` protected when supported, or explicit human-controlled alternative with no agent write to main.
- [ ] Independent human reviewer for the initial task assigned; author cannot self-approve protected code; if unavailable `BLOCKED_REVIEWER`.
- [ ] Source/test fixtures are synthetic, permitted, deterministic, hash-pinned and do not contain customers/provider secrets.
- [ ] Agent code workspace isolated; least privileges, no unintended external egress; no unreviewed dependency installs.
- [ ] CI defined for the first task and actual runnable commands verified; documentation CI alone does not count as backend tests.
- [ ] Work Package `WP-M0-01` converted from **planning packet** to a scoped task with file allowlist, named human, explicit decision status, tests and expected evidence.
- [ ] Repo changes only through task-scoped branch and reviewable PR, no automatic merge/deploy.
- [ ] Plan for failed checks/rollback available, decision change control defined.

## First permissible task — when ready, not now
`WP-M0-01 — Pin source-of-truth and approval ledger`. Its approved output is the traceable source index, **not** building the full Backend, choosing Django, changing D1 or enabling customer documents.

## No-go defaults
If any item essential to the particular task is missing, do **not** optimistically mark READY. Keep M0 blocked by source/branch/rights/reviewer environment constraints as appropriate. A Source Index import does not approve candidate ADRs.
