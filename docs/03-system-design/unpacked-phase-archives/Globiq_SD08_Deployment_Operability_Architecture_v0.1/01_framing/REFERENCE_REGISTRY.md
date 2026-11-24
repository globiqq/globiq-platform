# Reference register — read with stated applicability
| ID | External reference | Application in SD08 | Does not prove |
|---|---|---|---|
| EXT-01 | AWS Well-Architected Reliability — DR objectives https://docs.aws.amazon.com/wellarchitected/latest/reliability-pillar/disaster-recovery-dr-objectives.html | RTO and RPO defined by organization | Globiq targets or AWS choice |
| EXT-02 | AWS Reliability — Plan DR https://docs.aws.amazon.com/wellarchitected/latest/reliability-pillar/plan-for-disaster-recovery-dr.html | Test recovery and select strategy by impact | Multi-region required |
| EXT-03 | OpenTelemetry Signals https://opentelemetry.io/docs/concepts/signals/ | Distinguish traces, metrics, logs | SDK selected |
| EXT-04 | OpenTelemetry Context Propagation https://opentelemetry.io/docs/concepts/context-propagation/ | Limit baggage/external propagation | Current telemetry is protected |
| EXT-05 | Google SRE Alerting on SLOs https://sre.google/workbook/alerting-on-slos/ | Actionable symptom-based alerts after a defined SLO | Availability target decided |
| EXT-06 | AWS Retry Backoff https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/retry-backoff.html | Bound retries only for safe/idempotent operations | Any external action is idempotent |
| EXT-07 | Google Cloud Deploy strategies https://docs.cloud.google.com/deploy/docs/deployment-strategies | Candidate progressive releases and rollback analysis | Google Cloud selected |
| EXT-08 | AWS Reliability testing https://docs.aws.amazon.com/wellarchitected/2024-06-27/framework/rel-12.html | Disaster drills/game-days as later activities | Experiments have been run |

**Priority:** BA and SD source facts > engineering interpretation; external best-practice citations justify design tools, not unproven market, compliance or platform capabilities.
