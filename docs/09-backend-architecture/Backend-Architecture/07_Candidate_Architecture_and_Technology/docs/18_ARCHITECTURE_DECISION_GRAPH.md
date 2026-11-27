# 18 — Architecture Decision Graph and Owner Boundaries

```mermaid
flowchart TB
    FE[Browser / Frontend] -->|HTTPS JSON, authenticated| API[BE Modular Core - Candidate]
    subgraph CORE[One logical modular backend deployable]
      I[BE-M01 Identity] --> AUTH[BE-M02 Authorization / Rights]
      CASE[BE-M03 Cases] --> DOC[BE-M04 Documents]
      DOC --> EX[BE-M05 Extraction Coordinator]
      EX --> REV[BE-M06 Review]
      REV --> LINK[BE-M07 Link]
      LINK --> COMP[BE-M08 Compare]
      COMP --> FIND[BE-M09 Findings]
      HOLD[BE-M10 Qualification/Holds] -. effect-time guards .-> REV
      HOLD -. effect-time guards .-> LINK
      HOLD -. effect-time guards .-> COMP
      CAT[BE-M11 Demo Catalog]
      AUDIT[BE-M12 Audit]
    end
    API --> PG[(PostgreSQL - Candidate)]
    API --> OBJ[(Private Object Storage - Adapter)]
    EX -->|durable permitted job intent| OUT[(Outbox / Job Ledger Candidate)]
    OUT --> WORKER[AI / OCR Worker - Optional separate process]
    WORKER -->|candidates, never approval| EX
    DATA[AI/Data: Synthetic Catalog Producer] -->|qualified release| CAT
```

**Important:** Logical diagrams indicate *responsibility/flow*, not separate HTTP microservices or exact dependency direction of code imports. BE-M01/M02 are trusted platform boundaries, not an authorization bypass. External data-provider/cloud choices are conditional.

```mermaid
flowchart TD
  R[Review on DocumentVersion v1] --> L[Confirmed Link v1+PL v1]
  L --> C[ComparisonRun historical MATCHED]
  P[Late Maker Evidence] --> H[Authoritative Reliance Hold]
  H -. current reliance check .-> R
  H -. guards .-> L
  H -. guards .-> C
  V[Invoice v2] --> S[Freshness STALE for dependent prior runs]
  C -. unchanged historical outcome .-> S
  NEW[Fresh independent Review+Link] --> RE[Explicit Re-check Intent]
  RE --> NEWC[New ComparisonRun]
```
