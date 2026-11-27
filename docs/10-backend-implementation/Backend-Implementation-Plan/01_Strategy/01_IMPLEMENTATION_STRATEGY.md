# Stage 12.1 — Implementation Strategy (Canonical Draft)

**Baseline:** `Backend-Architecture.zip` consolidated v0.1; D1 accepted decisions; conditional Stages 02–11.  
**Delivery status:** proposed execution strategy, not implementation authorization or production approval.  
**Repository:** `globiqq/globiq-platform`; observed Nov 27 main HEAD `a5a6f8caef088f29b29d09f69c780457b4127505` (reconfirm at plan execution).  
**Implementation lead:** Founder/Backend. **No agent work initiated.**

## 1. Goal and measurable end state

Deliver a **real, runnable, testable synthetic-first Backend** supporting an authorized, auditable Commercial Invoice ↔ Packing List workflow and an independently browsable fictional Marketplace. The goal is a **qualified vertical slice**, not “many endpoints”.

The minimum valuable complete document path is:

1. trusted authentication / active membership / organization-scoped case;
2. immutable Invoice + Packing List versions with explicit source/digest/rights state;
3. **mock/synthetic** extraction candidates tied to exact version, attempt and evidence status (no fictitious source claims);
4. qualified independent human review of exact versions and scope;
5. independently qualified version–shipment/lot/line link;
6. **explicit** comparison using a versioned, qualified **synthetic/demo rule** and compatible UOM/scope;
7. historical result, separate Finding, minimal Viewer projection, mandatory decision audit;
8. new version → affected old reliance `STALE`; newly discovered provenance conflict → protective `HOLD`, never rewrite historical outcome;
9. explicit requalification and fresh comparison request only when qualified.

A product may be demonstrated only with approved synthetic fixtures, no live bank/customs/commercial assurance claims. Real customers/provider calls are **separate opt-in gates**.

## 2. Strategy choices and reasoning

| Dimension | Recommended method | Why / avoided alternative |
| --- | --- | --- |
| Delivery unit | **Vertical slices with real negative tests** rather than database-first mass CRUD or 41 endpoints | Early end-to-end feedback validates policy, tenancy and data lineage |
| Core shape | Domain-modular core, 12 logical responsibility blocks; optional AI worker seam | Preserve state owner & avoid premature 12 microservices |
| First integration | Fake/extraction adapter and synthetic fixtures, not live AI vendor | Rights/costs are unqualified and AI output must not approve |
| Framework | **Django/DRF vs FastAPI same-case spike**, decision recorded after tests | Stage9 FastAPI-only reference cannot settle fair choice |
| Persistence | PostgreSQL candidate tested on real engine before ORM/migrations lock | SQLite reference cannot prove RLS, pooling or transaction isolation |
| Review/Link/Compare | Explicit server-side effect-time authorization, version/scope, maker independence, holds and audit | No security-by-UI; no “temporary bypass” |
| Work orchestration | Durable processing intent/outbox candidate; queue/worker choice conditional | No assumed exactly-once, fixed retry count or broker |
| Source bytes | Private storage adapter with immutable version/digest/rights references | No public PDF URLs or inferred consent |
| Marketplace | Independent qualified synthetic catalog release; browse list/detail only | No sourcing dependency for Trade Case; no search/matching/checkout |
| Release approach | Internal synthetic environments → verification gates → founder review | No auto pilot or product launch based on docs/static checks |
| Agents | Planning-specific task contracts **after complete Stage12 plan acceptance**, isolated branches, human review | No autonomous full-repo rewrite or auto-merge |

**Decision authority:** This table is a **Stage12.1 recommendation**. It does not promote S10 ADRs to `ACCEPTED` or approve Django/PostgreSQL/cloud/provider.

## 3. Execution increments — minimum complete useful outcomes

Keep the previously issued **M0–M7 identifiers** from Stage11 Handoff; cluster them in **four delivery increments**, not another set of 15 small planning phases.

