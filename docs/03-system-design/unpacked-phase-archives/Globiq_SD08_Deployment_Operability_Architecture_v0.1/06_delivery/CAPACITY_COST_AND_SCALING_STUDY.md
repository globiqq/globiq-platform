# What to measure before committing to hosting cost/scaling

## Cost vectors
Compute (core request handling; background CPU/GPU); persistent DB storage/IO/egress; evidence object storage/versions; queue/event transport; model tokens/document pages, OCR and external APIs; backups and restore copies; telemetry cardinality/retention; key/secrets and network protections; operator time/on-call and incident review; cross-border/contract compliance. All need legitimate access and actual estimates.

## Candidate baseline load model — no invented values
Active organizations and users (none known) × eligible actions/day × peak concentration × documents/transaction × pages/document × average extracted fields × retries/errors × queued concurrency × retained versions × provider caps. Capture p50/p95/p99, long-tail processing, exception/unknown rates, event throughput, costs per qualified complete case vs manual comparator. Separate RJ-01 and RJ-02 curves.

## Scaling decision
D-1 horizontal scaling possible if session handling, shared persistence, safe locking and isolation tested. D-2/D-3 worker scaling possible if queue backpressure and budget ceilings tested. Cache only permitted and source-qualified results; never cache stale business approval. Compare total cost of separate processes to equivalent modular core before adopting D-3. O4 needs ET-01…07 not a guessed traffic milestone.

## FinOps guardrails
Budget/project owner, deployment quotas, max jobs/process, API spending limits, per-organization fairness rules, noncritical workloads paused under budget pressure, circuit breakers for providers and operator overrides. No fixed currency limits until stakeholder review.
