# 03 — Logical Operations Register & Ownership

Machine-readable registry: `registers/STAGE6_OPERATIONS.csv` — 41 distinct semantic operation candidates. 16 seams covered via `registers/STAGE6_SEAM_CONTRACTS.csv`.

## How to read the register
- `owner` is the single authoritative module from Stage5. Backend owns protected decision state regardless of FE/AI route.
- `initiator` is a role/producer hypothesis checked at effect time, not proof of identity or data-processing rights.
- `kind` distinguishes COMMAND/QUERY/PROPOSAL/DECISION/DERIVATION/FACT.
- `gate_or_status` distinguishes accepted D1 policy from open founder/right-owner gates.
- `priority=P0` means a critical design/test candidate for first synthetic golden path; not a promise to ship all listed commands in initial sprint.

## Representative contract card
`O22 ConfirmVersionScopeLink`:
- **Owner:** BE-M07. **Initiator:** ACTIVE `Reviewer`, independent of both exact versions' qualified Maker sets.
- **Request:** invoice DocumentVersion ID; packing-list DocumentVersion ID; exact shipment/lot/line scope; line mapping; evidence refs; expected review/provenance/hold revisions; idempotency key.
- **Eligibility:** same permitted org; qualified rights; field reviews cover required scope; no source/derived restrictions; no hold; compatible scope, not same PO/Case only.
- **Success:** immutable link confirmation decision with supporting reviews/actor identity and required audit, not `MATCHED`.
- **Failure:** `REVIEW_REQUIRED`, `PROVENANCE_UNQUALIFIED`, `QUALIFICATION_HELD`, `VERSION_CONFLICT`, `SOURCE_NOT_PERMITTED`, or safely obscured unauthorized reference.
- **Consistency:** check current revisions at commit; one link command's audit and protected state consistent; retry same intent idempotently.
- **Next stage:** physical DB & transport choices Stage 7/11.

## Contract card completeness rule
For all 41 operations the register has owner, initiator, meaning, resource, success, security guard, failure family, priority and seam trace. `docs/04`–`docs/13` enrich important operations with typed payloads, auth, failure, retries, ordering, idempotency, versions and disclosure. Some operations are **blocked** pending business authority, not guaranteed actionable endpoints.
