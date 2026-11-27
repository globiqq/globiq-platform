# S7-ADR-02 — Relational authoritative state

- **Status:** PROPOSED / Stage7 recommendation only (no accountable owner approval recorded).
- **Date:** 2026-11-25.
- **Scope:** Synthetic-only Globiq backend candidate.
- **Source anchors:** D1 Conditional Baseline; Stage 2–3 drivers; Stage4 domain; Stage5 modules; Stage6 contracts; architecture workflow Stage7.
- **Mandatory gates:** G1,G2,G3,G5.

## Proposed direction
PostgreSQL shared tenant-scoped relational DB candidate; RLS only if independently tested defense in depth.

## Alternatives examined
Mongo document primary, tenant DB per org, SQLite live.

## Rationale and trade-offs
FK/constraints/transactions fit lineage; query scope and RLS privilege risks remain.

## Validation / reopen trigger
SP-02; client isolation/legal or query scaling evidence.

## Approval record
**PENDING:** Backend accountable decision owner + relevant FE, AI/Data, QA, DevOps and rights/business owners as applicable. No accepted status is implied by inclusion in this package.
