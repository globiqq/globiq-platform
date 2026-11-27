# 13 — Capacity, Backpressure, Quotas and Cost Attribution

## No invented capacity or prices
Current repository main contains documentation/scaffold, not a measured backend. No verified concurrent users, pages per version, model service latency, provider quota/pricing, retention, RPO/RTO or accepted user latency targets. All numeric operational thresholds are `TBD` with measurement owner.

## Model to measure
`versions/day = cases/day × versions/case`
`pages/day = versions/day × pages/version`
`initial job attempts/day ≈ eligible versions/day × attempts/version`
`effective jobs/day = initial jobs + controlled retries + explicit reruns`
`required OCR seconds/day ≈ eligible pages/day × measured sec/page × attempt overhead`
`storage bytes = immutable source + evidence derivatives + bounded backup retention`
`cost/qualified case = (API + database + storage/egress + AI/OCR + monitoring/backup + human review/support) / qualified cases`.

## Capacity-protection plan
- Interactive protected commands should not block on heavy OCR. Use durable work with bounded concurrency and visibility of queue age and final state.
- Tenant budget limits and global safety cap separate; not only IP-based rate limits. Different request classes have different costs (read browse vs upload vs extraction).
- Backpressure policy: when worker/AI capacity exhausted, accept only work within durable budget or explicitly `RATE_LIMITED`/`DEFERRED`; do not pretend extraction finished.
- Prefer fair scheduling so one tenant/provider poison job cannot starve other authorized cases; isolated worker resource pools when measurements warrant.
- Retries consume provider budget and can amplify outage; cap budget and add jitter; no unbounded DLQ replay.
- Do not cache private Viewer/Reviewer DTOs without rights-scoping; stale cache cannot determine hold eligibility. Browse-only synthetic catalog cache can be considered separately if publication rights proven.

## Operational measurement experiments
LP-01 document sizes/pages; LP-02 concurrent reviewers/version race; LP-03 provider duration/429/timeouts; LP-04 queue depth/oldest age; LP-05 tenant fairness under burst; LP-06 DB query and protected read p95/p99; LP-07 job and data recovery; LP-08 cost per qualified case including human corrections. LP labels are test-design references, not evidence of completed experiments.
