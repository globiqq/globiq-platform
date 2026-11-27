# D1 Logical Domain and State Machines

**Status:** Design candidate under accepted DEC-01…30; not DB enums/ORM schema. Keep each axis independent. Historical decisions are append-only or reconstructable; current eligibility is evaluated separately.

## 1. Identity, membership, grants
- **User** stable identity reference. User may have multiple historical memberships, but **at most one ACTIVE** across organizations in MVP (DEC-01). Concurrency constraint must hold across create, invite accept, rejoin and recovery target placement.
- **Membership** per user/org with lifecycle: `INVITED` (pending acceptance), `ACTIVE`, `SUSPENDED`, `REMOVED` (terminal). Exact handling of expired invitation and cancellation is TBD; neither implies member active.
- **AccountSecurityLock** separate axis (`UNLOCKED`, `CONTAINMENT_LOCKED` candidate). Lock can block new effects without auto-removing membership or revoking historical identity.
- **AdminGrant** independent axis (`NONE`, `ACTIVE`, `REVOKED`; one current effective grant as justified), not operational role. OperationalRole optional `NONE|VIEWER|CONTRIBUTOR|REVIEWER`, max one active at time. A founder starts Admin+Contributor by trusted bootstrap event, not self-grant API.
- **Ordinary admin changes** only target *other* ACTIVE non-admin member; admin holders and self changes use separate protected flows; ensure last Admin cannot disappear by normal mutation.

### Membership transition guards (logical)
| Transition | Core checks | Audit obligations |
|---|---|---|
| Invite issued | Admin grant, same org, role preset, invite unique/expiry candidate | actor, org, recipient identity hint, role, invite id, time |
| Invite accepted → ACTIVE | invitation still valid, person matched, current membership uniqueness, security checks | active membership id, inviter, actor, previous status |
| ACTIVE → SUSPENDED | authorized admin, non-admin target or special secure flow, current state verified | reason, actor, target, old/new version |
| SUSPENDED → ACTIVE | trusted actor, current role requalified, security lock separately cleared, uniqueness | reactivation evidence/role decision |
| ACTIVE → REMOVED | authorized admin/special flow, last-admin and target guards | terminal removal, reason, no history deletion |
| REMOVED → ACTIVE | **FORBIDDEN**; fresh invitation/recovery creates NEW membership | new membership linked to old identity for audit only |

## 2. Documents and field review
- `Document` logical grouping; `DocumentVersion` immutable source identity and bytes/content fingerprint. v2 does not mutate v1 or inherit review/link or confirmed values.
- AI `FieldCandidate` value, certainty, evidence locator/UNAVAILABLE and pipeline version is a **proposal**, not an approval; processing `COMPLETED` != field review approved.
- `ReviewEvent` records actor stable person+membership, exact version, field scope, original candidate/correction, evidence, rights qualification, policy version, reason, time. Append rather than overwriting old approver. A reviewer may correct candidates during independent review, but any change to original document produces a new version and maker attribution.
- **Current review eligibility** is a projection/gate based on reviewer authority, qualified maker set, source rights, evidence, holds and exact version. Historical ReviewEvent remains even if current reliance becomes HELD or not qualified.

## 3. Version/scope link
- AI candidate link is `SUGGESTED` (non-authoritative). Reviewer must explicitly confirm **exact invoice and packing-list versions**, evidence, and shipment/lot/line scope, while independent of **both** maker sets. Same PO or Case insufficient.
- Candidate link states: `SUGGESTED` → `CONFIRMED` only after human guards; current reliance may be `QUALIFIED|HELD|SUPERSEDED|UNKNOWN`. A fresh version or material mapping change does NOT port an old link confirmation to v2.
- A reviewer who prepared one of the two linked versions cannot confirm the link; another independent reviewer may be needed even if both docs have individual approved reviews.

## 4. Comparison, freshness, findings
Maintain **orthogonal axes**, never a single `verified` field:

| Axis | Example values / constraints |
|---|---|
| `processing_state` | PENDING/RUNNING/COMPLETED/FAILED (candidate technical states) |
| `field_value_state` | PRESENT/MISSING/AMBIGUOUS/UNREADABLE; evidence may be UNAVAILABLE independently |
| `human_review_state` | not reviewed/reviewed/held (conceptual; version-bound) |
| `link_qualification` | proposed/confirmed/held/superseded (conceptual) |
| `comparison_outcome` | NOT_RUN / INCONCLUSIVE / MATCHED / POTENTIAL_DISCREPANCY; exact rule semantics TBD |
| `freshness` | CURRENT / STALE (separate from outcome and qualification) |
| `current_reliance` | QUALIFIED / HELD / NOT_QUALIFIED / UNKNOWN (candidate axis) |
| `finding_disposition` | OPEN / CLOSED_WITH_REASON; more dispositions need approval |
| `rights_status` | QUALIFIED / DENIED / UNKNOWN / EXPIRED / REVOKED per operation and recipient |

