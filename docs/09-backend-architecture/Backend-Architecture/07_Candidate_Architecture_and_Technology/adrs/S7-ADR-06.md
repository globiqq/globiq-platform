# S7-ADR-06 — Private source storage

- **Status:** PROPOSED / Stage7 recommendation only (no accountable owner approval recorded).
- **Date:** 2026-11-25.
- **Scope:** Synthetic-only Globiq backend candidate.
- **Source anchors:** D1 Conditional Baseline; Stage 2–3 drivers; Stage4 domain; Stage5 modules; Stage6 contracts; architecture workflow Stage7.
- **Mandatory gates:** G1,G3,G6.

## Proposed direction
Private immutable object storage adapter with DB metadata and purpose/rights gate; signed URLs not instant revoke.

## Alternatives examined
Public uploads, raw bytes in audit, unrestricted signed URLs.

## Rationale and trade-offs
Preserves source and rights separation; URL revocation requires testing.

## Validation / reopen trigger
SP-03; source rights/provider region.

## Approval record
**PENDING:** Backend accountable decision owner + relevant FE, AI/Data, QA, DevOps and rights/business owners as applicable. No accepted status is implied by inclusion in this package.
