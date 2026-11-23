# Safe degradation and consistency — never manufacture business truth

## Protected request path (candidate)
Authenticate technical caller → qualify party/tenant/purpose and effective representation → independent action permission (LM-07) AND disclosure rights (LM-04) → protected source read (LM-03) → validation/processing → any external effect gate **recheck** → attributed observation. Keep correlation without leaking original evidence.

## Failure consequences
- **Document or AI unavailable:** mark `ReviewPending` or `UnableToVerify` when warranted; permit manual/alternative path only if in-scope and authorized. Never label Passed.
- **Queue down:** don't silently drop action intents; record only permitted pending state or block new work. Acknowledgement of enqueue != external transmission.
- **Provider timeout after send attempt:** do not infer failure nor success; preserve `EFFECT_UNKNOWN`, inhibit blind non-idempotent replay, use authoritative reconciliation workflow.
- **Rights service unavailable:** fail-closed for protected read and effects; retain non-sensitive service health telemetry.
- **External webhook spoof:** reject unverified callback; never advance shipment or approval based on untrusted event.
- **DB / object store partially restored:** enter constrained read-only/reconciliation mode until source versions, references, pending jobs and outcome observations align.
- **Cross-org cache:** no unkeyed shared cache of protected data; invalidate or bypass when grants revoked; cache invalidation is not substitute for authorization.
- **Retry jobs:** idempotency keys candidate for internal intent; external actual effect remains separate. Use bounded retry only for operations whose idempotency semantics are verified.

## Consistency model
Internal state record, provider acknowledgment, recipient response, and business resolution are distinct evidence classes. `Exactly once` should not be claimed for real external effects; reconcile with counterparty/provider-confirmed source and consent. Event log or outbox proposal carries minimal references, not globally publishable source document content.

## Freeze mode after severe incident
Deny protected disclosures and external effects at gate, preserve immutable history where lawful, stop affected worker dispatch, keep investigation-only scoped access; authorize unfreeze by named incident+business owner after specific test evidence and affected-data review.
