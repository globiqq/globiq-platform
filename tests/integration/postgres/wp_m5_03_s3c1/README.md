# WP-M5-03 S3c-1 — the COMPLETED receiving function on disposable PostgreSQL (CI)

**Status: AUTHORED, NOT EXECUTED.** This suite was not run where it was written. Every product runner exits 2 (`BLOCKED_ENV`) outside hosted CI (`infra/postgresql/wp_m2_01.py`, `verify_environment`), and that gate is not bypassed. **No PostgreSQL result is claimed until the CI job `product-extraction-receive-completed-m5-03-s3c1` runs on the final head.** A skipped or blocked job is not a pass.

## What it covers

`extraction_receive.receive(lease, result, *, producer)` stores one validated `COMPLETED` `extraction_result/1` result (the S3b validator). It writes the same rows, in the same order and through the same `accept_worker_extraction_result` audit operation, as `extraction_jobs.accept()`, so the 0008 and 0011 triggers and constraints are satisfied the same way and `reconcile()` verifies its evidence unchanged.

**Interim rule until S3c-2:** every `FAILED` message, `PARTIAL_RESULT` included, is rejected whole. Nothing is written: the attempt stays `REQUESTED`, the job stays `LEASED`, no audit record, receipt, candidate or evidence row exists. Storing a `FAILED` outcome needs a migration that replaces the 0011 `check_extraction_execution_evidence` trigger function. That migration is not authorized, and no part of it is built here.

The suite reuses the WP-M5-02 worker setup (roles, signed grants, leases, managed custody) by subclassing `WorkerCases`. The inherited tests are disabled; only the cases below run.

## Exit codes

* `0` every case passed and every mutant was killed.
* `1` a case or mutant check failed, or cleanup failed.
* `2` `BLOCKED_ENV`. Never a pass.

## Cases (`receive_cases.py`)

| Case | Observation |
| --- | --- |
| `test_receive_stores_what_accept_stores_and_reconcile_verifies_it` | IV-01 received on one job and accepted on another: equal `result_digest`, 12 stored rows with integer numerics, job `COMPLETED`, receipt audit by the service actor with no membership, one execution-evidence row with the job's generation, `reconcile()` returns `COMPLETED` for both |
| `test_neg_replay_duplicate_and_conflicting_delivery_have_no_second_effect` | same delivery again, and `accept()` of the same content: no second effect. Different content, a wrong owner, a wrong generation and a foreign job id: rejected, state unchanged |
| `test_neg_failed_and_partial_result_are_rejected_whole` | a validated `PARTIAL_RESULT`, forged `FAILED` results, a raw message, `None` and a string: `InvalidResult`, attempt `REQUESTED`, no receipt; the lease is untouched, so the valid result is then stored |
| `test_neg_identity_in_the_body_and_unlisted_producers` | `producer` and tenant keys in the body are rejected by the validator; eight unlisted producer arguments are `Denied`, with no write |
| `test_neg_unknown_pipeline_and_non_synthetic_environment` | unknown `pipeline_version` rejected; `SYNTHETIC_ORG_BOOTSTRAP=False` is `Denied` |
| `test_neg_echo_mismatch_and_bad_digest` | every echo key mismatched, an upper-case, short and newline-suffixed digest: rejected, no write |
| `test_neg_unstorable_numbers_evidence_and_forged_results` | fractional, negative, signed, padded, exponent, over-bound and non-string numerics; the two other evidence reasons; forged `ValidatedResult` values (strings or floats for integers, 11 or 13 candidates, dict candidates): rejected, no write |
| `test_neg_the_mock_source_copy_check_still_guards_a_valid_looking_result` | a result that validates but differs from the verified source: `mock_extractor.InvalidResult`, no write |
| `test_neg_revoked_authority_writes_nothing` | human `SUBMIT` revoked, worker `STORE` revoked: `Denied`, no write |
| `test_neg_another_organizations_job_is_denied` | a lease for another tenant's job: `Denied`; both jobs unchanged |
| `test_neg_stale_generation_expired_lease_and_quarantined_job` | an expired lease, a superseded generation, a wrong owner and a quarantined job: `IntentConflict`, no write |
| `test_neg_custody_check_failing_writes_nothing` | missing custody file and a byte-identical replacement: `CustodyUnavailable`, nothing written, job not quarantined by this function |
| `test_neg_storage_failure_rolls_back_fully_and_names_the_constraint` | an insert blocked on each of the audit, receipt and evidence tables: `IntegrityError` naming `worker_test_failure`, and the full state unchanged; the same result is then stored |
| `test_neg_accept_then_receive_is_a_replay_and_different_content_conflicts` | `accept()` first, then the same content received: no-op; different content: `IntentConflict`, state unchanged |
| `test_two_connections_deliver_the_same_result_and_one_effect_is_stored` | two connections deliver the same result concurrently (different backend PIDs): 12 candidates, 2 intents, 2 audits, 1 evidence row |
| `test_producer_pins_and_no_ingress_route` | `PRODUCER` and `ALLOWED_PRODUCERS` equal the values in `extraction_models` and `mock_extractor`; no worker-ingress route resolves |

Each rejection asserts the exact exception class (the 0008 and 0011 triggers share SQLSTATEs) and compares the attempt, job, candidates, audit records, receipts and evidence rows before and after.

## Mutants

Source-text patches of `extraction_receive.py`, applied in memory (exact, unique anchor). A mutant is killed only if its named test fails by assertion; an error does not count. Mutant `fences_removed` removes both fences (killed by the stale-lease case). Not mutated, and why: the second requalification before the write (a race between two statements that no single-session test can place); the pipeline equality with the attempt record (pinned by the database constraint `extract_attempt_profile`); the attempt-state gate (a `LEASED` job with a non-`REQUESTED` attempt needs a privileged bypass); the CI-synthetic flag (`service.principal()` enforces the same flag).
