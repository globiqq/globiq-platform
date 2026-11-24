# Anti-coupling and logical module rules
**Status:** `DRAFT / LANE A / CONDITIONAL EXPLORATION — NOT APPROVED FOR BUILD`  
**Date:** 2026-10-25 | **Decision:** Founder accepted **O2 as exploration baseline**, **O3 conditional worker study**, **O4 possible future**, NOT a deployment or product-scope authorization.  
**Source:** BA00–09 conditional; SD00–03 exploratory; selected SP-A/B/C/D and MVP `NONE`.

## Candidate rules, NOT repository enforcement results
1. Every module publicly exposes named **read/command** semantics; no other module directly mutates its private state. A shared physical database still must not imply shared ORM access.
2. Cross-module reads disclose minimal rights-qualified projections; never generic `get_any_document()` or `fetch_all_tenants()`.
3. No circular *domain* dependencies. If a cycle is unavoidable, remove shared knowledge into a narrowly-scoped stable contract without becoming a global mutable utils domain.
4. No module subscribes to an `Approved` event and treats it as permission to export evidence; authoritative checks required at moment of effect.
5. Integration adapters are replaceable and preserve source/ack semantics; incoming untrusted payload never executes business commands without qualification.
6. Contracts must distinguish valid result, definite refusal, inconclusive/unknown and not-applicable; do not collapse into 200/500 or bool.
7. Hidden rules in UI, prompts or data pipelines must not determine contract/business competence; eligible human authorizes external effect.
8. Source data, derived reports, search indices, embeddings, logs and caches inherit applicable rights limitations. Confirm permission at generation, access and distribution.
9. Versioned decisions/historical evidence are append/supersede, subject to rights, retention, correction and erasure obligations to be validated.
10. Require negative tests for tenant-crossing, stale grants, ambiguous ACK, duplicate/reordered events, stale offer and partial-close before calling boundary stable.

**Fitness proposal:** import graph lint + banned cross-module persistence writes + contract test fixtures + policy evaluation near effect; no CI is claimed to exist. Independent worker/process can be introduced only with measured evidence.
