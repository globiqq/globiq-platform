# 02 — Candidate architecture baseline (logical, NOT runtime-validated)

## Primary topology hypothesis
One domain-modular authoritative backend core. Logical blocks `BE-M01..BE-M12` are responsibilities, **not** individually deployable services. Within-process ports guard module boundaries; stable HTTP/JSON is the preferred public contract candidate; a separate AI worker is optional, justified by measured heavy processing and failure isolation.

```mermaid
flowchart TB
  FE["Frontend / Browser"] -->|"Authenticated, scoped command/query"| API["Backend Core / Trusted policy enforcement"]
  subgraph CORE["Proposed domain-modular core"]
    API --> ID["M01 Identity / M02 Rights"]
    API --> CASE["M03 Cases / M04 Documents / M05 Candidates"]
    API --> DEC["M06 Review / M07 Link / M08 Compare / M09 Findings"]
    API --> REL["M10 Holds / M12 Audit"]
    API --> CAT["M11 Fictional Catalog"]
  end
  CORE --> DB[("PostgreSQL candidate — authoritative structured state")]
  CORE --> OBJ[("Private object storage candidate — bytes")]
  CORE -->|"Durable version-bound intent"| JOB["Worker boundary candidate / Fake or approved AI provider"]
  JOB -->|"Candidate results only; rights recheck"| CORE
```

## Data and decision ownership
- `BE-M01/02`: active membership, Admin Grant versus operational role, source rights and effective permission.
- `BE-M03/04/05`: trade case and exact document version; immutable source bytes and evidence; source-bound extraction candidates.
- `BE-M06/07/08/09`: human review, exact scope link, qualified deterministic comparison, separate finding disposition.
- `BE-M10`: authoritative reliance and holds; NOT equivalent to historical comparison result or freshness.
- `BE-M11`: fictional catalog release only, independent from document flow.
- `BE-M12`: decision-grade audit, not owner of business truth; log != audit != event sourcing.

## Consistency boundaries
Keep authoritative protected transition and mandatory minimal audit consistent; effect-time role/rights/maker/hold checks; copy history immutably; separate projections/notification from authoritative qualification. Retry with intent-bound idempotency and reconciliation on unknown outcomes. DB/object integrity and qualified rights must survive restore or affected effects stay held.

## Technology status
`Django/DRF` = leading candidate only; `FastAPI` = challenger; `PostgreSQL` = leading relational candidate; storage/vendor/queue/cloud region = OPEN. `Transactional outbox + durable worker` is candidate, not committed broker. Do not claim PostgreSQL/RLS or real S3 effects tested by Stage9 SQLite/in-memory reference.
