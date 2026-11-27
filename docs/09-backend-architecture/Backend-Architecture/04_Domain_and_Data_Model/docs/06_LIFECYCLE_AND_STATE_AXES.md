# 06 — State/lifecycle axes: NEVER merge them

| Axis | Candidate states/examples | Authoritative owner | Why independent |
|---|---|---|---|
| Membership | `INVITED/ACTIVE/SUSPENDED/REMOVED` | Backend | User membership not current doc authority after suspension |
| Admin Grant | Granted/Revoked (history retained) | Backend | Operational role does not automatically confer admin |
| DocumentVersion | Created / source-available / processing attempted | Backend | Version bytes immutable even if processing fails |
| Processing attempt | `QUEUED/RUNNING/COMPLETED/FAILED/UNKNOWN` | Backend records AI/Data attempt | Processing complete ≠ reviewed |
| Field certainty | `PRESENT/MISSING/AMBIGUOUS/UNREADABLE` | AI proposes; human qualifies | False confidence prohibited |
| Evidence locator | `AVAILABLE/UNAVAILABLE` | AI proposes; Backend validates | A value without location doesn't invent evidence |
| Review qualification | Pending / approved scope / held / superseded | Backend human decision | No inheritance to v2; maker-checker |
| Version link | Suggested / confirmed / superseded / held reliance | Backend human confirmation | Sharing PO is not confirmed link |
| Comparison execution | Requested / not run / executed / unknown outcome | Backend | `NOT_RUN` should not be confused with result success |
| Comparison outcome | `MATCHED/POTENTIAL_DISCREPANCY/INCONCLUSIVE` scoped | Backend deterministic qualified rules | Match ≠ shipment compliance |
| Freshness | `CURRENT/STALE` for scoped dependencies | Backend derived qualification | New v2 makes dependent run stale, independent of previous numeric outcome |
| Reliance / qualification | Qualified / held / not qualified / unassessed | Backend policy | Provenance conflict can hold otherwise current comparison |
| Finding disposition | `OPEN/CLOSED_WITH_REASON` + applicable future variants | Backend human action | Finding closure ≠ comparison changed to matched |
| Rights qualification | Qualified for particular action / unknown / expired / revoked | Qualified rights owner, Backend enforcement | READ rights ≠ AI processing / disclosure |
| Catalog release | Draft / qualified / published / withdrawn | AI/Data prepares; Backend release | Published synthetic list ≠ live offer |

## Scenario A — v2
`Invoice v1 reviewed + linked + Comparison C1 MATCHED/CURRENT → new Invoice v2 → C1 Outcome stays MATCHED historically; Freshness becomes STALE; v2 requires independent review and new link; explicit Re-check creates C2.`

## Scenario B — late maker evidence
`ReviewEvent R1 approved → new evidence indicates reviewer maker → qualified Protective Hold on R1 and actual dependent links/comparisons → C1 outcome historically unchanged; Reliance=HELD (Freshness may still be CURRENT) → independent requalification/new reviewer event + link where required → explicit re-check, not automatic.`

## Scenario C — no evidence
`ExtractionAttempt COMPLETED` can coexist with `FieldCandidate UNREADABLE`, `EvidenceLocator UNAVAILABLE`, `Review PENDING`, `Comparison NOT_RUN`, and `Rights UNKNOWN`. UI must not flatten these to Verified/Passed.

## Design assertions
- Historical event and current derived qualification are different concerns; avoid mutable `is_verified` aggregate.
- A `NOT_RUN` gate decision may be stored as a rejected request/eligibility event rather than `ComparisonRun`; implementation representation is TBD.
- Business administrative closure remains separate from legally/commercially confirmed resolution (BA09); MVP does not implement external acceptance.
