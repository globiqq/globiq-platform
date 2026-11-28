# Backend approval ledger

**Append-only.** Add new events at the bottom, and never edit or delete a past row. To correct an event, add a new row that names the event it supersedes. This ledger records **what was decided, by whom, and with what scope**. It does not create authority: each row is only as valid as the actor's authority and evidence.

The original planning records stay unchanged and authoritative for their own content. These are [`FOUNDER_APPROVAL_RECORD.md`](../Backend-Implementation-Plan/00_GOVERNANCE/FOUNDER_APPROVAL_RECORD.md), [`WORK_PACKAGE_ACCEPTANCE_LEDGER.csv`](../Backend-Implementation-Plan/04_Final_Handoff/registers/WORK_PACKAGE_ACCEPTANCE_LEDGER.csv) and the task packets. Their current values are pinned in [`DECISION_STATUS_PINS.csv`](DECISION_STATUS_PINS.csv), and CI fails if they change without the pins being updated.

## Current state (summary of the events below)

| Subject | State |
| --- | --- |
| Backend Implementation Plan v1.0, founder acceptance | **PENDING**: the record is unsigned |
| WP-M0-01, task authorization | **GRANTED, task-scoped and docs-only** (L-002) |
| WP-M0-01, independent human review (GQ-12) | **PENDING** |
| WP-M0-01, task acceptance | **NOT_GRANTED** |
| WP-M0-02 and every later Work Package | **NOT AUTHORIZED** |
| D1.01–D1.30 | `ACCEPTED`, as recorded in the D1 source (not re-approved here) |
| D1.31, `BE-D1-E-*`, `S10-ADR-01…11` | Not accepted: recommended, gated or deferred as recorded |
| Framework selection; Stage 9 product runtime gate | **OPEN** |

## Events

| ID | Date (UTC) | Subject | Decision | Actor (role) | Evidence | Scope / exclusions |
| --- | --- | --- | --- | --- | --- | --- |
| L-001 | 2026-11-28 | Plan v1.0 founder acceptance | **PENDING**: carried forward from the original, not changed here | — | [`FOUNDER_APPROVAL_RECORD.md`](../Backend-Implementation-Plan/00_GOVERNANCE/FOUNDER_APPROVAL_RECORD.md): "Decision selected: **PENDING**" | Not an approval. The signer must fill in the original record or record a superseding event here with a verifiable signature or approval link. |
| L-002 | 2026-11-28 | WP-M0-01 task authorization | **GRANTED**: task-scoped go-ahead for WP-M0-01 only | Mohamed Ayman (repository owner; WP-M0-01 accountable owner role "Founder / Backend Lead") | Explicit instruction in a recorded Claude Code session, 2026-11-28, choosing "task-scoped go-ahead". This is an instruction, not a signature. | **In scope:** docs-only (`R0-DOCS`) source pins, a consistency checker, this ledger, the execution record and navigation links, on a task branch with a reviewable PR.<br>**Excluded:** plan acceptance; WP-M0-02+; framework, ADR or D1 status changes; real customer data; provider egress; merge or deploy. |
| L-003 | 2026-11-28 | WP-M0-01 independent human review (GQ-12) | **PENDING** | Proposed reviewer role: Aya / QA, plus founder architecture review | — | The author cannot self-approve, and an AI review does not count. If no eligible reviewer is available, the task is `BLOCKED_REVIEWER`. |
| L-004 | 2026-11-28 | D1 decisions `BE-D1-DEC-01…30` | `ACCEPTED` as recorded: carried forward, not re-approved | Founder (D1 source owner) | [`DECISION_REGISTER.csv`](../../09-backend-architecture/Backend-Architecture/D1_Identity_Authorization_and_Trust_Boundaries/registers/DECISION_REGISTER.csv) | Accepted within D1's documented scope only. `BE-D1-DEC-31` is recorded twice, and both rows are `RECOMMENDED`; source issue `S10-SRC-01` is still open. |
| L-005 | 2026-11-28 | Canonical ADRs `S10-ADR-01…11` | **Not accepted**: recommended, policy- or scope-gated, or deferred (`S10-ADR-02`, framework) as recorded | — | [`CANONICAL_ADR_REGISTER.csv`](../../09-backend-architecture/Backend-Architecture/10_ADRs_and_Conditional_Baseline/registers/CANONICAL_ADR_REGISTER.csv) | Promotion requires a named approver and dated sign-off in the source, followed by a pin update in the same PR. |
