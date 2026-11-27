# 09 — Synthetic Marketplace (RJ-01): independent bounded model

## Scope from MVP-SC/MVP-TRACE
Catalog is **browse-only list and detail**, with generated fictional suppliers/products. The data build is based on **qualified permitted trade-flow analysis** (exporting country → product category → importing country + source/period/limits); no real seller, price, inventory, verified origin, contact or live offer inferred. NO Search, chatbot, ranking, RFQ or transaction flow in this MVP.

## Conceptual source-to-release chain
```mermaid
flowchart LR
  DS[Permitted trade flow dataset + rights] --> OBS[Versioned source observations]
  OBS --> METHOD[Documented transformation method / seed]
  METHOD --> REL[Qualified synthetic catalog release]
  REL --> S[Fictional supplier cards]
  REL --> P[Fictional product cards]
  P --> B[Browse list and item detail]
  S --> B
  REL -.no implied trade case creation.-> TC[Independent Trade Case]
```

## Required record separation
| Record | Source-derived? | Required caution |
|---|---|---|
| `TradeFlowDatasetVersion` | External published/permissioned source | Period and reuse rights are not assumed |
| `TradeFlowObservation` | Yes, when qualified | Trade flow says nothing about existence of particular supplier |
| `SynthesisMethodVersion` | Internal reproducible method | Document mapping/seed and limitations; no model mandated |
| `FictionalSupplierCard` | Fictional | `is_synthetic=true`, no false identity/website/stock |
| `FictionalProductCard` | Fictional | Demo product context; avoid fabricated verified trade origin |
| `SyntheticCatalogRelease` | Versioned generated snapshot | Source lineage, required label, release status, withdraw path |

## Publication gates
- Data source/period, license rights for analysis and derivative display, and transformation/seed lineage recorded.
- Distinguish legitimate source-derived route/product counts from invented fictional company/product narrative.
- No real company name guessed from a fictional profile; unknown origin remains UNKNOWN.
- Validate missing keys, duplicates, source linkage, synthetic flag for every card, and whether list/detail are consistent within one release.
- Backend serves read-only qualified snapshots. Whether browse is anonymous is **OPEN**, not decided by model.
- Separate independent audit of source rights and publishing rights; cannot assume public data is unrestricted for derivatives.

## Physical non-decisions
No geospatial DB, search engine, vector store, recommendation index or supplier verification service. A simple versioned list/detail projection is sufficient logical target before workload measurement.
