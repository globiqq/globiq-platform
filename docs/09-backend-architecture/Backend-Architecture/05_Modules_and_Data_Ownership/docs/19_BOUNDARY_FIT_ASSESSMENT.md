# 19 — Cohesion, Coupling, Consistency & Separation Cost Assessment

The Backend Skill requires evaluating each *candidate* boundary. This is a qualitative design assessment, not measured throughput or a deployment split decision.

| Block | Cohesion | Coupling | Critical consistency | Independent change/scale | Failure/security | Boundary verdict |
|---|---|---|---|---|---|---|
| `BE-M01` | High: membership, invitations, grants, recovery | M02 and audit | Strong within each grant/membership action | Identity provider may be separate; membership must be authoritative | Security-critical, fail closed | Do not split until verified trust boundary & recovery evidence |
| `BE-M02` | High: effective role/action/purpose/rights evaluation | All protected owners | Read check on protected commands; current right revision | Rights authority external; policy enforcement may be shared in process | Fail closed, cannot use stale authorization | Central evaluator vs local policy components in Stage7 |
| `BE-M03` | High: scoped trade case context | M01/M02/M04 | Case ownership, tenant and context refs | Case created without marketplace | Unauthorized case read denies without existence leak | Case read/write port; no mandatory sourcing |
| `BE-M04` | High: source version & evidence reference life | M03/M02/M05/M06 | Version+uploader/provenance+required audit | Blob storage may be external; no long OCR transaction | Intake failure leaves no phantom approved version | Separate heavy object processing only if justified |
| `BE-M05` | High: candidate attempt and validation | M04/M02/AI | Attempt/candidate accept snapshot with exact version | OCR model runtime can differ; backend remains owner of candidate state | Task failures bounded, no human truth | Optional worker adapter when measurements justify |
| `BE-M06` | High: human review & maker qualification | M04/M05/M10 | Review event + maker revision + audit | Could code-close to M07 but keeps different human authority | Self review denied; provenance unresolved holds | Keep logical boundary even if same transaction runtime |
| `BE-M07` | High: exact scope and independent link | M06/M04/M10 | Exact 2 refs+scope+independent checker+audit | Needs reviewed fields and maker attribution from owners | No implied link from PO | Keep distinct from comparison; no network split required |
| `BE-M08` | High: versioned rules + scoped run | M07/M06/M10/M02 | Rule+input snapshot+explicit intent+run audit | Potential higher processing, deterministic compute small initially | Missing input => NOT_RUN/INCONCLUSIVE, not MATCHED | No rules engine/product choice yet |
| `BE-M09` | High: findings and disposition | M08/M02 | Finding reason/status and protected audit | Can be deployed with compare while keeping record/write owner distinct | No historical run mutation | Closure actor policy remains open |
| `BE-M10` | High: active hold/reliance control | M04/M06/M07/M08 | Authoritative hold+audit+revision, effect-time guard | Dependency graph projection may lag without bypass | Missing hold state => no qualified reliance | Avoid circular imports by consuming references |
| `BE-M11` | High: publish and browse synthetic release | AI/Data/M02/FE | Qualified release snapshot + audit | Naturally independent of protected trade-case workflow | No search and never publish non-fictional offer | Independent scaling possible later, not yet justified |
| `BE-M12` | High: minimal decision audit references | All domain modules | Required business decision audit consistent with commit | Observability logging is separate from canonical decision evidence | Audit unavailable => fail protected commits where required | Could be library/local store, not separate microservice |

## Observations
- BE-M06/07/08/10 should retain separate *decision ownership* even if they share one transaction-capable application. Splitting into microservices now would turn version/ref/hold checks into distributed consistency problems without demonstrated scale benefit.
- M04 document byte storage may be a different physical mechanism from business-state persistence while preserving Backend-controlled references/rights. That does not authorize unrestricted cloud OCR sharing.
- M05 processor execution is a candidate isolated worker; **candidate intake state** remains Backend-owned even if AI processing is another process.
- M11 browse-only release has lower coupling to trade execution but source rights and synthetic labels still require an authorization/publication boundary.
- M12 protected audit is a cross-cutting consistency obligation, not necessarily a network service.

## Physical separation test later
For each potential split collect: load (CPU/page count/latency), failure isolation, team release frequency, data rights, transaction boundary, observability, network/security costs, operational SLO and restore strategy. Do not use diagram count as evidence.
