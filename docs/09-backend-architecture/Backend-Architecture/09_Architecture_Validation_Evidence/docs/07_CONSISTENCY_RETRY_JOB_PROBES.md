# Reference transaction, idempotency, and job probes

- `ReferenceCore` uses SQLite `BEGIN IMMEDIATE` with a local lock for selected commands and writes an audit row in the same local transaction. Failed command rolls back review and audit together.
- Same key, same payload returned the original synthetic comparison ID; same key different payload raised conflict.
- Five concurrent threads against the SAME reference-process/SQLite connection yielded one comparison effect. This cannot prove multi-instance concurrency or PostgreSQL transaction isolation.
- A durable SQLite job record survived a simulated process recreation after `RUNNING`; a simple re-claim reached `DONE` once. This is NOT a safe distributed lease implementation and is NOT a Transactional Outbox proof.
- Duplicate AI candidate result for completed job did not insert twice. Wrong input digest/document scope rejected. Artificial candidate `UNAVAILABLE` preserves unknown evidence state.
- `Timeout → unknown` remains an unresolved real-network path. No remote provider executed.

**Do not infer** exactly-once messaging, real outbox semantics, queue fairness, retries under load, or product security from this reference.
