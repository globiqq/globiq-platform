# 05 — Invariants, transactions & concurrency

**Status:** Enforcement placement candidate; no DB / transaction isolation selected.

| ID | Invariant | Enforcement candidate / boundary | Failure |
|---|---|---|---|
| `S4-I01` | One ACTIVE organization per User (MVP) | Membership writes must serialize/uniquely enforce active state | Reject competing activation; audit |
| `S4-I02` | REMOVED membership terminal | No reactivation of same membership ID | New membership through onboarding/recovery |
| `S4-I03` | Admin grant distinct from operational role | No implicit Reviewer/Document access; no self role edit | Deny + auditable reason |
| `S4-I04` | At least one protected Admin path | Last admin cannot be routinely removed; restricted recovery 2 people | Block + restricted path |
| `S4-I05` | Org/resource/action/rights gates | Never use client tenant/role header as authority | Deny or hold affected action |
| `S4-I06` | Original DocumentVersion immutable | New source bytes require new version identity | Reject in-place overwrite |
| `S4-I07` | Source version provenance traceable | Uploader and qualified makers distinct from issuer/rights owner | Hold if independence unprovable |
| `S4-I08` | AI output never equals approved field | FieldCandidate immutable proposal/explicit uncertainty | Reject auto-approval |
| `S4-I09` | Review scoped to exact version and independent human | Reviewer not version maker; changed role/membership no loophole | Deny or hold |
| `S4-I10` | Link exact two versions + scoped relationship | Independent confirmer from makers of both, supported reviews and evidence | Reject unqualified link |
| `S4-I11` | Same Case/PO not sufficient for link | Require shipment/lot/line mapping qualification | NOT_RUN/HOLD |
| `S4-I12` | Comparisons explicit and rule/input qualified | Contributor or Reviewer requests; rule + UOM + rights + link | NOT_RUN or qualified outcome |
| `S4-I13` | New version never inherits review/link | Historic v1 stays; v2 review and link explicitly renewed | Mark affected old result STALE; no auto-run |
| `S4-I14` | Comparison Outcome vs Freshness vs Reliance distinct | HOLD does not rewrite MATCHED; STALE not generic hold | Block current reliance, preserve history |
| `S4-I15` | Finding disposition cannot modify comparison outcome | CLOSED_WITH_REASON keeps source outcome | Reject mutation |
| `S4-I16` | Viewer summary lifecycle only if rights qualify | Never include finding counts/values/outcome/evidence | Deny/omit protected fields |
| `S4-I17` | Rights are action/derivative/purpose-scoped | Read != extract != train != disclose; UNKNOWN not allow | Hold/deny affected operation |
| `S4-I18` | Evidence amendments append not overwrite | Contributor/Reviewer submit; independent Reviewer qualifies | No silent history replacement |
| `S4-I19` | Protective hold limited and authoritative | Triage evidence before human hold, trusted deterministic guard | Block affected current reliance |
| `S4-I20` | Hold propagation is dependency-aware | Other independent cases should not be blanket locked | Reconcile incomplete graph; safe scope |
| `S4-I21` | Evidence locator UNAVAILABLE is first-class | No fabricated page/coordinates/confidence | Return unknown and explicit provenance |
| `S4-I22` | No permission of source implies derived rights | Catalog/summary/alerts preserve license limits | Do not disclose unqualified derived data |
| `S4-I23` | Catalog never treated as real offer | Fictional firms and visible DEMO label, no stock/price claim | Reject misleading publication |
| `S4-I24` | Catalog source claim separated from fictional scenario values | Country trade flow not equivalent to origin or actual supplier | Unknown origin retained; audit transformation |
| `S4-I25` | No Search/Chatbot/Autonomous action in MVP | Browse list/details only; no automatic external effects | Reject unsupported API/actions |
| `S4-I26` | Receipt subtype explicit | Unqualified subtype cannot run specialized rules | NOT_YET_QUALIFIED |
| `S4-I27` | All 15 families targets not all released | Only qualified families/subtypes allowed | Explicit capability gate |
| `S4-I28` | Audit and decision coupled when consequential | Attempted protected action must not commit without required audit | Rollback or reconcile unknown outcome |
| `S4-I29` | Identity challenge not based only on membership ID | Person identity continuity for maker-checker & recovery approvals | No two-account bypass when same person known |
| `S4-I30` | Source and record retention not invented | Rights, deletion, expiry, legal hold are separate competent policies | Escalate before real-data use |
| `S4-I31` | No unauthorized cross-case or cross-tenant evidence dereference | Resolve references under effective actor/purpose/rights | Deny; no existence leakage |
| `S4-I32` | No automatic external acceptance inference | Sent != delivered != accepted; review != customs acceptance | Represent unknown precisely |

## Consistency boundaries (proposed)
1. `CreateDocumentVersion`: secure resource authorization, new immutable version + maker upload identity + rights provenance/evidence reference + required audit commit together. Do **not** wait for OCR within this transaction.
2. `ConfirmFieldReview`: membership/role and effective-time rights + Maker Set qualification **revision** + document version/field evidence + review event + required audit consistently. Stale provenance revision ⇒ conflict/hold.
3. `ConfirmVersionScopeLink`: exact pair and current qualified review refs + independent actor + rights/scope and link event, with revision guard.
4. `AcceptComparisonIntent`: explicit authorized request + idempotency identity, then execution reads coherent exact-version/link/rule/rights snapshot; any material change before completion requires requalification of current reliance.
5. `ActivateHold/ResolveHold`: authoritative hold boundary + required audit consistent. Downstream projections can update later only if effect-time guard prevents stale-qualified reliance.
6. `PublishCatalogRelease`: qualified source/rights and synthetic labeling + release reference atomically visible; do not half-publish a mixed catalog revision.
7. `AdminRecoveryExecution`: immutable approved plan + two independent human identities + current org authority guards + audit effect. No blanket support superuser.

## Negative race examples
- Two invited memberships becoming ACTIVE for a user simultaneously ⇒ exactly one current organization or one activation rejected.
- Reviewer role revoked between opening page and confirming ⇒ final write denied.
- Invoice v2 lands while comparison of v1 is running ⇒ computation remains bound to v1 snapshot, but cannot be misrepresented as latest/qualified current result.
- New Maker detected while hold being lifted ⇒ compare evidence/hold revision; reject old resolution.
- Repeated same request after timeout ⇒ reconcile exact attempt before retry; intentional new re-check distinct.
- Processing returns results out of order ⇒ bind to attempt and immutable source version, never overwrite newer source review.

## Not selected
Isolation level, optimistic vs locking, SQL DDL constraints, global vs per-org sequences, Kafka/outbox, event sourcing, cache type, exact idempotency TTL and retention horizon. Stage 7/11 must select based on these invariants and available workloads.
