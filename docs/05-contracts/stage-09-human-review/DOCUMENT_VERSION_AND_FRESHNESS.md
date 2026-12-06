# Document versions, freshness and recheck

**Status: PLANNING ONLY.** The Backend's version model is reused unchanged. Sources: `documents/models.py`, `comparison/freshness.py` (O36, merged in PR #75), `comparison/models.py`, WP-M4-01 records (L-073…L-076), Draft PR #76 (O24, not accepted), [Stage 11 design 08](../../09-backend-architecture/Backend-Architecture/11_Detailed_Backend_Design/docs/08_REVIEW_LINK_COMPARISON_AND_FINDINGS.md).

## 1. Facts that govern Stage 09
| Fact | Detail |
|---|---|
| Versions are immutable | `DocumentVersion(document, number, digest, maker …)`, one per `(document, number)`; a new upload creates version `number + 1`; nothing is edited |
| Everything is exact-version bound | review, link, comparison and finding records carry version ids **and digests** (and attempt ids) |
| History is never rewritten | an older run keeps its `comparison_outcome`, `freshness_at_creation = CURRENT`, `current_reliance = UNKNOWN` forever |
| Freshness is derived | O36: `CURRENT` unless **either** endpoint has a later committed version; unknown/unqualified lineage ⇒ `Unavailable` (never `CURRENT`). Qualified **only** for the approved synthetic IV-01 → IV-02 lineage (L-075); "IV-02 never succeeds IV-03"; S2 has no successor authorization |
| No inheritance | v2 inherits **no** review or link of v1 (Stage 11 design 08; WP-M4-02 negative acceptance "old link on v2 or implicit recheck denied") |
| No automatic recheck | recheck is an **explicit** new command (O24) after fresh independent review and link; never auto-run on upload |

## 2. How `cmp-0.1` and the advisory artifact fit
`cmp-0.1` is bound to each document by `inputs.*.source_digest` (SHA-256 of the exact PDF bytes) and `output_id`. The Backend adds its own `version_id` and `number`.

| Situation | Required behavior |
|---|---|
| Advisory received for versions V1 (invoice) and P1 (packing) | accept only if both stored digests equal the payload digests **and** V1/P1 are the latest versions of their documents; record immutably |
| A later version V2 of the invoice is committed | the advisory for (V1, P1) becomes **`ADVISORY_STALE`** by derivation (never edited, never deleted); shown as historical, not as current |
| Lineage cannot be qualified (any lineage other than the qualified one) | `ADVISORY_UNAVAILABLE`: **deny disclosure**, exactly as O36/O26 do |
| Stage 08 re-run on (V2, P1) | produces a **new** `cmp-0.1` and a **new** advisory record; the old one is untouched; **no** link/review is copied |
| Digest in a payload does not match the stored version | rejected at ingestion; nothing stored |
| Same document bytes re-uploaded | Backend decides whether it is a new version; the advisory binds to the version id, not to the digest alone |

## 3. Review, link and comparison on a revision (restating the existing contract)
```mermaid
sequenceDiagram
  participant B as Backend
  participant R as Reviewer
  Note over B: v1: review + link + run + finding (all immutable)
  B->>B: new invoice version v2 committed (O13)
  B-->>B: O36: run for v1 => STALE (derived; outcome unchanged)
  Note over B: advisory (v1,p1) => ADVISORY_STALE (derived)
  R->>B: fresh independent field review of v2 (O21)
  R->>B: fresh independent link (v2,p1) (O22)
  B->>B: Stage 08 re-run for (v2,p1) => new advisory
  R->>B: explicit recheck (O24, PR #76)  => NEW run, once
  Note over B: v1 run, link, finding remain as history
```

## 4. Freshness, reliance, outcome and disposition stay four axes
| Axis | Changed by a revision? |
|---|---|
| Historical outcome | **no** |
| Freshness (O36) | yes — derived to `STALE` |
| Reliance (O35) | independent; a new hold can make reliance `HELD`; unknown ⇒ `UNKNOWN` |
| Finding disposition | **no** (still `OPEN`; closure disabled) |
| Advisory label | derived like freshness |

## 5. Known limits to carry into the plan
* Freshness qualification covers **only** the synthetic IV-01 → IV-02 lineage; real or other lineages are `Unavailable` until qualified (a decision, not a bug).
* O24 recheck is **not accepted** (PR #76); the Stage 08 re-run trigger therefore cannot be tied to an accepted Backend recheck yet.
* The O36 exact oracle and the full concurrent version race are `NOT_RUN` in the M3 record; WP-M4-07 owns the race regression.
* Two documents with identical bytes but different version ids are **different** Backend versions; the digest alone never identifies a version.
* Stage 08's `comparison_id` ignores input file *locations* but is **not** a version identity.

## 6. Test obligations that follow (detailed in [`TEST_AND_ACCEPTANCE_PLAN.md`](TEST_AND_ACCEPTANCE_PLAN.md))
v2 never inherits v1 review/link/advisory · advisory goes stale on a newer version, with the old record unchanged · unknown lineage denies · digest mismatch rejected · concurrent v2 commit vs advisory ingestion · replay and conflicting intent · re-run creates a new record · tenant isolation on every read.
