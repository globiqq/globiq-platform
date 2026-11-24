# Conditional async jobs: intent, effect, observation, reconciliation

## Distinct objects (conceptual, not schema)
`JobIntent` (who/what/purpose/scope/expiry) → `PolicyDecision` (time and version; action + disclosure separate) → `Attempt` (connector capability/version/idempotency *if documented*) → `EffectObservation` (qualified source/status/when) → `ReconciliationRecord` (external proof or unresolved). In an architecture study, these are traceable envelopes rather than mandatory classes.

## Before enqueue
Validate allowed metadata to retain, queue processor rights, workload limits; record expiry and correlation. Queue acknowledgment only means intention accepted by internal transport.

## At worker pickup
Recheck effective rights for reading source; re-check consent to send to model vendor before call; reject expired job; for external action also independently check action grant and disclosure permission immediately before adapter effect. A stale check-in-the-queue is insufficient.

## After timeout
The possibility of transmission is not falsified by timeout. Keep `EFFECT_UNKNOWN`; verify via a permitted and capable official status endpoint or competent human evidence. In absence of a reliable verification channel, maintain unknown and escalate. Don't infer customs acceptance or financial settlement.

## Replay controls
- Pure computation: rerun only with source version pinning, rights still valid, versioned algorithm, documented review semantics.
- Internal state operation: conditional idempotency key within DB boundary and verifiable consistent transaction.
- External effects: only retry automatically when provider documents effective idempotency and period, and local correlation confirms it. Otherwise stop and reconcile manually.
- Dead-letter: quarantined minimal reference; remediation by trained operator after renewed rights, not endless retry.

## Tests
F-03, F-05, F-13, F-16 and SD07-TV-03/10/19; all remain **NOT EXECUTED**.
