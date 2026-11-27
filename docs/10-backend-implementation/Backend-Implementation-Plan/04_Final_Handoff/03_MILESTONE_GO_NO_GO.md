# M0–M7 Entry/Exit/NO-GO — Release Readiness, not dates

This is a synthesized operational guide. The primary source is `../02_Work_Breakdown/04_MILESTONE_ENTRY_EXIT_AND_NO_GO.md`. Each exit requires evidence and independent review, not a milestone label.

| M | Gate before moving forward | Non-negotiable no-go |
|---|---|---|
| M0 | Founder signs plan; source hash ledger and actual branch/CI permissions verified | Unreviewed agent main mutation or missing D1/Stage11 sources |
| M1 | Equivalent protected test cases passed for both framework candidates; named decision | Framework selected from reference-only anecdote |
| M2 | PostgreSQL migrations plus tenant/role/maker-checker/effect-time guard and audit tests with actual DB | SQLite tests called PostgreSQL proof; auth bypass |
| M3 | Synthetic Invoice/PL end-to-end positive **and P0 negative** on deployed dev backend; guards active | Permissive `HoldGuard`/source rights or reviewer check missing |
| M4 | Current version/hold/reliance and retry/unknown tests; D1.31 remains separate gate | Historical mutation or automatic scope-wide holds without authority |
| M5 | Worker/storage/candidate provenance, rights and crash recovery tested; truthful catalog fixture labels | Live data/provider egress, real supplier claim without rights |
| M6 | Stage11 mandatory P0 product tests, isolation/failure recovery evidence, measured budget/cost inputs | Marking unrun/blocked tests green; no actual DB/object restore rehearsal |
| M7 | Updated ADR evidence/authority, handoff/on-call readiness, separate synthetic-demo acceptance | Conflating code merge or synthetic demo with real pilot/production |

**Stop rule:** If a current protected effect lacks a mandatory validation gate, deny only that effect; do not assert all other unrelated safe reads are broken or force a global outage. Keep runtime gate evidence per operation.

**Plan vs executable roadmap:** This document is a planning deliverable; none of the rows above is complete in the real product at Stage12.4.
