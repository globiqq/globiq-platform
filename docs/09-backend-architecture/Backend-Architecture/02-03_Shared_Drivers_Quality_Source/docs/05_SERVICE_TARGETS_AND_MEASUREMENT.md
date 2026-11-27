# 05 — Quality targets / SLI-SLO boundary and measurement plan

## Target discipline
Before approving numeric targets record: user/business owner, environment and load, data rights, measured baseline, percentile, threshold and error budget, test technique, and review date. **All numerical targets below remain TBD.** SD01 `UNSET_SERVICE_TARGETS_REGISTER.csv` independently marks latency, concurrency, availability, recovery, retention/residency and unit economics UNSET.

| SLI / target area | Instrument & split | Proposed owner | Numeric target | Acceptance oracle needed |
|---|---|---|---|---|
| Interactive API latency | p50/p95/p99 by route, payload class, org scenario, concurrency, error rate | Backend + Samar | TBD | Pilot use-case and measured synthetic baseline |
| Queue wait time | p50/p95/p99 by document type/pages and burst period | Backend + Ragab | TBD | Selected processing boundary + runs |
| Extraction execution duration | start/end and error category; includes retry budget separately | Ragab | TBD | permitted sample complexity / provider limits |
| Authorization failure correctness | unauthorized reads and side-effects in malicious fixture | Aya + Backend | Binary: zero unauthorized effects in specified fixtures; no production guarantee | review exact negative oracle and execution logs |
| Evidence correctness | per-field value + evidence availability and source location correctness | Ragab + Aya | TBD | independent labeled sample pairs |
| Comparison correctness | qualified pairs, false match/false discrepancy and inconclusive by rule/scope | Backend + Aya + Domain SME | TBD | independently qualified rule/oracle |
| Stale/re-check correctness | new v2 does not inherit approval or auto compare; dependent current reliance | Aya + Backend | Binary fixture checks only | implemented version/hold test |
| Availability | observed service success fraction in declared service window; definitions of planned outages | Founder + Samar | TBD | availability promise & loss tolerance |
| RPO/RTO & recovery | measured data gap and full restore/qualification time, not just data copy | Samar + Founder | TBD | critical-data priority, drill and business limits |
| Backup & evidence retention | duration by class/source/rights; restore and deletion proofs | Rights Owner + Samar | TBD | permission, region and contractual policy |
| Cost per qualified complete case | end-to-end with human rework, retries, provider egress, storage and ops | Founder + Ragab + Samar | TBD | billing and measured cohort |
| Catalog browse | page response, rights/label validation, dataset source/version | Backend + Ragab + Mostafa | TBD | licensed/permissioned synthetic dataset |

## Governance rule
The aim is to make quality measurable now without promising `99.9% uptime`, `2s response`, `N simultaneous orgs`, fixed monthly dollars, data residency or expiry schedules. Such values were not approved or measured.

## Proposed first measurement sequence
1. Test one synthetic Invoice/Packing List happy path end to end (upon build authorization) with exact input sizes.
2. Execute negative tests for tenant isolation, source rights, independent review/link, unknown evidence, stale/hold and role revocation.
3. Measure controlled load p50/p95/p99 for API and separate queue/processing paths.
4. Collect user task time + corrections + inconclusive counts with independent domain oracle and privacy approval.
5. Founder with Samar/Ragab/Aya selects measurable thresholds and cost constraints based on observed results; record as future accepted ADR/SLO, not retrospective facts.
