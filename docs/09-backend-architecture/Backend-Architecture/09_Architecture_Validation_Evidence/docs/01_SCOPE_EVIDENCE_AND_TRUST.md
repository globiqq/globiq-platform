# Scope, assumptions, and evidence classification

## Source precedence
1. D1.01–D1.30 are founder-accepted *policy intent*; D1.31 remains proposed, not approved.
2. Stage4 domain/invariants; Stage5 owners/seams; Stage6 operations/contracts; Stage7 architecture candidates; Stage8 failure/security controls.
3. GitHub `globiqq/globiq-platform`, `main` tree hash `a5a6f8caef088f29b29d09f69c780457b4127505` inspected on 2026-11-25: app tree contains README/scaffold, not deployed APIs. Also inspected `chore/repository-foundation-v0.2` (tree `4905679802cd7bbc9fc8f43cc530514f46a2ca4d`) with the same README-only app/service layout. Uncommitted local code not assessed.
4. External official docs establish platform behavior only, not Globiq quality.

## Evidence classes (do not mix)
- `OBSERVED_SOURCE`: existing exact contract bytes/document or Git tree.
- `EXECUTED_STATIC`: a real schema/fixture or packaging check was executed.
- `EXECUTED_REFERENCE`: locally authored synthetic reference model executed under pytest; illustrates feasibility of *selected invariants only*.
- `PENDING_RUNTIME`: required implementation and testing absent or out of scope.
- `FOUNDER_POLICY_GATE`: legal/business/access authority cannot be granted by a test.

## Explicit non-claims
No Django A/B benchmark; no PostgreSQL/RLS test; no S3/signed-URL test; no distributed outbox; no real OCR; no penetration test; no production test pass; no RPO/RTO, SLO, provider costs, or real-data rights measured/approved.
