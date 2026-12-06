# Stage 09 Phases 04 + 05 — integration architecture

**Status: DESCRIPTION OF WHAT EXISTS NOW. Not an approval.** The diagram separates what is built and verified, what is a draft kept out of the repository, and what is not connected.

```mermaid
flowchart LR
  subgraph NLP["NLP (unchanged)"]
    S08["Stage 08 cmp-0.1 result"]
  end

  subgraph P02["Phase 02 (committed, pure)"]
    ADAPT["validate + adapt<br/>advisory stage09-advisory/1"]
  end

  subgraph P04["Phase 04"]
    PURE["prepare_storage (pure, committed)<br/>bindings are supplied by the Backend,<br/>never generated"]
    DRAFT["DRAFT, not committed:<br/>identity_advisoryartifact<br/>composite FKs, digest trigger, append-only,<br/>verified on local PostgreSQL 17.11 (database level)"]
    SVC["protected write service<br/>NOT BUILT: needs authority design,<br/>D-01, FLV-7 evidence"]
  end

  subgraph BE["Backend (authority, unchanged)"]
    READS["five GET routes (Phase 03)<br/>O25 O26 O28 O31 O22"]
    DB[("PostgreSQL: runs, findings, links, audit")]
    READS --- DB
  end

  subgraph P05["Phase 05: Review Workspace (apps/web, committed)"]
    CLIENT["reviewApi: GET only,<br/>exact-shape responses"]
    CARDS["Backend cards (green)"]
    ADV["Machine advice (gold, dashed)<br/>local file preview only"]
  end

  S08 --> ADAPT --> PURE
  PURE -.-> SVC
  SVC -.-> DRAFT
  DRAFT -. "NO read projection exists" .-x P05
  READS --> CLIENT --> CARDS
  ADAPT -- "advisory JSON file (offline)" --> ADV
  REV(["Reviewer"]) --> P05
```

## Reading it
* **Solid arrows exist and are tested.** The only Backend data the interface shows comes through the five Phase 03 routes. The only Stage 08 content it shows is an advisory **file** that the reviewer loads, which never leaves the browser.
* **Dotted arrows are not connected.** There is no service that writes the draft table, so nothing flows into it; and there is no read projection of a stored advisory, so the interface cannot display one from the Backend. The page says so (*Stage 08 advice is not connected*).
* **The draft table is outside the repository** (a saved patch): it is database-level evidence for a design, not a capability.

## Boundary by boundary (each verified on its own)
| Boundary | Verified by | Not verified |
|---|---|---|
| Stage 08 result → advisory | 63 contract tests on real results; mutation-checked | acceptance by the Backend (no ingestion) |
| advisory + bindings → record prepared | 19 pure tests; agreement with the schema; 9 injected defects caught | any authorization (it qualifies nothing) |
| record → database (draft) | 18 PostgreSQL cases on local PostgreSQL 17.11; reversal protection; concurrency; immutability | service authorization, tenancy of a caller, custody, audit atomicity; CI foundation |
| Backend reads → UI | 59 frontend tests with stubbed responses mirroring the Backend allowlists | a live Backend; a browser |
| Advisory file → UI preview | model tests on real adapter output; component tests | in-browser file handling |
