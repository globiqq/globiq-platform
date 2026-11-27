# Stage 12.2 — Work Breakdown Structure Overview

**Purpose:** take Stage12.1's strategy and Stage11's conditional detailed design to a **dependency-aware delivery backlog** without prematurely implementing or approving any technology.

## WBS by source milestone

| Milestone | Increment | Work Packages | IDs |
| --- | --- | ---: | --- |
| M0 | A | 5 | WP-M0-01, WP-M0-02, WP-M0-03, WP-M0-04, WP-M0-05 |
| M1 | A | 4 | WP-M1-01, WP-M1-02, WP-M1-03, WP-M1-04 |
| M2 | A | 6 | WP-M2-01, WP-M2-02, WP-M2-03, WP-M2-04, WP-M2-05, WP-M2-06 |
| M3 | B | 12 | WP-M3-01, WP-M3-02, WP-M3-03, WP-M3-04, WP-M3-05, WP-M3-11, WP-M3-06, WP-M3-07, WP-M3-08, WP-M3-09, WP-M3-10, WP-M3-12 |
| M4 | C | 7 | WP-M4-01, WP-M4-02, WP-M4-03, WP-M4-04, WP-M4-05, WP-M4-06, WP-M4-07 |
| M5 | C | 8 | WP-M5-01, WP-M5-02, WP-M5-03, WP-M5-04, WP-M5-05, WP-M5-06, WP-M5-07, WP-M5-08 |
| M6 | D | 7 | WP-M6-01, WP-M6-02, WP-M6-03, WP-M6-04, WP-M6-05, WP-M6-06, WP-M6-07 |
| M7 | D | 4 | WP-M7-01, WP-M7-02, WP-M7-03, WP-M7-04 |
| G | GATED_BACKLOG | 9 | WP-G-01, WP-G-02, WP-G-03, WP-G-04, WP-G-05, WP-G-06, WP-G-07, WP-G-08, WP-G-09 |

## Four increments remain unchanged

- **A (M0–M2):** Source & repo guardrails → comparative Django/DRF vs FastAPI proof → real PostgreSQL/tenant/auth/audit foundation.
- **B (M3):** first **protected synthetic** Invoice ↔ Packing List Golden Path with safe-hold and authorization before human approval.
- **C (M4–M5):** late-change semantics, holds, idempotency, private storage/AI jobs, synthetic browse-only Marketplace in a parallel lane.
- **D (M6–M7):** actual product test evidence, recovery, cost measures, ADR review, synthetic-demo signoff.

The **G** backlog tracks open business rights/approvals. A G-task is **not** permission to deploy; only a signed decision can release the affected work, followed by separate implementation and verification.

## WBS design rules

1. A Work Package is larger than a one-line coding prompt but smaller than an entire milestone: one reviewable outcome with one primary owner and testable exit.
2. All 41 Stage6 *logical* operations are classified as planned candidate or explicit gate; they do **not** imply 41 public endpoints.
3. The 36 domain entities and candidate 29 SQL tables are not automatically 36/29 implementation tasks; M2 validates persistence on the actual PostgreSQL engine.
4. No activity counted as complete from Stage9 isolated FastAPI/SQLite reference tests or Stage11 static QA.
5. Earliest M3 approvals are protected by a **real authoritative hold/reliance guard** (`WP-M3-11`), not a permissive temporary stub.
6. Only M0–M7 implement scope after complete plan signoff; G tasks are gated by decisions, external permissions or later document-family qualification.

## Planning status

**53 executable candidate packages**, **9 gated packages**, **134 hard dependencies**, all effort fields `TBD_AFTER_TEAM_CAPACITY_AND_SPIKE`. No dates, fake velocity, deployment commitments, generated product source, or authorization granted.
