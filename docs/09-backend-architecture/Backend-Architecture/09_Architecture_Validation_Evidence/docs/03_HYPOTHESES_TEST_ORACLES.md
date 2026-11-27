# Architecture validation hypotheses and business test oracles

| ID | Hypothesis | Oracle that actually matters | Source | Runtime status |
|---|---|---|---|---|
| H01 | Tenant isolation prevents unauthorized resource access | Request for Org B ID from Org A reveals no bytes/details/existence | D1, Stage6, S8-AUTH | Reference only |
| H02 | Reviewer is independent from all known makers of exact version | Maker's second account still denied; provenance change invalidates prior assessment | D1.21, .26, Stage4 | Reference subset |
| H03 | Every privileged operation is checked at effect time | Hold/revoked role/right prevents new effect and forbidden replay | D1.27–30, Stage8 | Reference subset |
| H04 | Out-of-order/deduplicated actions cannot corrupt state | Same intent creates once; different payload with same key rejected | Stage6, Stage8 | Reference subset |
| H05 | Historical comparisons are immutable, freshness separate | Invoice v2 marks previous result stale; no inherited approvals | D1.22–23, Stage4 | Reference subset |
| H06 | AI only proposes with source/evidence provenance | Schema rejects auto-approval; actual OCR evidence coverage tested | Stage6 AI contract | Static part only |
| H07 | Owner-owned state/audit are committed consistently | Committed review has audit; failed review has neither | Stage8 | Reference subset |
| H08 | Files are private and integrity-protected | Unauthorized/revoked caller gets no content; corrupt digest rejected | Stage7/8 | In-memory reference only |
| H09 | Multi-component recovery can resume safely | Restored DB/object/audit/holds/intent lineage all match | Stage8 | SQLite DB-only proof; blocked for full system |
| H10 | Architecture meets actual workload/cost | p95/p99, queue age, saturation, reviewer minutes, provider cost | Stage2–3,7–8 | Blocked |

Test taxonomy: source artifacts → isolated executable oracles → real service integration → fault injection → load/restore → Stage10 decision. Passing a lower tier cannot fill higher-tier evidence.
