# Stage 09 — Human Review architecture (recommended)

**Status: PLANNING ONLY — for Founder review. Nothing here is approved or implemented.** Labels: **[REUSE]** existing Backend capability, **[ADAPT]** exists but needs a change, **[NEW]** missing, **[POLICY_GATED]** needs a Founder/policy decision first. Evidence: [`CURRENT_BACKEND_CAPABILITIES.md`](CURRENT_BACKEND_CAPABILITIES.md), [`STAGE08_TO_BACKEND_CONTRACT_MAPPING.md`](STAGE08_TO_BACKEND_CONTRACT_MAPPING.md).

## 1. Recommendation in one paragraph
**Do not build a second Human Review system.** The Backend already owns the review lifecycle (field review O20/O21 → independent link O22 → Backend-computed comparison O23 → immutable Finding O27/O28, with holds O35, freshness O36, recipient-safe reads O25/O26 and atomic audit O41). Stage 09 is the work of **connecting** that lifecycle to the NLP outputs and giving reviewers a way to *see* it, in the smallest steps the governance allows: (1) a trusted, version-bound **ingress** for the NLP result; (2) Stage 08 `cmp-0.1` as a **non-authoritative advisory artifact** shown to the Reviewer; (3) a **reviewer-facing read surface** over the existing operations; (4) later, policy-gated extensions (finding disposition, comments, clarification, additional fields and rules). The Backend keeps computing its own comparison from **human-reviewed** values; Stage 08 never grants approval, never writes a `ComparisonRun`/`Finding`, never closes anything.

## 2. Ownership boundaries
```mermaid
flowchart LR
  subgraph NLP["NLP workstream (services/document-processor)"]
    S17["Stages 01-07<br/>read, understand, extract,<br/>interpret, evidence, out-0.1"]
    S8["Stage 08<br/>deterministic comparison<br/>cmp-0.1 (advisory)"]
    S17 --> S8
  end
  subgraph BE["Backend (apps/api) — authority"]
    ING["Trusted ingress<br/>(exact version + digest binding)"]
    CAND["FieldCandidates (untrusted)"]
    ADV["Advisory comparison artifact<br/>(immutable, non-authoritative)"]
    REV["O20/O21 independent field review"]
    LNK["O22 independent scope link"]
    CMP["O23 Backend comparison<br/>(qualified rule)"]
    FND["O27/O28 Finding (OPEN)"]
    DSP["O29/O30 disposition<br/>POLICY_GATED"]
    GUARD["O35 hold · O36 freshness · O41 audit"]
  end
  subgraph UI["Reviewer UI (apps/web) — no authority"]
    VIEW["Typed, recipient-safe DTO views"]
  end
  S17 -- "out-0.1 / candidates" --> ING --> CAND --> REV --> LNK --> CMP --> FND --> DSP
  S8 -- "cmp-0.1 (bound to digests)" --> ING --> ADV
  ADV -. "shown to reviewer; changes nothing" .-> VIEW
  GUARD --- REV & LNK & CMP & FND & DSP & ADV
  FND & CMP & REV --> VIEW
```
| Component | Owns | Must not |
|---|---|---|
| NLP 01–07 | processing, extraction, interpretation, evidence | decide approval; write Backend state |
| Stage 08 | deterministic cross-document findings with evidence | grant approval; assert a verified relationship; overwrite a human decision |
| Backend | tenant isolation, roles, rights, maker-checker, holds, audit, immutable history, **every authoritative decision** | trust AI output blindly; store an AI outcome as its own run |
| UI | rendering of authorized DTOs | authorize, hide a result only in the UI, call OCR/DB/blob directly (WP-M5-08 negative test) |

