# WP-M0-04 — execution record

This record turns the [WP-M0-04 planning packet](../Backend-Implementation-Plan/04_Final_Handoff/task_packets/WP-M0-04.md) into a scoped task, following [`15_EVIDENCE_RECORD_TEMPLATE.md`](../Backend-Implementation-Plan/04_Final_Handoff/15_EVIDENCE_RECORD_TEMPLATE.md). The original packet is unchanged.
- Authorization and risk decision: ledger event [L-017](APPROVAL_LEDGER.md).
- Fixture qualification (GQ-02): [L-018](APPROVAL_LEDGER.md).
- Catalog source non-qualification: [L-019](APPROVAL_LEDGER.md).

| Field | Value |
|---|---|
| WP / Task ID | WP-M0-04: Permissioned synthetic fixtures and reference oracles (`R1-TEST-TOOL`, `P0`; modules BE-M04, BE-M05, BE-M11; invariants S4-I21, S4-I23, S4-I24; ADRs `S10-ADR-07` and `S10-ADR-11`, both unchanged; gates GQ-01 / 02 / 03 / 10 / 12 / 13 / 15) |
| Packet objective | "Create fixture inventory, provenance/rights label, expected Invoice/PL values and source-evidence unknown states; qualify catalog source separately." |
| Oracles | **Positive:** "Fixtures have exact family/version/scoped fields, checksum and honest origin label."<br>**Negative:** "No invented PDF locator, real supplier verification, or permissioned-source claim without evidence." |
| Sources (pinned, read-only) | • Stage 6 `docs/06_BACKEND_AI_DOCUMENT_PROCESSOR.md`: the 12 baseline fields and value and evidence semantics.<br>• Stage 6 `extraction_result` and `comparison_detail` schemas.<br>• Stage 4 `docs/12_SYNTHETIC_WALKTHROUGHS.md` (W1–W4), `docs/07_PROVENANCE_RIGHTS_AND_AUTHORITY.md` and `docs/09_MARKETPLACE_BROWSE_ONLY.md`. |
| Decisions (L-017) | 1. Backend-owned fixtures. Ragab / AI-Data is not involved; the AI/Data handoff is an open item.<br>2. Structured JSON only, with no PDFs. Every evidence locator is `UNAVAILABLE`.<br>3. The catalog source is **NOT_QUALIFIED**.<br>4. A demo-rule reference oracle, test-only.<br>**Clarification 1:** `OPEN` is never a `comparison_outcome`; outcomes use `NOT_RUN` or `INCONCLUSIVE`.<br>**Clarification 2:** demo outcomes imply no qualified rule, real extraction, human-approved review or confirmed link. Historical outcome, freshness and reliance stay distinct. |
| Base commit | `main` at `cbd0b38` (the PR #15 merge; frontend assets only since `d4d01f1`) |
| Branch | `test/wp-m0-04-synthetic-fixtures`; local only until the maintainer authorizes a push |
| Allowed paths | • `tests/fixtures/synthetic/invoice_pl/**` (new)<br>• `tests/harness/{oracles.py,test_fixtures.py}` (new)<br>• `tests/harness/{run.py,sources.py,README.md}` (the suite entry, path constants and one README row)<br>• `docs/10-backend-implementation/source-of-truth/{APPROVAL_LEDGER.md,WP-M0-04_EXECUTION_RECORD.md,README.md}` |
| Owner / reviewer | Mohamed Ayman (Founder / Backend Lead, sole maintainer). Agent: Claude Code. Review path: **explicit owner verification**. Independent review (GQ-12): **NOT_PERFORMED**. |
| Runtime | The existing WP-M0-03 harness and pinned dependencies. No new dependency, no CI change and no network. |
| Product tests | **NOT_RUN** |
| Task acceptance | **PENDING** |

Evidence is added below once it has been produced.
