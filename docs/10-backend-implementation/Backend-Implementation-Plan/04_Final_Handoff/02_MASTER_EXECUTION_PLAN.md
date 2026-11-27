# Master Backend Execution Plan — M0–M7

**Document status:** final planning consolidation, **pending founder sign-off**.  
**Implementation state:** NONE STARTED. This plan is not authorization for a provider, technology, real dataset, deployment or policy mutation.

## 1. Delivery principle
Implement the **Backend only** using **incremental protected vertical slices**, not a wholesale agent-generated monolith. Domain policy is independent from selected framework; protected effects require effect-time tenant, role/resource/rights, exact version/scope, maker-checker independence, current holds, audit and safe idempotency. A `MockExtractionAdapter` can generate field candidates; it is never a human reviewer. Independent catalog browse neither unlocks Trade Cases nor claims verified real suppliers.

## 2. Four execution increments (no extra planning phases)
| Increment | Milestones | Delivered future outcome |
|---|---|---|
| A — Foundation | M0–M2 | Source/CI/review baseline; same-oracle framework comparison; actual DB/auth/tenant/audit proof |
| B — Golden Path | M3 | Protected Synthetic Invoice ↔ Packing List complete journey; no unguarded review/link/compare |
| C — Integrity & Adapters | M4–M5 | Version/reliance/hold/retry; private documents & AI jobs; independent fictional catalog browsing |
| D — Verification & Handoff | M6–M7 | Product-level P0 evidence; recovery; measured performance/cost; qualified ADR decisions and separate synthetic demo signoff |

## 3. Milestone ownership, entry & exit gates
The **full source milestone entry/exit/no-go matrix is in** `../02_Work_Breakdown/04_MILESTONE_ENTRY_EXIT_AND_NO_GO.md`, and the decision-ready matrix is `registers/MILESTONE_ACCEPTANCE_MATRIX.csv`.
- `M0`: Start only after full planning acceptance, with verified read-only source and branch controls. Exit when source pinning, synthetic fixtures and real CI/test infrastructure are reproducible.
- `M1`: Django/DRF & FastAPI equivalent tested slices, with equal oracles; select framework with recorded evidence and human review.
- `M2`: actual PostgreSQL isolation, migration/rollback, cross-tenant, active-membership and audit/concurrency gates proven.
- `M3`: protected full Invoice/PL synthetic happy-path plus negative paths on real backend; hold guard must not be permissive stub.
- `M4`: version-scope freshness, late evidence, narrowly targeted holds and current reliance, idempotency/timeout/reconciliation; no unapproved D1.31 automation.
- `M5`: private object security, durable worker retry/resume, approved synthetic fixtures/catalog; external egress off by default.
- `M6`: Stage11 103 tests triaged and mandatory P0 **actually run** on product, real recovery tests and measurable workload/cost data. No auto PASS for missing environment.
- `M7`: Stage9 SP-01..09 and all ADR/rights gates reconciled; named authorities sign only qualified decisions, founder signs distinct synthetic demo readiness if appropriate.

## 4. Dependency strategy
- 53 non-gated WPs form an acyclic graph with **124** hard edges; 9 G-backlog WPs have **10** inbound planning dependencies, **134** total.
- `registers/EXECUTION_ORDER.csv` provides a **deterministic topological order, not a schedule**. Same-layer nodes are candidates for parallel work only after file ownership, source and test dependencies are reviewed.
- There is no defensible **time-critical path** or committed ETA; effort estimates are all `TBD_AFTER_TEAM_CAPACITY_AND_SPIKE`. Calculate duration and capacity after M0 environment and M1 measurements.
- `WP-M3-11` is an essential authoritative hold/reliance guard before protected human workflow; no temporary optimistic fallback.

## 5. Work items and distinct contract surfaces
- The only 62 WP IDs are those in `../02_Work_Breakdown/registers/WORK_PACKAGE_MASTER.csv`.
- Each mapped task is represented individually under `task_packets/` or `policy_gates/`, with source IDs, dependencies, role owner/reviewer, acceptance and evidence fields; all are `PLANNED`.
- 41 logical Stage6 operations ≠ 41 physical endpoints; do not generate endpoint-per-operation or table-per-domain-entity.
- APIs and DB implementation must not be frozen by Stage11 candidate SQL/OpenAPI. Physical choices require M1/M2 runtime evidence and ADR approval.
- 103 Stage11 test mappings, 41 operations, 32 invariants, 12 modules, 16 seams and 11 ADRs remain source-traced; planning coverage ≠ product tests passed.

## 6. Security and rights release rules
- Strict default deny if an operation's current membership, resource, maker independence, rights, version/scope, hold or required audit cannot be verified.
- Fail-safe isolation of external AI outages: independent qualified reads may continue, protected effects cannot be unlocked through cached stale permissions.
- Human review events and historical comparison outcomes are immutable; separate `historical_outcome`, `freshness` and `current_reliance`.
- No real customer documents or real-provider calls, no automatic commercial rule publishing, no Finding closure, no emergency recovery without documented authority and test evidence.
- M7 synthetic demo permission does not permit a real pilot or production deployment.

## 7. Backend/AI/FE/QA/DevOps handoffs
- Backend owns state and enforcement; Ragab produces synthetic AI candidates/fixtures and contracts, **not** backend review authority.
- Mostafa consumes versioned APIs and Viewer safe payloads; FE development itself is out of scope.
- Aya defines and checks test oracles and evidence, not an agent's optimistic status.
- Samar provides Backend-specific CI/DB/Storage/Restore support; cloud choice and deployment rights remain open.
- Founder/Backend Lead owns priorities, integration approval, architecture exceptions and acceptance (with independent review for protected code).

## 8. Stage12.4 completion does NOT mean execution started
Plan assembly with static QA is **ready for review**. Code start requires signer, source pinning, branch security/manual control, scoped environments and an individual WP `READY` packet with reviewer/test fixture rights. No code was executed or pushed from this deliverable.