### Comparison invariants
1. Explicit qualified `Compare`/`Re-check` command only from authorized Contributor/Reviewer (DEC-23).
2. Exact versions + qualified field reviews + independent reviewer-confirmed scope link + applicable rule/units/lot + rights, checked at effect.
3. Persist **immutable result and dependencies**; never rewrite outcome to reflect later changes. If any prerequisite cannot be established, no false `MATCHED`.
4. Material new version/changed link → dependent historical result `STALE`; no automatic recheck. New explicit action after renewed qualification creates distinct run/result.
5. `CLOSED_WITH_REASON` concerns Finding disposition, **not** comparison outcome or commercial settlement.
6. A newly discovered maker conflict may leave comparison mathematically `MATCHED` and version-fresh `CURRENT` while current reliance `HELD`.
7. Reading summary must not reveal outcome or finding count to Viewer, and even lifecycle status needs source-derivative disclosure qualification.

## 5. Evidence and qualification holds
- `EvidenceAmendment`: submitted claim/evidence about a known exact DocumentVersion; never overwrite verified maker provenance directly. Conceptual state: `SUBMITTED` → `INTAKE_BLOCKED` or `PENDING_TRIAGE`; then `UNDER_ASSESSMENT` → `SUPPORTED|DISPROVED|UNRESOLVED` (assessment of claim, not official authenticity).
- `TriageDecision`: `NO_HOLD_REQUIRED|PROTECTIVE_HOLD_REQUIRED|NEEDS_MORE_EVIDENCE`; requires independent authorization for discretionary judgement. Objective deterministic policy violation can be blocked by trusted system guard (DEC-31 **recommended**).
- `QualificationHold`: `ACTIVE`, then `RESOLVED` only after independent qualified requalification; reason/scope/revision bound. Multiple holds can coexist. Resolving one does not clear others.
- `ImpactAssessment`: references evidence → decision(s) → links → comparisons → findings; close over actual dependency graph. If coverage unknown, block *unqualified impacted scope*; no org-wide indiscriminate pause.
- Requalification: DISPROVED concern may release only precisely affected hold after rechecks; CONFIRMED maker conflict means old self-review remains historical/non-reliable and fresh independent approval needed; UNRESOLVED keeps hold. No automatic comparison rerun.

## 6. Deterministic vs independent-human boundaries
Trusted system guards can deny or hold when **authoritative evidence** demonstrates duplicate active memberships, suspended actor, conflicting same-person maker/checker, revoked rights, version mismatch, missing approved link, or active qualified hold. An arbitrary user allegation and AI extraction are not authoritative evidence. Ambiguous provenance requires independent human assessment and may require protective hold (risk-qualified triage).

## 7. Consistency boundaries and pseudo-transitions
```text
ConfirmFieldReview(actor, version, field_set, expectedRevision):
  authorize(actor, org/resource/action, rights, purpose, time)
  require version immutable+current in intended scope
  require qualifiedMakerSet(version) and person(actor) not in makerSet
  require candidate/evidence & no active/unknown material hold
  compare expectedReviewRevision; append ReviewEvent + mandatory audit atomically

ConfirmVersionLink(actor, invoiceV, packingV, scope, expectedRevisions):
  authorize reviewer & rights for both sources and derivation
  require independent person(actor) from makerSets(invoiceV) ∪ makerSets(packingV)
  require qualified field reviews and exact scope/line evidence
  require not blocked by holds; commit immutable LinkConfirmation + mandatory audit

RequestComparison(actor, link, rule, idempotency_key):
  authorize Contributor/Reviewer and rights for comparison derivation
  require current link/reviews/scopes/field units/rule qualified at effect
  capture exact dependency snapshot; create new run once per same-intent key
  persist outcome (or NOT_RUN eligibility record semantics TBD), audit, lineage

ApplyProtectiveHold(triageOrSystemGuard, affectedRevision):
  require trusted authority & evidence qualification (human/guard as appropriate)
  capture authoritative block on direct cause + required audit as one consistent effect
  propagate derived display states with replay/reconciliation; effect guards stay effective

ResolveHold(independentReviewer, holdId, evidenceRevision):
  revalidate independence, current rights, evidence and all active holds at effect
  do not self-resolve; immutable resolution record + mandatory audit; no automatic recheck
```

## 8. Critical race semantics
- Revoke/suspend before command effect → no new protected effect based solely on old session/page read.
- New maker evidence while reviewer confirms → conflict/re-evaluate; pessimistic or versioned optimistic concurrency as proven by actual persistence.
- v2 uploaded during comparison of v1 → preserve v1 snapshot and evaluate current freshness honestly; never misattribute run to v2.
- Uncertain commit outcome after timeout → read authoritative state before retry; idempotency key distinguishes same retry from new explicit Re-check.
- Asynchronous hold propagation delayed → authoritative hold/eligibility check blocks protected effect even before read projections refresh.
- External issuer/processor response unknown → record unknown; never claim document authentic or approval granted.
