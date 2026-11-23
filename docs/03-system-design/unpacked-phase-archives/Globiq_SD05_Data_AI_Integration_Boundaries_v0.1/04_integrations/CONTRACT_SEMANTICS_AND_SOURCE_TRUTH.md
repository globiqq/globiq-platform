# Integration semantics — source-attested and uncertain by default

26 IC interactions were inherited **without upgrading their architecture status**. Neither synchronous API nor event bus is selected. All adapter/provider connections are **unconnected candidates**, including official portals, ERP/TMS, logistics, notifications and AI providers. `ExternalParty` does not imply platform membership.

## Envelope principles (illustrative only)
- A message should distinguish `request_id`, `event_id`, producer/observed_at, source_claim, business_context_id, schema/version, data-rights reference, correlation, causation, idempotency key, scope/lot/revision and integrity/audit link. Do not transmit restricted contents just to fill envelopes.
- **Intent/command** differs from **fact/observation** differs from **attributed external claim**. A carrier report is not a customs response. Delivery receipt is not a commercial acceptance.
- `requested`, `authorized`, `submitted`, `transport_acknowledged`, `recipient_response`, `officially_confirmed` and `business_resolved` are separate dimensions.
- External status freshness is source-specific: source + time + what was confirmed. No global green `Verified` badge.
- HTTP codes / webhook signatures prove only their documented scope. External response body cannot itself create business authority.

## Retry and idempotency
- Local `RequestRecorded` may be transactional with a suitable local state change. If a reliable eventual dispatcher is needed, evaluate **transactional outbox** as a pattern, not an assumed implementation.
- Event consumers should be replay-tolerant and deduplicate using scoped identity; a received event does not ensure unique delivery to third parties.
- Once a request may have reached external provider and timed out, state is `EFFECT_UNKNOWN`. Retry only if external idempotency support/authoritative query or qualified human reconciliation permits it.
- Expired or revoked authorization invalidates future controllable dispatch even for jobs queued earlier. Never bypass just-in-time checks due to an old queue token.
- No blind automatic compensation for business commitments. The proper external party decides reversal/rectification.

## Error taxonomy candidates
`UNQUALIFIED_SOURCE`, `RIGHTS_UNKNOWN`, `ACTION_UNAUTHORIZED`, `OUT_OF_SCOPE`, `EXTRACT_INCONCLUSIVE`, `PROVIDER_UNAVAILABLE`, `EFFECT_UNKNOWN`, `EXTERNAL_CLAIM_UNVERIFIED`, `MANUAL_RECONCILIATION_REQUIRED`.

## Open transport design
Sync vs async for each IC; delivery ordering guarantees; provider rate-limits and authentication; webhook replay windows; local database atomicity; event retention; data residency; human escalation times; cost/latency targets: none selected. A Kafka/RabbitMQ/Redis/HTTP choice here would exceed the approved baseline.
