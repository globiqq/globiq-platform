# 13 — Risks, gaps & decisions-by-exception

## Risk register

| Risk | Severity | Issue | Owner / action | Status |
|---|---|---|---|---|
| `S4-R01` | HIGH | Unknown client rights and external processor permissions | Founder + rights owner — No real customer/provider processing without source-specific authorization | OPEN: real data |
| `S4-R02` | HIGH | Org-wide Reviewer read scope may violate client confidentiality | Founder + customer/rights authority — D1 org-wide access remains synthetic; scope-based confidentiality gate before real pilot | OPEN: real data |
| `S4-R03` | HIGH | Two independent eligible humans unavailable for last-admin recovery | Founder + security operations — Hold restricted recovery; do not implement fictitious universal support override | OPEN: real recovery |
| `S4-R04` | HIGH | Identity matching across accounts insufficient | Backend + security — Stable user + qualified same-human evidence; hold uncertain cases | PROPOSED |
| `S4-R05` | HIGH | Source and derivatives rights simplified to is_allowed | Backend + rights owner — Per-operation purpose and derivative rights with UNKNOWN=HOLD | PROPOSED |
| `S4-R06` | HIGH | Comparison source scope ambiguous | Backend + domain reviewer — Qualified exact link and unit rules; no automatic match | PROPOSED |
| `S4-R07` | HIGH | Stale revalidation or delayed hold propagation | Backend + QA — Authoritative effect-time guard and dependency graph | PROPOSED |
| `S4-R08` | HIGH | SD02 conceptual labels promoted to mandatory tables | Backend owner — Mark logical candidates and freeze only after Stage5/11 approval | GUARDED |
| `S4-R09` | HIGH | False verified supplier from trade-flow dataset | AI Data + Backend + QA — Fictional labels and source/invented separation | PROPOSED |
| `S4-R10` | MEDIUM | Receipt ambiguous subtype silently assigned | Backend + AI Data — NOT_YET_QUALIFIED until subtype verified | PROPOSED |
| `S4-R11` | HIGH | Loss of audit/decision version links | Backend + QA — Append-only ReviewEvent/decision reason and protected consistency | PROPOSED |
| `S4-R12` | MEDIUM | Fictional dataset release with unqualified source license | AI Data + founder — No release until permitted lineage and derivative rights qualified | OPEN: sourced data |
| `S4-R13` | MEDIUM | Unknown performance/capacity hides data access cost | Backend + DevOps — Delay indexes and partitioning until traffic/payload metrics | UNKNOWN |
| `S4-R14` | HIGH | Data retention/delete rules inferred globally | Founder + rights/privacy owner — No fixed expiry/residency promises without competent policy | OPEN: real data |
| `S4-R15` | MEDIUM | No runnable backend on verified repository main | Backend owner — Treat this pack as candidate design; check code/branches at implementation planning | KNOWN on inspected main |
| `S4-R16` | MEDIUM | Catalog→trade-case coupling accidentally mandatory | Backend + FE — Independent data ownership and explicit optional future handoff | GUARDED |

## What we can complete without founder interruption
- Choose candidate logical IDs/relationships, impact graph refs, append-only record strategy and test design.
- Model synthetic Invoice/PL and independent catalog with denied/unknown states.
- In later Stages 5–8 evaluate module boundaries, API versions, database and deployment from these drivers.
- Propose reversible options without inventing rights/authority or production SLA.

## Material decision gates, not approved by this stage
1. **Real customer document pilot:** org-wide Reviewer reach vs customer confidentiality, actual source/derivative/OCR processor rights, residency/retention, cross-party sharing. Founder + qualified rights/privacy owners required.
2. **Emergency recovery used with real accounts:** actual two independent persons with evidence of authority, and emergency containment runbooks. Cannot simulate humans into existence.
3. **Cross-case document reuse / external multi-party onboarding / broader trade obligations:** would change product behavior and cardinalities — needs founder scope decision when demanded.
4. **Additional document families:** 15 are targets; if some cannot pass type/subtype field/rule tests by release, founder decides actual released subset, not silent engineering reduction.
5. **Anonymous public demo catalog access:** externally visible exposure policy requires founder decision when API exposure scope frozen; no default assumed.

## Design debt / stage constraints
- No observed backend schemas, measured workloads, production API, data sizes, or selected provider on inspected `main`; physical model cannot be validated today.
- Original Business Analysis contains separate research alternative hypotheses; this package does not rewrite BA09 or claim approved legal/commercial TO-BE.
- Detailed rights grant model and proof of unique physical person for maker/recovery remain under security review. Where uncertainty affects consequential action, HOLD/DENY.
- Whether `Reviewer` can both submit and qualify own amendment when independent of original decision: D1 package leaves a specific guard open. Candidate conservative policy: require different assessor when amendment submitter is materially interested in resolution; route to security review before freeze. Not attributed to founder acceptance.
