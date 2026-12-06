# Review states and transitions

**Status: PLANNING ONLY. This document introduces no new persisted state.** It lists the states the Backend **already** records and proposes one **derived, read-only** "workflow position" for the reviewer UI. A new persisted state, transition or policy would be **POLICY_GATED** and is not proposed.

## 1. Existing state machines [FACT, from code constraints]

| Record | States | Transitions | Source |
|---|---|---|---|
| `ExtractionAttempt` | `REQUESTED` (rev 1) → `COMPLETED` (rev 2, source `VERIFIED`, result digest) · `FAILED` (rev 2: `SOURCE_UNAVAILABLE` or `INVALID_RESULT`) | one transition, immutable afterwards (`extract_attempt_lifecycle`) | `documents/extraction_models.py` |
| `FieldCandidate.value_state` | `PRESENT`, `NOT_APPLICABLE`, `MISSING`, `AMBIGUOUS`, `UNAVAILABLE`, `UNREADABLE` | immutable per attempt | `mock_extractor.py` |
| `CorrectionProposal` → `ReviewEvent` | append-only; `ReviewEvent` one-to-one with its proposal; per-version revision | no update/delete | `documents/review_models.py` |
| `VersionScopeLink` | exists / does not exist (immutable, one per mapping) | created by O22 only | `links/models.py` |
| `ComparisonRun.comparison_outcome` | `NOT_RUN`, `INCONCLUSIVE`, `MATCHED`, `POTENTIAL_DISCREPANCY`; `freshness_at_creation = CURRENT`; `current_reliance = UNKNOWN` | immutable; new run = new record | `comparison/models.py` |
| **Freshness (derived, O36)** | `CURRENT`, `STALE`, or `Unavailable` (fail closed) | recomputed on read from version lineage; never stored over the run | `comparison/freshness.py` |
| **Reliance (O35)** | `VERIFIED_NO_HOLD`, `HELD`, `UNKNOWN` | evaluated at effect time under locks | `decision_qualification/services.py` |
| `Finding.disposition` | **`OPEN` only** (DB constraint) | `CLOSED_WITH_REASON` etc. are **not available** until WP-G-01 | `findings/models.py` |

The architecture's four independent axes stay independent: **historical outcome · freshness · reliance · finding disposition** — none may mutate another ([Stage 11 design 08](../../09-backend-architecture/Backend-Architecture/11_Detailed_Backend_Design/docs/08_REVIEW_LINK_COMPARISON_AND_FINDINGS.md)).

## 2. Advisory artifact (proposed record, no state machine)
The Stage 08 advisory artifact is **immutable and has no lifecycle of its own**. What a reader sees is **derived on read**:

| Derived label | Rule |
|---|---|
| `ADVISORY_BOUND` | both stored digests equal the exact versions' digests and no newer version exists for either document |
| `ADVISORY_STALE` | a later committed version exists for either document (O36 lineage, or digest differs) |
| `ADVISORY_UNAVAILABLE` | lineage unknown/unqualified ⇒ fail closed, never "bound" |
| `ADVISORY_REJECTED` (at ingestion, not stored) | digest mismatch, schema invalid, `independently_verified != false`, forbidden key present, tenant/case mismatch |

These are **read-time derivations** like O36, not stored states.

## 3. Derived reviewer "workflow position" (read model, **PROPOSAL**)
Computed from existing records only, shown to the reviewer; **never stored, never a gate, never an authorization input**:

```mermaid
stateDiagram-v2
  [*] --> UPLOADED: version committed (O13)
  UPLOADED --> EXTRACTED: ExtractionAttempt COMPLETED, candidates present
  EXTRACTED --> FIELDS_REVIEWED: ReviewEvent for the exact version (O21)
  FIELDS_REVIEWED --> LINKED: VersionScopeLink exists (O22)
  LINKED --> COMPARED: ComparisonRun exists (O23)
  COMPARED --> FINDING_OPEN: Finding OPEN (O27)
  FINDING_OPEN --> FINDING_OPEN: disposition disabled (WP-G-01)
  COMPARED --> STALE: newer version (O36)
  FINDING_OPEN --> STALE: newer version (O36)
  STALE --> UPLOADED: new version restarts the path (no inherited review/link)
```
Two orthogonal badges accompany the position: **freshness** (`CURRENT/STALE/Unavailable`) and **reliance** (`VERIFIED_NO_HOLD/HELD/UNKNOWN`). The advisory label (§2) is a third, informational badge. A position the code cannot establish is shown as *unknown*, never optimistic.

## 4. Transition rules (all existing; restated so Stage 09 cannot weaken them)
| From → to | Allowed only if | Denied otherwise because |
|---|---|---|
| candidates → field review | actor is `REVIEWER`, independent of every recorded maker, provenance/rights/hold revisions current, exact version latest (`number > version.number` exists ⇒ deny) | maker-checker; stale version |
| field review → link | link reviewer independent of **both** versions' makers; coverage rows exist; mapping attested | PO/number alone is insufficient; independence |
| link → comparison | exact link revision, fresh (`CURRENT`) at creation, no hold on either endpoint | stale link; hold |
| comparison → finding | qualified run, current upstream O23 qualification, exact reviewer | no finding without a qualified run |
| any → new version | new immutable version; old records untouched | history immutability |
| stale → recheck | fresh independent review **and** link for the successor, then explicit O24 | no implicit recheck; no inheritance |
| finding open → closed | **not available** | `WP-G-01` `BLOCKED_POLICY` |

## 5. What this document deliberately does not do
It adds no `REJECTED`, `ESCALATED`, `CLARIFICATION_REQUESTED`, `APPROVED` or `CLOSED` state. Any such state needs an approved policy (WP-G-01 and a new operation) and is recorded in [`OPEN_DECISIONS.md`](OPEN_DECISIONS.md).
