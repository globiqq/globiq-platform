# 17 — Operational ADR Candidates (All Proposed)

| ID | Proposed choice | Rejected/alternative | Evidence required to accept |
|---|---|---|---|
| S8-ADR-01 | Fail closed protected effect when current policy/rights/audit unavailable; degrade unrelated reads | Accept stale cached authorization | P0 fault injection + revocation and hold race proof |
| S8-ADR-02 | Intent-bound idempotency, DB audit consistency, outbox candidate, idempotent job worker | Synchronous OCR and best-effort events; assume exactly-once | Commit/ACK crash, duplicate delivery, UNKNOWN reconciliation tests |
| S8-ADR-03 | Private staging/quarantine and immutable object digest + reconciler | Public blobs/DB-only PDFs or unprotected presigned links | Object/tenant/revocation/storage restore spike |
| S8-ADR-04 | Minimal redacted operational telemetry separate from mandatory audit | Log raw documents or equate logs with audit | Telemetry leak test, alert usability and audit invariants |
| S8-ADR-05 | Multi-component backup/restore (DB+blobs+audit+intents) with drill proof | DB-only dump and untested restore | SP-08 executed restore, measured outcome, owner-approved targets |
| S8-ADR-06 | Per-tenant fairness, bounded retry/queue budget and overload protection | Unlimited retry and global FIFO | Synthetic load/burst/429/retry amplification tests |
| S8-ADR-07 | Independently qualified incident responses and no recovery privilege bypass | Temporary general superuser as incident shortcut | Recovery operator proof + security review; blocked for real recovery |
| S8-ADR-08 | Synthetic-first secure changes and signed gate before real data/provider processing | Feature flag to enable live files without rights | Real rights, vendor/provider and QA security approval |

These do not supersede Stage7 ADRs. They are **candidate operational ADRs**, not approvals of technology brands or business rules. Each contains rollback/reopen criteria in `adrs/`.
