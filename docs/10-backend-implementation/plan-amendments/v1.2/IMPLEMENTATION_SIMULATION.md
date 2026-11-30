# WP-M2-01 — Illustrative end-to-end simulation of v1.2 workflow

> **SIMULATION, NOT EXECUTED EVIDENCE.** No migration or test result in this file claims an actual run. A2 must first be active.

## 1. Codex makes one small plan
Founder request: `Implement WP-M2-01 under active v1.2, synthetic test-only PostgreSQL proof.`

Agent response: `Use existing pinned postgres 17.11 isolated job; implement PG-01..PG-11, effective SCRAM, minimal Django proof app, strict role grants, migration 0001/0002, rollback and negative tests. No product models or local database. Files limited to infra/postgresql, tests/integration/postgres/wp_m2_01 and additive backend workflow job. Ready for GO.`

## 2. Founder says GO once
Founder: `موافق، نفّذ الخطة دي.` No extra QA issue, four-stage ledger approvals or repetitive preflight required for eligible work once A2 is actually effective.

## 3. Codex commits, tests, opens one Draft PR
Agent branch: `test/wp-m2-01-postgres-migration-proof`. Adds code+tests, runs local safe checks, pushes Draft PR. PR includes executed PG-01..PG-11 outcomes (if actually run), SQLSTATEs, actual CI links, fixture digest, failures and final SHA. Any test that did not execute remains `NOT_RUN`. Example output status is `PENDING_CI`, **not** an invented PASS.

## 4. ChatGPT reviews PR through GitHub
Checks changed-file scope, correct SCRAM/roles, no DELETE bypass on original version, required negative tests and real database job outcome.
- If a security issue: `CHANGES_REQUIRED — prohibit original-version DELETE, add denial test, rerun CI on new head`.
- Codex updates the **same PR**; no new planning cycle.
- When source/CI/evidence are good: `READY_FOR_FOUNDER_MERGE (AI advisory; not independent QA)`.

## 5. Founder merges
Founder checks exact PR head and green required checks; clicks **Merge pull request** using merge commit. Task is internally accepted by that PR, not by a new ledger chain. The result is `WP-M2-01 test foundation implemented and verified as TEST_FOUNDATION`, **not** product PostgreSQL security or M2 milestone completion.

Next cycle: Codex plans `WP-M2-02`; Founder GO; code+tests+PR; ChatGPT advisory review; Founder merge. For protected product writes, actual P0 security oracles and PostgreSQL evidence must pass. Aya/Samar later QA/DevOps does not get falsely marked completed.