### Increment A — Controlled foundation & proof (M0–M2)
- **M0:** pin source references, synthetic fixture rights and build repository governance; access-controlled development environments, review/CI rules, evidence tracking. Still *planning-only* until the full Stage12 plan is accepted.
- **M1:** implement an equivalent narrow protected Review/Link/Auth spike in Django/DRF and FastAPI; judge with the same oracles; founder selects framework **after evidence**.
- **M2:** real PostgreSQL candidate schema/migrations and tenant/role/identity/concurrency experiment, with a rollbackable test database. Auth must be genuine (not Stage9 x-user spoof).
- **Exit:** chosen stack decision trace (or explicit no-go), green repeatable tests and verified tenant/membership isolation on actual candidate persistence. **Do not** claim full Stage9 closure by default.

### Increment B — Protected Golden Path (M3)
- Real runnable synthetic Case → immutable Invoice/PL versions → mock candidates → independent Review/Link → explicit Compare → safe Viewer DTO + audit.
- **Critical qualification:** protected endpoints **must stay disabled / deny by default** until exact-version independence, tenant, data-rights, provenance/hold guards and transaction/audit consistency are present and tested. Full expanded late-evidence triage can come in Increment C; missing guards may not become a temporary authorization bypass.
- Synthetic deterministic rule fixtures are **test-only**, not production trade rule approvals.
- **Exit:** authorized happy path *and* negative tests on real backend; no current reliance permitted without the relevant hold guard. No release authorization.

### Increment C — Integrity, integration and parallel browse (M4–M5)
- **M4:** version-scope stale semantics, provenance amendments, independent hold triage/targets, guarded hold resolution, idempotency/retry/unknown reconciliation and audit immutability.
- **M5:** private object adapter, digest/rights/access-revocation tests, bounded durable extraction jobs and mocked or properly permitted provider contract; qualified synthetic Marketplace release and browse list/detail **parallel to document path after foundational rights checks**.
- **Exit:** crash/duplicate/rights/hold/recheck behavior proven with synthetic cases. **No** real-provider/document activation by default.

### Increment D — Evidence-driven acceptance and handoff (M6–M7)
- **M6:** P0 security/tenancy/concurrency/failure tests, schema/contract tests, genuine PostgreSQL/storage/worker restore drill, basic telemetry and measured performance/cost inputs. No invented service-level numbers.
- **M7:** reconcile all Stage9 SP-01–09 and 11 ADR candidates with observed evidence, get named acceptance or record an explicit blocker/rework decision; prepare rollout/rollback and on-call role ownership.
- **Exit:** `ACCEPTED` **only for decisions proven and signed**, with continued real-data/commercial gates remaining closed if not separately approved.

### Why this order?
`Sources/rights & repository governance → framework proof → real DB/tenant/auth → immutable document state → protected human decisions → explicit comparison → late-change/failure hardening → external adapters/catalog → product security & recovery proof → acceptance.`

**P0 safety gates are not deferred**: where a later increment elaborates a feature, the earlier increment must deny that operation until its required checks exist.

## 4. Cross-team parallelization (not parallelizing shared authority)

- **Backend/Founder** owns protected domain state, authorization, exact-version transactions, integration decisions and PR acceptance.
- **Ragab + AI/Data** can develop versioned synthetic fixtures/contract tests and offline extraction evaluation independently, without direct writes to Review/Link/Comparison authoritative state. Marketplace dataset rights and release quality remain separately gated.
- **Mostafa / FE** can design typed API consumption and safe status/Viewer rendering against versioned mock contracts, no raw provider credentials or direct private document access.
- **Aya / QA** writes independent oracles early (BOLA, maker/checker, stale, held, duplicate, failed audit) and only marks tests `PASS` after running against the actual environment.
- **Samar / DevOps** can configure local/staging infrastructure, CI, credential isolation, logging, and recovery rehearsal, without assuming cloud or deployment authorization.
- Business/domain/rightsholder authority remains **non-delegable to AI agents** for approval of rules, rights, real-customer processing, Finding closure and emergency Admin recovery.

