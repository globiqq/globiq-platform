# D1 Authorization & Trust Boundary ADR Pack (Candidates)

## ADR-D1-001 — Enforcement at protected business-effect boundary
**Status:** RECOMMENDED; parent SD07 `ADR_003_CANDIDATE_AUTHORIZATION_ENFORCEMENT.md` remains NOT DECIDED for production.  
**Context:** Organization-scoped documents, derivative evidence, human review and link/compare operations occur via direct HTTP, internal module calls and potentially asynchronous jobs. Gateway authorization by itself cannot know exact doc version, maker set, rights/recipient, current hold or source licensing. SD04 uses O2 modular monolith as **exploratory** baseline only.

**Alternatives:**
- **A. Logical in-process policy enforcement inside protected application/domain command and query boundaries**; shared policy evaluator plus resource-specific invariants, actor context, revalidation. Pros: minimal moving parts for MVP; cons: guard bypass risk if internal code directly mutates state.
- **B. External centralized policy service** plus local object/transaction guards. Pros: cross-system policy reuse; cons: latency, outages, stale policy caches, extra operational/cost burden for unverified scale.
- **C. API gateway-only guards** — insufficient for asynchronous/internal effects and resource/rights predicates; reject as sole control.

**Recommendation:** A **for synthetic thin-slice architecture study** with explicit PEPs in case, document, human review, link, compare, evidence/hold and protected read paths, using domain-specific capability methods rather than unguarded ORM mutations. This is **not** approval for modular-monolith deployment, framework selection or unqualified production access.

**Invariants:** no decision based solely on client-supplied role/org; no successful protected mutation without active membership, policy+rights, exact resource and effective-time guard; bypass tests and code review for internal worker command paths. Use trusted server principals for legitimate system deterministic guards with restricted command permissions, not universal impersonation.

**Revisit trigger:** real pilot needing cross-org delegated access, actual codebase topology, measured workload, controlled security reviews or evidence that in-process enforcement cannot be sufficiently isolated.

## ADR-D1-002 — Separate action authorization from data operation/disclosure rights
**Status:** RECOMMENDED, grounded in SD04/SD05/SD07 conceptual rights model and accepted role policies.

**Decision shape:** require *both* qualified action authority and operation-specific source/derivative rights. Evaluate recipient, purpose, exact version, expiry/revocation and derivative. A Viewer minimal summary does not sidestep source rights. Allowlist response fields server-side; query permission does not grant file download or external sharing. Unknown/denied rights prevent affected disclosure, keeping unrelated safe investigation available. **No automatic grant from AI, Admin Grant, file upload, or legal-sounding UI labels.**

**Alternatives rejected for safe baseline:** one global `is_verified`/`can_view` Boolean; front-end hiding of API data; trusting derived metrics as rights-free; static permission captured at task enqueue.

**Open:** exact lawful basis, processor region and contracts, dataset source license, retention, export/real data, privacy review. No external legal approval is claimed.

## ADR-D1-003 — Append decisions and version current reliance separately
**Status:** RECOMMENDED; preserves accepted DEC-19, 21–30.

**Decision shape:** `ReviewEvent`, `LinkConfirmation`, `ComparisonResult`, `EvidenceAmendment`, `TriageDecision`, `HoldResolution` keep durable versioned historical fact; qualified current reliance, freshness and findings are independent projections/conditions. Corrections append events, not rewrite old decision identity. Store minimum typed provenance/decision dependency graph. Do not require full Event Sourcing; exact physical persistence and cryptographic tamper-evidence requirements TBD.

**Alternatives:** overwrite the latest record (loses accountability), use one status field `VERIFIED` (false generalization), full event-sourced system (unjustified complexity for present scope). Audit writes critical to effect should be consistent with state commits.

