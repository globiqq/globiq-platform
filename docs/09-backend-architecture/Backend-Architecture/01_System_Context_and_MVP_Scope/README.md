# Stage 01 — System Context, MVP Boundary & Stakeholders

**Status: CONSOLIDATED / WORKING, not independently approved as a finished Stage 01.**

### Current working MVP
1. **Document Agent (core):** private, authorized Trade Case; first supported document families **Commercial Invoice** and **Packing List**, exact immutable versions, extraction candidates and source evidence, independent human review, explicit qualified linking by shipment/lot/line scope, explicit deterministic comparison, separate findings, STALE and HOLD controls.
2. **Marketplace (separate):** browse list and item detail of clearly labeled fictional/synthetic catalog records from appropriately permitted trade-data work. **No search** in the current MVP.

### Excluded from this MVP
Chatbot/RAG, autonomous agents, external bank or customs submissions, real supplier verification, live commercial transactions, customer-document processing without cleared rights.

### Authority and traceability
- Product direction: `Globiq MVP Implementation Roadmap v1.0` — **founder working direction, not a signed build/release authorization**.
- D1: 30 explicitly accepted founder decisions for narrow policy constraints; subsequent proposals remain RECOMMENDED or OPEN.
- Source-boundary crosschecks: [`../04_Domain_and_Data_Model/docs/01_SOURCE_BOUNDARY_AND_PRECEDENCE.md`](../04_Domain_and_Data_Model/docs/01_SOURCE_BOUNDARY_AND_PRECEDENCE.md) and [`../10_ADRs_and_Conditional_Baseline/docs/01_DECISION_STATUS_AND_SCOPE.md`](../10_ADRs_and_Conditional_Baseline/docs/01_DECISION_STATUS_AND_SCOPE.md).

The marketplace must not become a required prerequisite to document review. Other document families are qualified incrementally, not implied operational.