**Unsafe parallelism:** concurrent edits to the same authoritative schema/state machine or unreviewed public APIs; merge when contract revisions and migration order disagree; AI-generated changes to business permission policy without the owner.

## 5. Environments and evidence policy

1. **Source/repo planning:** read-only review; no code modifications until planning package accepted.
2. **Experiment:** synthetic fixtures, isolated environment, narrow A/B prototypes. These are not real product passes.
3. **Integrated development:** runnable backend with reproducible tests, pinned branch/commit + migration IDs + environment versions + fixture hashes.
4. **Synthetic staging:** isolated, least-privilege test deployment with no real customer data or unapproved provider egress; manual smoke and failure drill.
5. **Real pilot / production:** **out of scope** until separate rights, confidentiality, policy, cost/operational and release approvals.

Every acceptance statement carries one of `PROPOSED`, `DESIGNED_NOT_RUN`, `EXECUTED_REFERENCE_ONLY`, `EXECUTED_PRODUCT`, `REVIEWED`, `ACCEPTED` plus evidence ID, environment, source SHA and human signer. No promotion from documentation QA into runtime pass.

## 6. Release / rollback philosophy

- Feature toggles/default-deny for policy-gated operations. Do not let a missing hold/right check fall back to a permissive path.
- Expand/contract migration and reversible deployment steps where feasible; **do not** assume irreversible business history can be rolled back by deleting rows.
- Incident response isolates affected intents/versions; preserve immutable decisions and audit; reconciliation for uncertain commits.
- Rollback **code** independently of state and schema wherever safe; rehearse restores of DB + object bytes + audit/hold/job state before operations signoff.
- No external consumer/API-breaking changes without versioned contract compatibility check.

## 7. Gates and unresolved decisions

| Gate | Required evidence / owner | Interim safe rule |
| --- | --- | --- |
| Framework winner | M1 same-oracle Django/DRF vs FastAPI, founder review | None selected |
| DB/tenant/RLS | PostgreSQL migrations, composite integrity, pooled isolation, concurrency, Backend/QA/DevOps review | No product-level security claim |
| Provider/job/storage | Retry/expiry/revocation/restore evidence; AI + Backend + DevOps review | Fake/offline adapters and synthetic bytes only |
| Stage9 P0 | Product tests, never reference-only | `VALIDATION_GATE_OPEN` |
| Finding closure & commercial rule publisher | Named business authority/policy | No public mutations enabled |
| D1.31 late evidence triage guard | Founder approves mechanics / verifies accepted D1 without silent promotion | Deterministic guard proposed, independent human qualification where policy mandates |
| Real customer files, OCR provider egress, retention/export | Rightsholder/legal/product owner permission plus deployment review | **Blocked** |
| Real-customer reviewer scope | Founder confidentiality decision | Synthetic only |
| Emergency Admin recovery | Two independent eligible people and signed procedure | Live recovery blocked |
| Performance/cost/RPO/RTO | Measured workload and founder budget/service targets | `TBD`, no invented SLA |
| Repository source/branch governance | Verified source import, branch protection/reviews/CI actual settings | No direct `main` mutation; human-controlled merges |

## 8. Outcome: what Stage12.1 does and does not authorize

**Prepared now:** goal, delivery structure, ordering logic, ownership model, exit criteria, environment boundaries, risk controls, and mapping to prior M0–M7. This is the complete **strategy-level** deliverable.

**Not prepared yet (Stage12.2 and beyond):** individual work packages, dependency DAG, task estimates, acceptance cases for each task, agent system instructions, final CI scripts, sprint schedule, team commitments, final implementation-plan ZIP.

**No change performed:** no repository write, `CLAUDE.md`, migration, task assigned to Claude, PR, deploy, implementation test run, framework adoption, or data permission grant.
