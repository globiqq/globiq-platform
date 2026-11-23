# Structured comparison — why potential scale alone is insufficient
**Status:** `DRAFT / LANE A / RESEARCH ONLY / NO APPROVED ARCHITECTURE OR BUILD`  
**Version/date:** v0.1 / 2026-10-25  
**Baseline:** BA00–BA09 Conditional; SD00–SD02 derived studies; no new rights or business permissions.  
**Selected MVP, technology, service topology:** `NONE`.

## Non-compensatory gates, before any scoring
If candidate violates rights, authority, evidence truth, independent oracle, or BA07 TB-01..04, a high scalability feature **cannot compensate**. BA07 gates still unproven and selected business scope is NONE. We deliberately do **not** sum arbitrary 1–5 scores or claim a numeric winner.

## Evidence-based inference chain (not measured proof)
1. **BA09 / SD01:** numerous correctness/privacy/state invariants; no production workload or service independence evidence.
2. **SD02:** relationships and domains still conceptual, several external participants may be offline; service boundaries are provisional.
3. **Engineering inference:** O2 allows testing stable boundaries and correctness using fewer distributed moving parts; this reduces decision risk while keeping future separation possible.
4. **Conditional enhancement:** O3 can become justified by demonstrable AI/document workload/resource isolation, independent security policy, or isolation of failures. Async/retries require new proof.
5. **O4:** potentially optimal *when independent scaling/release requirements and competent service ownership emerge*, but adds current burden without evidence of necessity.

## Explicit pro-microservices case (take it seriously)
- Different capacity curves: document processing might require separate CPU/GPU/async throughput vs approval requests.
- Fault and release independence: changes to search AI and external integrations may not have to redeploy review core.
- Independent ownership: stable teams may prefer bounded contexts with separate release pipelines.
- Compliance isolation: in some jurisdiction/data classifications a separate execution/security boundary may be necessary.
**None is yet quantified or contractually established for Globiq.** If tested, O4 can beat O2/O3.

## Explicit pro-modular-monolith case
- Commercial truths demand coherent policy-version and evidence history in actions with few round trips.
- Domain boundaries are still hypotheses; forcing remote APIs too early hardens wrong boundaries.
- A small cross-functional team may spend scarce time on service infrastructure rather than validating SP-A…C and rights.
- O2 can still scale horizontally as a single deploy, cache *permitted* data, use async jobs and optimized queries; it is incorrect to equate monolith with one VM or non-scalable design.

## Tradeoff pitfalls
- O2 ≠ shared global database access among modules; ownership must be enforced by architecture rules and tests.
- O3 ≠ approved multi-agent system or live AI integration; use sandboxed synthetic work until rights and oracles.
- O4 ≠ perfect isolation: tenant data leakage and shared policy races persist across HTTP/message and derived summaries.
- An Outbox supports *reliable event emission with duplicates possible*, not guaranteed delivery/acceptance by an external party.
- A Saga may add compensating **technical** state changes but cannot undo real bank/customs/commercial effects without competent external authority.

## Provisional outcome
**Primary learning baseline: O2. Conditional spike: O3. O4 remains a future strategy, not rejected permanently.**  No platform stack, service count, database count, provider or budget was approved. Revise after owner reviews and quantitative experiments.
