# Cost, schedule and capacity — explicit unknowns

There is **no measured team velocity**, confirmed reviewer availability, provider consumption, realistic document corpus, DB capacity or post-M1 implementation effort evidence in this planning intake. Every source WP `effort_estimate` is `TBD_AFTER_TEAM_CAPACITY_AND_SPIKE` and `estimate_confidence` is `UNESTIMATED`.

## When estimates can be responsibly added
1. After founder signs plan, capture confirmed weekly availability and reviewer independence by human role.
2. From M0 reproducible environment and M1 equal-oracle slices, measure work actually done: engineer hours/effort, number of reviews, reruns, integration setup, source migrations.
3. Estimate WP batches *by dependency and risk* with uncertainty ranges, not one invented fixed date. Treat blocked policy tasks separately from executable path.
4. Recompute likely duration/critical chain using actual capacities, parallel work rights and observed lead times. `dependency_depth` is **not** a duration or critical-path timing estimate.
5. Measure processing cost per qualified synthetic case, job backlog/latency and storage/restore costs before service or pricing commitments.

## Record fields for future schedule planning
`WP_ID, owner availability, reviewer availability, low/most_likely/high effort, confidence, lead-time constraints, blocker, measured source, update date, sign-off`. No numbers fabricated here.
