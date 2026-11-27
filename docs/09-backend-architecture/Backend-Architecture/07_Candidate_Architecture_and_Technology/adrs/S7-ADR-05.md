# S7-ADR-05 — Document job dispatch

- **Status:** PROPOSED / Stage7 recommendation only (no accountable owner approval recorded).
- **Date:** 2026-11-25.
- **Scope:** Synthetic-only Globiq backend candidate.
- **Source anchors:** D1 Conditional Baseline; Stage 2–3 drivers; Stage4 domain; Stage5 modules; Stage6 contracts; architecture workflow Stage7.
- **Mandatory gates:** G3,G5,G6.

## Proposed direction
Durable DB-backed intent/outbox + leased worker first; conditional Celery/managed queue after measured evidence.

## Alternatives examined
OCR on request path, mandatory Kafka, fire-and-forget on_commit only.

## Rationale and trade-offs
Crash/retry/reconciliation with lower initial infra, at-least-once safe.

## Validation / reopen trigger
SP-04; backlog, provider 429, restart and ops costs.

## Approval record
**PENDING:** Backend accountable decision owner + relevant FE, AI/Data, QA, DevOps and rights/business owners as applicable. No accepted status is implied by inclusion in this package.
