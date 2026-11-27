# S7-ADR-01 — Domain-modular core

- **Status:** PROPOSED / Stage7 recommendation only (no accountable owner approval recorded).
- **Date:** 2026-11-25.
- **Scope:** Synthetic-only Globiq backend candidate.
- **Source anchors:** D1 Conditional Baseline; Stage 2–3 drivers; Stage4 domain; Stage5 modules; Stage6 contracts; architecture workflow Stage7.
- **Mandatory gates:** G1,G2,G3,G5.

## Proposed direction
Prefer core monolith with BE-M01..12 logical ownership and ports; add separate worker if measured.

## Alternatives examined
Single giant CRUD, full 12-service microservices, hybrid split upfront.

## Rationale and trade-offs
Lower coordination cost and atomic protected decisions; requires import-boundary fitness tests.

## Validation / reopen trigger
SP-01/SP-02; changes in team topology, confidentiality or scale.

## Approval record
**PENDING:** Backend accountable decision owner + relevant FE, AI/Data, QA, DevOps and rights/business owners as applicable. No accepted status is implied by inclusion in this package.
