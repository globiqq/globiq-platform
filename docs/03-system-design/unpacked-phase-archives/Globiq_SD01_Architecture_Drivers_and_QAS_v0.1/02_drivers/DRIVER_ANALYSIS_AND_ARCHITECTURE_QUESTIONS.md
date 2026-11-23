# Architectural Drivers — why each one changes architectural reasoning

The driver register is the canonical row set: `ARCHITECTURE_DRIVER_REGISTER.csv`. Driver priority below is a **risk-attention lens**, not a committed product backlog or empirical scoring.

## Driver tier logic
- **Guardrail:** failure could misrepresent trade truth or cross trust/authorization boundaries. Must be explicit in any relevant conceptual option and tested before implementation approval.
- **Architectural:** shapes responsibilities and change/evaluation boundaries, but does not dictate a technology.
- **Value:** adoption, net effort, supplier relevance and selection validation; prevent building an elegant but unhelpful model.

| Cluster | Candidate drivers | Discriminating architecture question |
|---|---|---|
| Rights / authority | AD-01, AD-02 | Can action approval and recipient-specific disclosure be evaluated separately using competent policy owners? |
| Evidence / semantics | AD-03, AD-04, AD-12 | Which evidence can qualify which scoped claim at which time, and what stays unknown? |
| Safe, justified AI | AD-05, AD-06 | Could human/rules/AI variants be compared without leaking restricted data, self-evaluation or ungranted actions? |
| Integration / reliability | AD-07 | Can we represent an uncertain external side effect and safely resolve later? |
| Adoption / business fit | AD-08, AD-09, AD-11 | Is value preserved without onboarding everyone and without misrepresenting net cost or live supplier info? |
| Rule evolution | AD-10 | Who owns applicable rules and how are conflicts/time versions adjudicated? |

## Non-decisions
- AD-03 suggests historical traceability; it **does not choose event sourcing**.
- AD-01 suggests rights-aware separation; it **does not choose per-tenant databases or microservices**.
- AD-04 suggests multiple state dimensions; it **does not choose a workflow engine or fixed state-machine implementation**.
- AD-05 suggests tool authorization controls; it **does not approve any AI agent tool invocation**.
- AD-07 suggests idempotency/reconciliation questions; it **does not assume a supported external API**.
- AD-10 suggests rules contextuality; it **does not choose a commercial rules engine**.

## Candidate first design pressure review
1. Compare SP-A process-only against SP-B tool and SP-C coordinated solution using AD-01/02/03/04/07.
2. Build case evidence fixtures with restricted/unknown/grant-expired/no-ack/partial-closure variants.
3. Acquire permitted independent domain oracles, then investigate whether a technology is warranted. Synthetic mocks can validate model coherence only, not real operational behavior.
