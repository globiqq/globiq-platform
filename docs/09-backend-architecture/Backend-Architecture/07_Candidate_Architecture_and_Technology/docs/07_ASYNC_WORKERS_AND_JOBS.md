# 07 — Document Processing, Async Patterns and Broker Evaluation

## Never do heavy OCR inside the interactive protected request path by default
An upload command should (a) authenticate and authorize permitted intent, (b) securely reserve/store immutable version metadata, (c) create an idempotent processing intent/job, and (d) return a status reference. Actual OCR/extraction operates with bounded permissions using exact immutable input reference and attempt ID. AI output is only candidates.

## Candidate mechanisms
| Mechanism | Pros | Cons / risk | Decision |
|---|---|---|---|
| In-request synchronous mock | Easy static/synthetic demo | Blocks, no reliable provider retries | Acceptable only for disposable synthetic fixture tests; not default real OCR |
| DB-backed persistent job / outbox + polling worker | One datastore, easy initial atomic enqueue of intent; explicit replay and reconciliation | Database polling contention/backlog tuning; worker reliability; still needs locks/lease | **Preferred minimal durable baseline to SPIKE** |
| Celery + Redis/RabbitMQ | Dedicated worker queues, retries and concurrency controls, mature ecosystem | Adds broker/operations; message redelivery/ack/retry aren't exactly-once effects | **Conditional second-phase candidate** after measured requirements |
| Managed queue e.g. SQS | Operationally managed durability and visibility timeout | Provider/cloud lock-in, egress/compliance, eventual delivery, cost | Evaluate with deployment selection |
| Kafka/event streaming | Replay/many consumers/large event flows | Unjustified complexity for two-document MVP | Reject for current stage |
| Workflow/orchestration engine | Long-lived complex human/durable processes | Premature runtime/policy complexity for bounded MVP | Defer, use explicit state transitions first |

## Correctness guardrails
- `CommitDocumentVersion` + `ProcessingIntent` + mandatory audit must have coherent transaction; `on_commit` alone does **not** give durable outbox semantics if publish fails.
- Worker idempotency on `(document_version_id, pipeline_version, attempt_id or intent)`; at-least-once transport assumed; duplicate delivery must be safe.
- Worker reauthorizes allowed processing purpose and version/rights/hold before consequential effect; scoped content lease; do not give unrestricted user session to worker.
- Retry bounded by reason; classify provider timeout, 429/rate, permanent source rejection, corrupt file, cancelled, unknown state. Exponential backoff/jitter and dead-letter/manual review need Stage8 thresholds.
- Separate QUEUED/PROCESSING/FAILED/COMPLETED extraction from REVIEWED fields; unknown AI evidence remains UNAVAILABLE/UNKNOWN, not fabricated.
- No automated Re-check on `Invoice v2` or changed provenance. Protected comparison request remains explicit.
- Persist results only after `attempt_id`, immutable version, scope and policy revision check. Delayed v1 worker output cannot overwrite v2.

## When to promote broker
Demonstrate with measured synthetic workload: interactive p95 failure from OCR contention; failure/restart loses jobs; backlog age exceeding approved target; provider quota/backpressure; operational cost of DB polling; isolation or permission boundary requiring a separate process. Record evidence before vendor selection.

References: https://fastapi.tiangolo.com/tutorial/background-tasks/ , https://docs.celeryq.dev/en/stable/userguide/tasks.html , https://docs.aws.amazon.com/wellarchitected/latest/framework/rel05-bp04.html
