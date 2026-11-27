# Backend CI and verification design — proposed, not installed

Existing repo has `.github/workflows/docs-integrity.yml` with doc integrity checks; **does not prove app CI**, and GitHub branch protections/status checks must be checked for actual enforcement.

## Proposed separate gated workflows
- **docs-source-integrity**: preserve existing checks and verify Backend source/status index changes; do not rewrite historical ZIPs to satisfy CI.
- **backend-static**: lint/format/type checks after framework choice; secret, dependency/license vulnerability checks; no raw fixture leaks.
- **backend-contract**: validate Stage6 schemas/fixtures and safe DTO allowlist; detect backward incompatible API changes.
- **backend-unit**: domain state transitions, maker-checker, authorization ports, comparison rule deterministic synthetic oracles.
- **backend-postgres-integration**: genuine candidate PostgreSQL with disposable DB; tenant/BOLA/membership/concurrency/migrations, transactional audit & effective revocation. No SQLite-only pass counted as integration.
- **backend-security-negative**: P0 denial paths for tenant/version/hold/rights/self-review and resource IDs, AI invalid payload, upload abuse.
- **backend-worker-storage**: offline/sandbox dispatch, idempotency, crash/unknown, private source/revocation/digest. No unapproved external egress.
- **backend-recovery-staging**: manual/staged drill of DB/object/audit/hold/job restore, not a PR green requirement until environment exists; remains release gate.
- **backend-release-evidence**: stage-wide product P0 matrix, explicit FAIL/BLOCKED, signed approval, no 'reference only = product pass'.

## Requirements for implementing CI
Before making a CI job required, ensure it runs on pull requests with least-privileged token and pinned actions/dependencies, and that GitHub settings truly enforce it. Missing required check is `BLOCKED_ENV`, not `PASS`. No skipping P0 to merge a feature. Suites need realistic synthetic fixtures, stable deterministic oracles, test DB and logs with source SHA.

## Proposed P0 security oracle classes
Tenant BOLA and ID guessing; AdminGrant vs operating role; maker-checker by physical person and provenance; revoked membership at effect-time; UNKNOWN source rights and hold denies; exact version/scope and stale links; idempotency key reuse; audit commit failure; private document and Viewer redaction; AI cannot approve; synthetic catalog provenance/label and browse-only; versioned deterministic comparison.
