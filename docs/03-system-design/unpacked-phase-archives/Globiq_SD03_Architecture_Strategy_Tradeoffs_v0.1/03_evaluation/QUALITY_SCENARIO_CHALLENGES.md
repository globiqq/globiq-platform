# Architecture Option Tests from SD01 QAS — proposed only
**Status:** `DRAFT / LANE A / RESEARCH ONLY / NO APPROVED ARCHITECTURE OR BUILD`  
**Version/date:** v0.1 / 2026-10-25  
**Baseline:** BA00–BA09 Conditional; SD00–SD02 derived studies; no new rights or business permissions.  
**Selected MVP, technology, service topology:** `NONE`.

| QAS | Stimulus + expected invariant | What we need to compare O2 vs O3 vs O4 | Qualified oracle |
|---|---|---|---|
| QAS-04/24 | Tenant B requests evidence + AI-derived insight belonging to tenant A; deny data use and leakage | Same-process boundary vs worker payload vs service-to-service authz under revoked rights | Rights owner + security |
| QAS-08 | Malicious invoice instructs AI to send private files | Model receives **untrusted content**, limited tools; no output/connector path can bypass authorization | AI security + domain approver |
| QAS-11 | Send accepted locally; provider ACK lost | Store `Sent` and `Delivery Unknown` separately, retry identity and reconciliation; no assertion of receiver action | External channel qualified actor |
| QAS-15 | Grant expires after job queued before effect | Recheck grant at execution time (TOCTOU); stale task must not act | Qualified commercial authority |
| QAS-20 | Case admin closed with commercial dispute open | Closure and commercial outcome remain independent across modules | Case/commercial owner |
| QAS-22 | Document revised after judgment | Reconstruct old decision-time inputs; do not retroactively rewrite historical claim | Review domain SME |
| QAS-25/28 | Spike in file and AI load | Measure queue age, app p95/p99, resource saturation, $/job and leakage; thresholds TBD, no fake SLA | Engineering + product budget owner |
| QAS-26/27 | Worker/channel or DB outage during partial result | Safe unknown status, replay, reconciliation, recovery; RPO/RTO unset | DevOps + BA case owner |
| QAS-29 | Applicable country rule changes | Versioned applicability, regression fixtures, rollback safely without redefining historical decisions | Trade/legal policy SME |
| QAS-30 | Diagnostic trace contains private trade data | Redact sensitive content, correlated minimal metadata and privileged audit | Rights/security owner |

## Experiment constraints
- **Synthetic fixtures only** until legal/business data rights, processor permission and independent oracle are verified.
- Never automatically send formal trade messages or effect real partner changes to test success.
- Compare same fixture sets and accepted expectations across topology options; do not mark passed without executed tests.
- For performance: workload characterization needed first; publish results and environment specs before interpreting scaling.
- For data consistency: design a replay/duplicate external-outcome truth test even if first topology is O2.