## ADR-D1-004 — Risk-qualified protective hold with deterministic guard and human triage
**Status:** RECOMMENDED DEC-31 implementing accepted DEC-27…30.  
**Option:** objective system-observed maker/reviewer same-person or other proven invariant violations block automatically at protected effect. Human judgement of credible new reports and materiality belongs to a qualified independent Reviewer; submitter and affected Reviewer cannot create/resolve protective hold on their own. A risk-qualified hold is not a finding of wrongdoing. Scope to affected dependency chain and require auditable release. Failure to calculate all derived projections does not release protected authority.

**Alternatives:** human-only even for proven direct invariant (dangerous latency), hold on every report (denial-of-service), hold only after confirmed final conflict (unsafe reliance window), Admin universal override (violates DEC-06/28).

**Risk:** incorrect deterministic person resolution causes false holds; require exact qualified identity matching, clear evidence of decision policy and manual independent correction path. No AI automated accusations.

## ADR-D1-005 — Emergency recovery and last-admin governance
**Status:** FOUNDER-DECIDED PRINCIPLES / IMPLEMENTATION BLOCKED.

**Accepted:** containment separate; protect last admin; no support backdoor; two independent humans verify/approve plan, approver executes exact plan; stable membership history; new authorized representative gets Admin Grant only. Missing operational proof standards and qualified independent human individuals preclude claiming usable recovery in real pilot. Recommend deny recovery effect absent completed verifier/approver evidence and a reversible audit trail.

**Alternatives to avoid:** founder account self-recovers without independent humans, same human two accounts, global support super-admin, restoration of revoked Admin Grants merely upon reactivation, mutating removed membership.

## ADR-D1-006 — No implicit production stack selection
**Status:** Deferred by design. Backend Skill Stage 7 requires actual drivers/repository. SD09 says O2 modular monolith exploratory and O3 worker isolation study. Do not select JWT/OIDC provider, DB, policy engine, cloud, message queue, distributed transaction, event-sourcing, file store, malware scanner or storage region solely from this D1 dossier.

## Policy decision invocation model — candidate interface
```text
Authorize(actor, org, action, resource, purpose, recipient?, scope?, decisionTime):
  assert trusted authentication + no security lock
  assert ACTIVE membership + organization constraint
  assert effective role/grant for exact action
  resolve resource server-side; check ownership and related version/scope
  evaluate source and derivative rights for exact operation and recipient
  enforce business-specific guards (maker independence, review/link, hold, version)
  if any required determination is denied/unknown/expired/revoked: DENY or HOLD
  return short-lived, non-transferrable, request-scoped decision context
```
Do not persist the returned decision as a timeless permission token. For queued work, store intent/references only, then reauthorize just before protected effect.

## Enforcement placement checklist
| Seam | Required check |
|---|---|
| Case list/detail | membership, tenant, case role/purpose |
| Document upload | role, case, source storage/processing rights, version integrity |
| Extraction request to Ragab's interface | exact source, provider purpose/recipient rights, task scope |
| Candidate read | source-derived disclosure rights, no evidence leakage |
| ReviewEvent commit | qualified Reviewer, stable-person maker exclusion, exact version, hold/revision |
| Link confirmation | independent of both maker sets, exact scope, review/rights |
| Compare request/commit | Contributor/Reviewer, explicit, qualified inputs/rule, hold/freshness |
| Viewer summary | server allowlist, summary derivative rights, no raw outcome/counters |
| Evidence attachment/qualification | intake rights, independent assessor, current evidence revision |
| Hold activation/resolution | trusted guard or independent actor, exact impact graph, audit |
| Admin grant/recovery | separate secure flow, last-admin guard, 2 humans when recovery |
| Async/worker effect | fresh current auth+rights+hold at effect, no trust in queue snapshot |
| External transfer/export | separate independent recipient/purpose rights and business authority, **out of synthetic current exposure** |

## ADR acceptance process
All ADRs require source references, explicit reviewer/owner, alternatives, tradeoffs, threat & negative tests, revision trigger and approval evidence. This file gives recommendations not fabricated signatures. If an ADR alters customer visibility/roles/scope, founder approval is required.