## 3. Reuse analysis
| Capability | Reuse | Why not new |
|---|---|---|
| Review case + exact versions | **[REUSE]** `TradeCase` + `DocumentVersion` (O09, O12/O13) | a "review case" entity would duplicate tenant/case/version scope and break immutability proofs |
| Reviewer role, independence from makers | **[REUSE]** `Role.REVIEWER`, `independent_people`, provenance claims | maker-checker is a product invariant; a parallel check would weaken it |
| Field review (confirm/propose correction) | **[ADAPT]** O20/O21 currently `quantity` + `IV-01` only | extend field coverage only after policy; never bypass the append-only records |
| Version/scope link | **[REUSE]** O22 | Stage 08 relationship is declared, not verified; only O22 can link |
| Comparison | **[REUSE]** O23 under a **qualified** rule (demo-only today) | non-demo rules are `WP-G-04` `BLOCKED_POLICY` |
| Finding | **[REUSE]** O27/O28; **[POLICY_GATED]** O29/O30 | closure needs actor/reason/evidence policy (WP-G-01) |
| Freshness / recheck | **[REUSE]** O36 (merged); O24 (Draft PR #76, not accepted) | never inherit review/link; never auto-recheck |
| Holds, audit, idempotency | **[REUSE]** O35, O41, intents/receipts | every new protected write must use them |
| Recipient-safe reads | **[REUSE]** O25/O26 DTO pattern | disclosure rights are separate from creation rights |
| NLP ingress / advisory storage | **[NEW]** | nothing exists; protected-state write → FLV-7 |
| Evidence viewer with real locators | **[NEW]/[ADAPT]** | Backend evidence is `UNAVAILABLE` for fixtures; depends on WP-M5-01/M5-03 |
| HTTP routes for review reads/commands | **[NEW]** | none exist today |
| Reviewer UI | **[NEW]** | `apps/web` review screens are mock data |

## 4. The recommended end-to-end flow
```mermaid
sequenceDiagram
  autonumber
  participant U as Contributor (upload)
  participant B as Backend
  participant N as NLP 01-07
  participant C as Stage 08
  participant R as Reviewer
  U->>B: O12/O13 upload + commit (exact DocumentVersion, digest)
  B->>N: scoped exact-version request (O16, WP-M5-03; no egress by default)
  N-->>B: out-0.1 candidates + Stage 06 evidence refs (bound to digest)
  Note over B: O18 stores untrusted FieldCandidates; digest mismatch => rejected
  B->>C: two exact versions (only when a relationship is declared)
  C-->>B: cmp-0.1 (relationship provenance, findings, evidence, quality)
  Note over B: stored as immutable ADVISORY artifact, independently_verified=false
  R->>B: read DTOs (own rights, hold-checked, audited)
  R->>B: O21 confirm / O20 propose correction (independent of makers)
  R->>B: O22 confirm exact scope link (human act)
  R->>B: O23 request comparison (Backend rule, reviewed values)
  B-->>B: O27 immutable Finding (OPEN) when applicable
  Note over R,B: O29/O30 disposition stays disabled until WP-G-01
```

## 5. Data flow and what crosses the boundary
| Direction | Payload | Binding / guard |
|---|---|---|
| Backend → NLP | exact-version request (version id, digest, family) | rights checked **before** processing (O16); no egress for real data |
| NLP → Backend | `out-0.1` candidates (raw first, interpreted, states, evidence ids) | Backend verifies digest binding; maps states; ignores unknown keys; never trusts `processed` as correct |
| Backend → Stage 08 | two exact versions' `out-0.1` **only if** the relationship is declared | no pair inferred from numbers |
| Stage 08 → Backend | `cmp-0.1` | immutable advisory record; provenance preserved; no authority |
| Backend → UI | typed DTOs per recipient | Contributor/Reviewer detail by rights; Viewer lifecycle only; stale-history disclosure excluded |

## 6. Options considered
| | A. Advisory input (**recommended**) | B. Promote Stage 08 rules into the Backend rule path | C. Ingest `cmp-0.1` as `ComparisonRun` |
|---|---|---|---|
| Authority | Backend human path | Backend, with a published rule | AI asserts the outcome |
| Gate | FLV-7 for the new write | `WP-G-04` publisher authority, rule qualification | violates "no blind trust" and DB constraints |
| Value to reviewer | evidence-linked hints, more fields | consistent single engine | none that A lacks |
| Risk | low | medium (policy, duplication) | **rejected** |
Option B stays open as a **later** decision once a rule publisher exists.

## 7. Architectural invariants Stage 09 must preserve
Tenant isolation · exact-version binding · immutable history · maker-checker · hold fail-closed (O35) · audit atomic with effect (O41) · no raw documents in audit · no stale inheritance (new version ≠ old review/link) · no automatic recheck · historical outcome ≠ freshness ≠ reliance ≠ disposition (four independent axes) · AI never approves · the UI never authorizes · synthetic-only until rights gates open (WP-G-03, G-07).

## 8. Risks
| # | Risk | Severity | Mitigation |
|---|---|---|---|
| R1 | A reader treats advisory `cmp-0.1` as a decision | high | DTO label "advisory / unverified"; no field that looks like approval; contract test |
| R2 | Fixture assumption shown as a verified link | high | `independently_verified` const false end-to-end; UI wording; test |
| R3 | Two comparison engines disagree (IP03: Stage 08 `MISMATCH`, Backend `INCONCLUSIVE`) | medium | document that the Backend governs; show both with provenance; D-05 |
| R4 | Block-level evidence over-trusted | medium | `trust: limited` shown; never "confirmed" from location alone |
| R5 | Stale advisory shown as current | high | derive staleness from O36 lineage + digest equality; deny if unknown |
| R6 | Scope creep into disposition/closure | high | WP-G-01 stays blocked; negative tests |
| R7 | Protected-state write without evidence | high | FLV-7 checklist is a precondition of every write WP |
| R8 | Mock dashboard mistaken for capability | medium | label in UI plan; WP-M5-08 safe states |
| R9 | PR #76 (recheck) not accepted yet | medium | sequence Stage 09 writes after M4 closure; plan only read paths first |
| R10 | Vocabulary drift (`packing_slip` vs `PACKING_LIST`) | medium | D-03 before any family mapping |
