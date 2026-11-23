# Observability + SLI/SLO/alerts — owner and targets UNSET

## Operational truth model
Metrics summarize rates; traces follow a technical operation; logs provide bounded incident context; **audit evidence** records a qualified, time-scoped decision. These are different layers; no telemetry trace becomes proof of trade acceptance. See SD05 observability source and OpenTelemetry signals/context propagation (EXT-03, EXT-04).

## Candidate user-centric SLIs (only for a scoped capability)
1. Eligible user requests completed within a business-agreed window (exclude unauthorized operations explicitly and consistently).
2. Durable recording of a draft or review intention, distinguished from any downstream official delivery.
3. Document analysis: job completion or explicit `UnableToVerify` / `Pending` with traceable provenance (not deceptive Passed).
4. Effects: fraction of externally sent attempts having **qualified** observation versus explicitly Unknown — never merge into generic success percentage.
5. Tenant isolation: documented negative fixtures show no protected content leaked across organizations.
6. Critical evidence restore completeness and historical decision consistency in test.

## Target-setting protocol
Business owner specifies which user journeys and failure consequences matter, with peak time, acceptable manual fallback and selected sample. DevOps captures load/p99, queue age, repair cost, provider variability. Security/legal sign data/trace retention; operators prove ability to respond. THEN select numerical SLO/SLA, alert burn rates, and assign on-call coverage. Source SD07-G06 expressly leaves these open.

## Candidate alerting policies (NO THRESHOLDS APPROVED)
- Page when a measured user-facing error budget burns fast **after** SLO is validated. For low traffic, use synthetic user journeys plus event-based integrity alarms, not aggressive ratio paging.
- Immediate security event review for cross-org disclosure or unauthorized external effect even when traffic low; severity and paging authority must be agreed.
- Open incident/operational ticket for stuck `EFFECT_UNKNOWN` backlog, version-link restore failure, or worker dead-letter pending manual reconciliation.
- Avoid alert storms: collapse repeated symptoms by incident/correlation and have human ownership; never put sensitive evidence in alert body.
- SLO targets, detection windows, page/ticket recipient and quiet hours all OPEN.

## Telemetry minimization
Allowlisted operation class + generated correlation ID + versioned policy outcome, optionally safe environment and deployment revision. No source documents, filenames, client names, detailed product specifications, prompts, secrets, unrestricted trace baggage or high-cardinality tenant IDs in metrics. Scrub/error-test every exporter and log sink. Export jurisdiction and retention need explicit entitlement. Do not use an AI vendor as observability store by default.

## Reviewable proof
Synthetic fixture exercising SG-03, SG-08, SG-11 and SG-16; authorized operator can reconstruct a *technical* attempt from minimal audit refs, yet unauthorized viewer cannot reconstruct business contents. No actual result claimed.
