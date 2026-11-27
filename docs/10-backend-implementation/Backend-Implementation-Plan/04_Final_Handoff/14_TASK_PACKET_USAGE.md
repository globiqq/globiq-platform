# How to use the 62 generated planning packets

`task_packets/WP-M*-*.md` contains **53** main-path work packages; `policy_gates/WP-G-*.md` contains **9** authority/scope-gated records. Each is generated from the unchanged `02_Work_Breakdown/registers/WORK_PACKAGE_MASTER.csv` and enriched only by exact `03_Agents_Team_Quality/registers/WP_AGENT_GOVERNANCE_MAP.csv` fields.

## Planned -> actual task, future workflow
1. Choose an eligible WP respecting dependency edges.
2. Reconcile source/approval status and exact code/runtime change request.
3. Fill absent details explicitly: local command, permitted files, branch SHA, DB migration/rollback, fixture digest, human reviewer, test env and signer. **Do not guess**.
4. Founder/Backend Lead approves bounded task before switching agent from PLAN to IMPLEMENT.
5. QA and human reviewers record evidence and outcomes; update acceptance ledger without editing history.

## Why not ready-to-run autonomous prompts?
A Planning Packet is **not an authorized task**: framework, actual repository code, environments, reviewers and source imports are not yet finalized. Blindly running all packets would violate Stage9, unapproved rights and branch controls. Templates are planning aids for a later controlled workflow.

## Status preservation
No packet has an implemented/tested claim. Source owner/reviewer/priority/gates/dependencies remain unchanged from Stage12.2 & Stage12.3. Gated packets cannot be converted to enabled mutations by task assignment alone.
