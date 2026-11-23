# Boundary selection method and competing partitions
**Status:** `DRAFT / LANE A / CONDITIONAL EXPLORATION — NOT APPROVED FOR BUILD`  
**Date:** 2026-10-25 | **Decision:** Founder accepted **O2 as exploration baseline**, **O3 conditional worker study**, **O4 possible future**, NOT a deployment or product-scope authorization.  
**Source:** BA00–09 conditional; SD00–03 exploratory; selected SP-A/B/C/D and MVP `NONE`.

## Heuristics / penalties (qualitative until evidence)
- Keep behavior with its rule set, meaning and authoritative internal state, not with the UI screen calling it.
- Prefer business-invariant cohesion; penalize public writable shared state, circular dependencies, cross-module joins and hidden mutable ORM references.
- Minimize calls whose meaning changes under rights/context/version mutation; align mutation ownership and atomic state transitions.
- Differentiate same-process code boundary from cross-organization trust boundary. No internal module may skip enforcement because caller is internal.
- Explicitly distinguish `Authority` policy ownership (external) from internal policy evaluation and enforcement responsibility.
- Isolate untrusted document content before passing to deterministic business decisions.
- Do not treat task routing/workflow clocks as equivalent to commercial authority or official deadlines.

## Hypotheses to challenge
- **H1 (12 responsibility lenses)** LM-01…12 maximize visibility for review, but may be too granular for a small team.
- **H2 (merge)** LM-05+LM-06 if qualifications are inseparable and change together; LM-07+LM-08 only if assignment/approval still demonstrably separated by policy; LM-09+LM-10 if external claims and disposition remain different state axes.
- **H3 (split)** LM-03 storage and extraction can be different runtime worker(s) *only after* measuring workload/rights; LM-11 matching and offer workspace may diverge after RJ01 validation.
- **H4 (O3)** optional background processing for costly document/AI investigation; not an assumption of agent autonomy or own business database.
- **H5 (O4)** distributed deployment extraction requires stable module semantics, strong runbooks, observability, on-call, independent release/scale evidence and preserving negative tests.

## Alternatives not equated
An entire SP-A process-only intervention may have no product runtime at all; that is still a viable business alternative. O2 is a **software topology study**, not a substitute for SP-A/B/C/D comparison.

## Review question
For each candidate, ask: what changes together; whose data; which invariant can be checked locally; what must be consistent simultaneously; how do failures appear; what is the least complex solution with credible evidence?
