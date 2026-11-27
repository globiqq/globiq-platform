# S7-ADR-04 — Protected API boundary

- **Status:** PROPOSED / Stage7 recommendation only (no accountable owner approval recorded).
- **Date:** 2026-11-25.
- **Scope:** Synthetic-only Globiq backend candidate.
- **Source anchors:** D1 Conditional Baseline; Stage 2–3 drivers; Stage4 domain; Stage5 modules; Stage6 contracts; architecture workflow Stage7.
- **Mandatory gates:** G1,G4,G6.

## Proposed direction
HTTPS JSON externally and in-process module ports; explicit rights-filtered DTOs.

## Alternatives examined
GraphQL everywhere, gRPC per module, direct browser-to-AI.

## Rationale and trade-offs
Simple browser compatibility, strong server-side disclosure boundaries.

## Validation / reopen trigger
SP-01/SP-06; other clients or transport needs.

## Approval record
**PENDING:** Backend accountable decision owner + relevant FE, AI/Data, QA, DevOps and rights/business owners as applicable. No accepted status is implied by inclusion in this package.
