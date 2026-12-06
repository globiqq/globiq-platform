# Authorization and audit for Stage 09

**Status: PLANNING ONLY.** Authorization is **never designed from scratch here**: the Backend's model is the source of truth. This document states what Stage 09 must reuse, where a new protected write would be introduced, and which parts are policy-gated. Every new protected write below is **security-sensitive under FLV-7** (Review/Link/Compare, audit, protected state, possibly migrations and worker paths) and may not be implemented without the full FLV-7 evidence set and a Founder GO.

## 1. Authorization model to reuse [FACT]
| Concern | Existing mechanism | Stage 09 rule |
|---|---|---|
| Tenant / case isolation | organization-scoped locks (`locked_org`), every record carries `organization_id` + `case_id` + exact document/version; cross-tenant ⇒ `Denied` | every new read/write is qualified by the same scope tuple; no cross-tenant lookup by id alone |
| Roles | `Role.CONTRIBUTOR`, `REVIEWER`, `VIEWER`, admin; review commands require `Role.REVIEWER` | no new role; no role inferred from a UI |
| Projection by recipient | `Action`/`PROJECTIONS` (`comparison/projection`): Contributor/Reviewer `comparison_outcome`; Viewer `execution_state`, `freshness`; Admin no default detail | the advisory artifact gets its **own** DTO per recipient; Viewer receives lifecycle-level information only (no values, counts, ids, partner names) |
| Maker-checker | reviewer must be independent of **every** recorded maker (`independent_people`, provenance claims, locked users) | unchanged; Stage 08 introduces **no** maker and never counts as a reviewer |
| Rights / grants | fixed-scope read grants (`DocumentReadGrant`, `EvidenceReadGrant`), extraction grants, link/comparison/finding grants with separate **disclosure** grants | disclosure ≠ creation: a grant that created a record cannot disclose it (`grant.reference == finding.grant_ref ⇒ Denied`) |
| Holds / reliance | O35 `evaluate` → `VERIFIED_NO_HOLD / HELD / UNKNOWN`, re-checked under locks after the intent lock and before audit | any Stage 09 write calls it at effect time; `UNKNOWN` denies |
| Caller never supplies authorization facts | facts are re-derived from the session | an ingestion caller (NLP) supplies **content**, never rights, roles or relationship authority |
| Fail closed | unknown/uncommissioned authority denies | live authority remains uncommissioned: Stage 09 may only run on synthetic scope |

## 2. New protected writes proposed (each **needs Founder GO and FLV-7**)
| Proposed operation | Effect | Guards it must use | Why it is not already covered |
|---|---|---|---|
| **S09-INGEST** — accept an NLP `out-0.1` result for an exact version | stores untrusted `FieldCandidate`s (same contract as O18) | worker identity (`extraction_worker_authority`), exact attempt/version/digest, evidence-ref validation, idempotent intent, audit+receipt | O18 exists only for the local mock producer (`globiq.local.mock-syn-v1`); an NLP producer is not commissioned |
| **S09-ADVISORY** — record an advisory `cmp-0.1` artifact for two exact versions | one immutable record; **no** run, finding, link or review created | tenant/case scope, both versions exact and latest, digests equal, payload validated (schema, forbidden keys, `independently_verified == false`), O35 on both endpoints, audit+receipt in the same transaction | no operation stores AI comparison output; creating a record is a protected-state write |
| **S09-ADVISORY-READ** — disclose the advisory to a recipient | DTO only | separate disclosure grant, per-purpose audit applicability (unknown ⇒ deny), stale-history disclosure excluded as in O26 | disclosure rights are separate from creation |

Out of scope and **POLICY_GATED**: finding disposition (O29/O30, `WP-G-01`), free-text comments, clarification/escalation, new comparison rules (`WP-G-04`), real data (`WP-G-03`), real reviewer confidentiality (`WP-G-07`).

## 3. Rules for the NLP-to-Backend boundary
1. **Backend does not blindly trust AI output.** Payloads are validated structurally and semantically; unknown properties are ignored, an unknown enum value is "needs attention", never success; `processed` is never read as correct.
2. **Stage 08 grants nothing.** The advisory DTO has no approval/verification/decision field; the Backend rejects a payload containing one (the `cmp-0.1` validator RES-2 vocabulary is the model).
3. **No authority by assertion.** A relationship, a reviewer identity, a hold decision or a rights statement carried in an NLP payload is data, never an input to authorization.
4. **Idempotency.** `comparison_id` (a content identity independent of file locations) plus the Backend intent key identify a replay; the same key with different content conflicts (existing `IntentConflict` semantics).
5. **No raw documents in audit.** The audit row carries identifiers, digests and revisions only (O41 invariant).

## 4. Audit requirements [FACT + PROPOSAL]
| Event | Existing pattern | Required content (identifiers only) |
|---|---|---|
| any protected effect | effect + `CommittedIntent` receipt + `record_applied(AppliedDecision(correlation_id, membership_revision, policy_revision, after_revision, effect_id))` in one durable transaction | actor, membership + revision, organization, case, exact version ids, digests, operation, purpose, resource revision |
| denied/unknown | fail closed, no effect | audit **applicability** decided per purpose; unknown ⇒ deny the read |
| replay | same key, same intent ⇒ original receipt; no duplicate effect | `effect_id` equality is verified |
| **advisory** (S09-ADVISORY) | same | adds `comparison_id`, advisory schema version, relationship mode (a code), `independently_verified = false` |
Audit failure ⇒ the whole transaction rolls back (proven for O21; required for every new write). Audit tables are append-only; **ledger/approval events are never edited or deleted**.

## 5. Policy-gated items (restated)
| Item | Gate | Smallest necessary change if approved |
|---|---|---|
| Finding disposition | `WP-G-01` `BLOCKED_POLICY` (G10-04) | actor qualification + reason taxonomy + effect-time check, then a **separately scheduled** implementation of O29/O30; until then no mutation endpoint |
| Non-demo comparison rule | `WP-G-04` (G10-03) | designate a rule publisher authority; then qualify a Stage 08-derived rule through the existing rule-version path |
| Packing slip ↔ Packing List | owner Q8 | an explicit written mapping decision, per family |
| Free-text comments / clarification | not in the catalog | add as a **new operation** with its own classification and audit rights |
| Real documents / customers | `WP-G-03`, `WP-G-07` | rights, retention, egress, confidentiality boundary approved first |
| NLP producer identity | M5-03/M5-04 | commission a producer identity under the worker-authority pattern |

## 6. What this document does not authorize
Any code, migration, endpoint, policy or ledger entry. It records no verification, approval or risk acceptance (FLV-3/4); such records exist only as the Founder's dated comment and ledger event.
