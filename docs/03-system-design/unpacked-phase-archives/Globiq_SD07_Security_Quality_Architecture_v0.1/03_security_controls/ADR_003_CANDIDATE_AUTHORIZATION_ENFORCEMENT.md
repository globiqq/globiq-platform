# ADR-SD07-003 (Candidate) — Placement of deterministic policy enforcement

**Decision status:** NOT DECIDED · **Architecture reference:** O2 Modular Monolith is an exploration baseline, not a deployment approval.

## Question
How will each use-right/recipient-purpose/action authorization be re-evaluated at the point of effect while preserving source and time attribution?

## Option A — In-process policy enforcement at logical module boundaries
**Potential benefit:** simpler call paths, no added service/network failure modes, fits O2 exploration. **Risk:** insufficiently enforced boundaries if developers bypass guards; cross-component mutation risk. Require boundary tests and review.

## Option B — External centralized policy service with local guards
**Potential benefit:** consistent external policy decision and reuse across deployments. **Risks:** operational complexity, policy outage, decision latency, stale cache; cannot replace local object-level checks or business authority. Do not commit before topology proof.

## Option C — API gateway-only authorization
**Status:** insufficient *alone*. Gateway cannot safely enforce document/lot/recipient-specific rights on internal jobs, derived output, and asynchronous effect without contextual information.

## Candidate direction
For SD07 exploration, specify operation-specific **policy enforcement points as logical semantics**, and evaluate A/B under SD01 QAS/fitness tests. **No chosen library/service and no production security attestation**.

## Review gate
Competent rights owner, positive/negative/unknown test oracles, update/revocation propagation, failure policy and scope/acceptance before implementation.
