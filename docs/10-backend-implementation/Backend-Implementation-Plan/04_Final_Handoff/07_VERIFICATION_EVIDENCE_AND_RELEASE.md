# Verification, quality gates and release evidence

## Source requirements
- Stage11: **103** planned backend runtime test candidates, mapped one-to-one in `../02_Work_Breakdown/registers/TEST_TO_WORK_PACKAGE.csv`, all `DESIGNED_NOT_RUN` on product.
- Stage12.3: **16** Quality Gates (`../03_Agents_Team_Quality/registers/QUALITY_GATE_REGISTER.csv`) and **24** governance test scenarios (`GOVERNANCE_TEST_CASES.csv`), all unrun.
- Stage9: reference/contract **72 PASS + 1 expected XFAIL**, **not** actual Globiq backend runtime acceptance.
- Trace of **41 logical operations**, **32 invariants**, **12 modules**, **16 seams**, **11 ADRs** exists in Stage12.2 registers; mapping counts are planning coverage, not code coverage.

## Verification staircase
1. **Static documents/contract QA** verifies schemas, source integrity and proposed DTO redaction; does not authenticate user or prove PostgreSQL.
2. **Unit** tests invariant and state logic with synthetic fixtures; cannot replace real tenant/effect-time transactional integration tests.
3. **Integration** tests actual PostgreSQL candidate migrations, tenant/BOLA, concurrent membership/review, audit commit integrity, effective revocation and idempotency.
4. **Worker/storage** tests durable jobs, remote timeouts, duplicate messages, source digests, private access, revoked credentials; unpermitted provider egress remains disabled.
5. **System** tests the full invoice/packing path and Viewer minimal disclosure under normal and negative conditions.
6. **Failure/recovery** drills verify DB+object+audit+hold+job consistency, not just backup-file existence.
7. **Release evidence** documents product runs, P0 negative paths and independent reviewer signatures; only qualified synthetic demo acceptance at M7.

## Blockers and strict test reporting
- No P0 protected write when required rights/hold/audit/maker-checker/tenant guards are unqualified.
- Missing running PostgreSQL, object store, broker or credentials are `BLOCKED_ENV`; do not mark product tests PASS via SQLite/mock.
- Running a test in CI is not enough if token permissions, branch protection and actual required-check enforcement are absent.
- A planned `GQ-03` or `GQ-04` test is not an enforced gate before its CI configuration is reviewed and observed.
- The separate `ACCEPTED_TASK` state cannot be used to infer Stage9/ADR acceptance or legal consent.

## Minimum evidence bundle per accepted Backend WP (after execution)
- Work Package ID, branch/commit SHA, source baseline SHA and rule/ADR status.
- Environment image/versions, fixture hashes and authorized synthetic data provenance.
- Exact executed commands, UTC timestamps, exit codes and PASS/FAIL/SKIP/XFAIL reports.
- Relevant product P0 negative outcomes, test coverage limitations and no-go risks.
- Reviewed diff, independent human reviewer and approval link, migration/rollback proof where applicable.
- Separate record for release decision and for any policy/legal rights changes.

## No green-by-relabeling
Never reclassify a failed P0 security case to P1 just to merge. Keep `FAIL`, `BLOCKED_POLICY`, `BLOCKED_ENV` visible and accountable until genuinely resolved. Do not mislabel agent/self-approval as independent review.
