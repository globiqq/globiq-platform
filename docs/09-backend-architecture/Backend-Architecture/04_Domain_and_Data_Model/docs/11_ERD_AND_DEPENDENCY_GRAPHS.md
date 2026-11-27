# 11 — Candidate logical ERD & dependency views

**IMPORTANT:** Mermaid is a visual reasoning model, not SQL DDL or final architecture. Cardinalities for the first vertical slice only; no global commercial order/shipment multiplicities asserted.

## A — Trade document slice
```mermaid
erDiagram
  ORGANIZATION ||--o{ TRADE_CASE : owns
  TRADE_CASE ||--o{ DOCUMENT : contains
  DOCUMENT ||--o{ DOCUMENT_VERSION : versions
  DOCUMENT_VERSION ||--o{ EXTRACTION_ATTEMPT : processed_by
  EXTRACTION_ATTEMPT ||--o{ FIELD_CANDIDATE : suggests
  DOCUMENT_VERSION ||--o{ REVIEW_EVENT : reviewed_in
  DOCUMENT_VERSION ||--o{ MAKER_CONTRIBUTION : attributed_to
  TRADE_CASE ||--o{ VERSION_SCOPE_LINK : holds
  VERSION_SCOPE_LINK ||--o{ COMPARISON_RUN : basis_of
  COMPARISON_RUN ||--o{ FINDING : yields
  FINDING ||--o{ FINDING_DISPOSITION : resolved_through
  DOCUMENT_VERSION ||--o{ PROVENANCE_AMENDMENT : amended_by
  PROVENANCE_AMENDMENT ||--o{ QUALIFICATION_HOLD : may_trigger
```
`VersionScopeLink → two exact DocumentVersion endpoints` and `ComparisonRun → rule version(s)` are separately constrained logical refs not drawn as simple cardinality lines. `PROVENANCE_AMENDMENT may_trigger HOLD` is conditional; not every accepted report triggers a Hold.

## B — Identity/Access
```mermaid
erDiagram
  USER ||--o{ MEMBERSHIP : joins
  ORGANIZATION ||--o{ MEMBERSHIP : admits
  MEMBERSHIP ||--o{ ADMIN_GRANT : may_hold
  ORGANIZATION ||--o{ INVITATION : issues
  ORGANIZATION ||--o{ RECOVERY_CASE : governs
```
An ACTIVE membership constraint is **at most one organization per User in MVP**, not at most one historical membership. User ID doesn't conclusively prove distinct humans.

## C — Marketplace
```mermaid
erDiagram
  TRADE_FLOW_DATASET_VERSION ||--o{ TRADE_FLOW_OBSERVATION : contains
  SYNTHETIC_CATALOG_RELEASE ||--o{ FICTIONAL_SUPPLIER_CARD : displays
  SYNTHETIC_CATALOG_RELEASE ||--o{ FICTIONAL_PRODUCT_CARD : displays
```
Catalog release lineage references one or more permitted dataset versions/method revisions; a fictional card is not an authentic source record.

## D — Reliance dependency graph
```mermaid
flowchart LR
  DV[Exact DocumentVersion + Maker Provenance] --> R[ReviewEvent]
  R --> L[VersionScopeLink]
  DV --> L
  L --> C[ComparisonRun]
  C --> F[Finding]
  H[QualificationHold] -. blocks current reliance .-> R
  H -. dependency propagation .-> L
  H -. dependency propagation .-> C
  NewV[New Invoice version] -. STALE affected old run .-> C
```
**Outcome remains historical** despite `STALE` or `HELD`. `HOLD` can affect otherwise current run. Propagation must follow actual decision references, not same-case blanket assumptions.
