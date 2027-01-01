# Stage 09 Phases 02 + 03 — integration architecture

**Status: DESCRIPTION OF WHAT EXISTS NOW. Not an approval.** The diagram shows how the pieces relate and, just as important, where nothing is connected.

```mermaid
flowchart LR
  subgraph NLP["NLP workstream (unchanged)"]
    S07["Stage 07 Output out-0.1"] --> S08["Stage 08 cmp-0.1 (deterministic, advisory)"]
  end

  subgraph P02["Phase 02: packages/contracts/stage09_advisory (pure code, candidate)"]
    V["validate_source()"] --> A["adapt()"]
    A --> ADV["advisory document stage09-advisory/1<br/>ADVISORY_NON_AUTHORITATIVE<br/>backend_binding: UNRESOLVED<br/>mappings: MAPPED / UNMAPPED / UNSUPPORTED / POLICY_BLOCKED / REQUIRES_DECISION"]
  end

  subgraph BE["Backend (authority) - existing services, unchanged"]
    O25["O25/O26 comparison projections"]
    O28["O28 finding read"]
    O22["O22 link read"]
    O31["O31 metadata read"]
    DB[("PostgreSQL: runs, findings, links, audit")]
    O25 --- DB
    O28 --- DB
    O22 --- DB
    O31 --- DB
  end

  subgraph P03["Phase 03: reviewer_reads (GET only, allowlisted, neutral 404)"]
    R1["/comparison-runs/.../detail"]
    R2["/comparison-runs/.../lifecycle-summary"]
    R3["/findings/..."]
    R4["/trade-cases/.../metadata<br/>closed: always 404"]
    R5["/trade-cases/.../version-scope-links<br/>closed: always 404"]
  end

  S08 -- "cmp-0.1 JSON (offline file)" --> V
  R1 --> O25
  R2 --> O25
  R3 --> O28
  REV(["Authorized reviewer (session)"]) --> P03

  ADV -. "NO ingestion path, NO persistence,<br/>NO Backend version ids, NO link" .-x BE
```

## How to read it
* **Solid arrows** exist and are tested. The only input to Phase 02 is a `cmp-0.1` **file or object**; its output is an in-memory advisory document.
* **The dotted, crossed arrow is the point.** There is no path from an advisory into the Backend: no endpoint, no table, no ingestion job. The advisory is validated and shown as advice; the Backend answers from its own reviewed data. Building that path is S09-WP-4 and S09-WP-5 and is **not authorized** (it needs D-01, a migration and FLV-7 evidence, and the M5 contracts).
* **Phase 03 does not touch Phase 02.** The read routes expose only records that already exist in the Backend, through services that already own authorization, tenancy, freshness and disclosure. They know nothing about Stage 08.

## Separation, concretely
| Concern | Stage 08 / advisory side | Backend side |
|---|---|---|
| Identity | `cmp_<hex>`, `doc_<hex>`, `out_<hex>`, SHA-256 digests | `cmp-syn-<pk>`, UUID document versions, `dv-syn-*` fixture ids |
| Outcome vocabulary | `MATCH, MISMATCH, MISSING_VALUE, AMBIGUOUS, NOT_COMPARABLE, REQUIRES_REVIEW` | `NOT_RUN, INCONCLUSIVE, MATCHED, POTENTIAL_DISCREPANCY` |
| Authority | none (`ADVISORY_NON_AUTHORITATIVE`) | human-reviewed values, independent link, qualified rule, audit |
| Relationship | declared, never verified | independent human act (O22) |
| Compared fields | 24 | `quantity` only |

The demonstration (`test_demonstration_advisory_artifact_is_separate_from_backend_records`, CI) reads the IP03 advisory next to the Backend's own detail for a synthetic run and asserts: different ids, different vocabularies, no shared document identity, nothing of the advisory persisted in any Backend table, and Backend record counts unchanged. The local counterpart is `tests/contracts/stage09_advisory/demo_ip03.py`. **No live integrated ingestion is claimed or built.**
