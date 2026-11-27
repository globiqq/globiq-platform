# WP-G-09 — Additional document-family and receipt subtype qualification

> **Planning packet only; status: POLICY / EXTERNAL AUTHORITY BLOCKED.** A completed Stage12 plan does not automatically authorize this specific task, provider access, data use, GitHub write, or deployment.

| Field | Source-grounded value |
|---|---|
| Increment / milestone | `GATED_BACKLOG` / `G` |
| Priority | `P1` |
| Accountable work owner (proposed) | Founder / authorized policy owner |
| Human reviewer role (proposed) | Authorized business/rightsholder + QA where applicable |
| Dependencies | WP-M5-03 |
| Risk tier | `R4-POLICY-AUTHORITY` |
| Source gate | `DEFERRED_SCOPE_QUALIFICATION` |
| Planned governance mode | PLAN;REPORT ONLY |
| Planning approval | `PENDING_FOUNDER_REVIEW` |

## Objective and acceptance boundary
Qualify remaining target families and explicit Receipt subtype individually, outside initial Invoice/PL release.

## Scope included
Qualify remaining target families and explicit Receipt subtype individually, outside initial Invoice/PL release.

## Scope excluded
No real customer documents, unapproved provider egress, autonomous commercial decision or production launch

## Architecture trace
- Module IDs: `BE-M05;BE-M08`
- Logical operations: `None recorded in source.`
- Invariants: `S4-I26;S4-I27`
- ADRs: `S10-ADR-07;S10-ADR-11`
- Source baseline: Stage12.1; Stage11 Handoff; Stage10 conditional ADR; D1; Stage4/5/6 refs as mapped
- **Important:** cited conditional ADRs and candidate SQL/API drafts are not approved frameworks, migrations or endpoints.

## Acceptance oracles
**Positive:** Each family/subtype has field extraction, review, rule and evidence acceptance.

**Negative / no-go:** No blanket 15-family support or implicit payment receipt interpretation.

## Failure / rollback design
Stop affected operation, preserve immutable state and audit, revert code safely; never delete historical decisions.

## Evidence required (future actual run)
Commit SHA + reviewed PR + command/test log + fixture hash + environment + defect/waiver record; product test NOT_RUN until actually executed.

## Agent and change-control envelope
- Agent role: Planning / Discovery (read-only).
- Permissions: NO_CODE_OR_POLICY_EFFECT.
- Quality gates: `GQ-01;GQ-02;GQ-12;GQ-15`.
- Before actual implementation, the Backend Lead MUST pin exact repository commit, verified source hashes, allowed file paths, runtime, synthetic fixture rights, commands, migration safety, independent human reviewer, and task-specific human go-ahead.
- Agents cannot grant business authority, approve their own PR, merge, deploy, disable P0 checks, or treat model output as human review.
- If authority, source, reviewer or environment is unavailable: **STOP / BLOCKED**, not an optimistic pass.

## Pending execution record
- Assigned engineer: **TBD**
- Actual task approval ID: **TBD**
- Branch / commit: **TBD**
- Test commands and environment: **TBD**
- Passed / failed / skipped tests: **NOT_RUN**
- Human review evidence: **PENDING**
- Task acceptance: **NOT_GRANTED**
