# ADR-004 (candidate): O2-first operational exploration with conditional worker
**Status:** PROPOSED / NOT ACCEPTED FOR IMPLEMENTATION  
**Date:** 2026-10-25  
**Decision authority:** Founder previously approved only O2 *as exploratory baseline*; this ADR itself has **not** been signed.

## Context
LM-01..12 responsibilities are logical, not deployed services. Workload numbers, customer/processing rights, contract services, budget, SLO/RTO/RPO and build scope are unresolved. Correct historical evidence, entitlement, AI bounds and external Unknown semantics are noncompensatory.

## Options
D-1 O2 one versioned core; D-2 O2 with bounded background process; D-3 O3 separately deployed document/AI worker; D-4 O4 selective microservice extraction.

## Candidate decision
Model D-1 as the reference cost/operability topology; evaluate D-2 for jobs with measured blocking/latency; condition D-3 on proof of worker isolation benefit, provider processing rights, team readiness and queue/contract safety; reserve D-4 for confirmed ET-01..07 criteria.

## Trade-offs
Fewer processes reduce deployment coupling and governance surface, but increase shared blast radius. Workers improve resource isolation yet introduce auth-at-effect, job lifespan, backlog, cost and retry hazards. Microservices buy release independence only when bounds/owners are stable and full operations costs can be justified.

## Consequences and fitness evidence needed
1. Trace and negative-test denial at protected read, derive and send boundaries.
2. External timeout remains EFFECT_UNKNOWN and no duplicate side effect on restore.
3. Backup+restore aligns versioned source and ledger with revocations.
4. Synthetic low/high load profiles and cost of total on-call/capacity; compare D-1 against D-2/D-3.
5. SLO/DR thresholds and region/retention selected by competent owners.
6. Team operation/runbook skills, specific security controls, rendered diagrams and signed business decisions.

## Revisit triggers
Measurement of divergent resource needs, unrecoverable coupled outage, rights restriction requiring separate enclave, independent team release cadence, budget shifts or field evidence invalidating underlying product scope. Propose new ADR rather than silently changing this record.
