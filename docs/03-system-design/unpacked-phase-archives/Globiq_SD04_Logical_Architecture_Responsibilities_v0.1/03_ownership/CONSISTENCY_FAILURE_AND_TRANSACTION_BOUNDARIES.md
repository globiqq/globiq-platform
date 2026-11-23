# Candidate consistency/transaction map (not DB or event-bus design)
**Status:** `DRAFT / LANE A / CONDITIONAL EXPLORATION — NOT APPROVED FOR BUILD`  
**Date:** 2026-10-25 | **Decision:** Founder accepted **O2 as exploration baseline**, **O3 conditional worker study**, **O4 possible future**, NOT a deployment or product-scope authorization.  
**Source:** BA00–09 conditional; SD00–03 exploratory; selected SP-A/B/C/D and MVP `NONE`.

## Atomic local invariants candidates
1. LM-03 evidence version registration + source attribution should not leave a revision with no referent; atomicity mechanism TBD.
2. LM-07 delegated decision attribution + evaluated grant snapshot must not become an unattributed authorization record; right at effect still revalidated.
3. LM-09 exchange attempt logged *before/with* dispatch intent and observations afterward; never equate journal commit with external ACK.
4. LM-10 administrative closure record must preserve separate business disposition and open duties rather than assigning a single terminal status.
5. LM-11 optional handoff to LM-02 creates only an authorized reference/accepted imported context where eligible; one must not update the other secretly.

## Boundary categories
| Interaction | Desired consistency / uncertainty | Not yet selected |
|---|---|---|
| LM-02 ↔ LM-03 context-evidence | context/version references known before claim; uncertain link blocks definitive check | ORM/DB transaction design |
| LM-03 ↔ LM-04 evidence rights | current policy required for each read/derived use | policy storage/engine |
| LM-05 → LM-06 review-to-case | candidate finding ≠ qualified case; explicit judgment handoff | synchronous vs asynchronous |
| LM-07 + LM-04 → LM-09 effect | both gates true at effect-time; failure creates hold/unknown | distributed transaction not justified |
| LM-09 ↔ external channel | attempt, ack, recipient response and official claim separately | provider integration and delivery semantics |
| LM-09 → LM-10 resolution | conflicting responses cannot overwrite history | reconciliation strategy |
| LM-11 → LM-02 optional | no implicit transaction/start shipment | cross-context handoff rules |
| LM-12 → LM-05 research | model output untrusted and inconclusive eligible | worker/orchestration/tools |

## Failure rules under study
- If external send may have happened but response times out: `Outcome Unknown / Reconciliation Required`, not `Failed` or `Delivered` or blind automatic retry.
- Duplicate client command with same idempotency intent: avoid duplicate internal effect where possible; **not** proof the external system executed once.
- Revocation between draft and execution: recheck both independent gates and deny if no longer valid.
- A source right ending after embeddings/index generation: identify/disable affected derivatives, replicas and scheduled exports per qualified policy; cleanup mechanism TBD.
- Concurrent correction and case closure: state must preserve ordering, user-visible uncertainty, historical facts, and remaining obligations. Full concurrency policy TBD.

**No technology commitment:** Outbox/inbox/queue/event sourcing/saga or relational DB are candidates only, not prescribed mechanisms. Never automatically compensate a real-world trade act without competent commercial authorization.
