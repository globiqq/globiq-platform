# WP-M5-03 S3a — the PARTIAL_RESULT attempt pair on disposable PostgreSQL (CI)

**Status: AUTHORED, NOT EXECUTED.** This suite was not run where it was written. Every product runner exits 2 (`BLOCKED_ENV`) outside hosted CI (`infra/postgresql/wp_m2_01.py`, `verify_environment`), and that gate is not bypassed. **No PostgreSQL result is claimed until the CI job `product-extraction-partial-result-m5-03-s3a` runs on the final head.** A skipped or blocked job is not a pass.

## What it covers

Migration `0017_extraction_partial_result`: the lifecycle constraint `extract_attempt_lifecycle` is dropped and recreated in one transaction with a third `FAILED` pair, `source_state=VERIFIED` with `failure_code=PARTIAL_RESULT`. The two existing pairs and the other branches are unchanged. A reversal guard refuses only when a `PARTIAL_RESULT` row exists. No code path writes the new pair, so the suite exercises the database only.

## Exit codes

* `0` every case passed, the control passed and every mutant was killed.
* `1` a case or mutant check failed, or cleanup failed.
* `2` `BLOCKED_ENV`. Never a pass.

## How a case reaches the constraint

The 0008 trigger `enforce_extraction_attempt_transition` rejects a terminal `INSERT` and any `UPDATE` that does not start from `REQUESTED`, with SQLSTATE `23514`. A test that inserted a terminal row and expected `IntegrityError` would therefore pass with no constraint at all. So:

* a case is an `UPDATE` from a real `REQUESTED` attempt (prepared through the extraction request path), or an `INSERT` of a `REQUESTED` copy;
* every expected rejection asserts the constraint name PostgreSQL reports (`extract_attempt_lifecycle`); the trigger error carries none;
* every case runs in a rolled-back savepoint, so a terminal row, which can never be updated again, never persists.

## Cases (`constraint_cases.py`)

| Case | Observation |
| --- | --- |
| `test_new_pair_accepted` | `FAILED`, revision 2, `VERIFIED`, `PARTIAL_RESULT`, result grant, empty digest is accepted and reads back unchanged |
| `test_partial_result_rejected_in_every_other_combination` | wrong source state (`UNAVAILABLE`, `UNCHECKED`), a result digest, no result grant, revision 1 or 3, `COMPLETED`, lower case or padded code, `UNSUPPORTED_INPUT`, `PRODUCER_FAILURE`: all rejected by the named constraint |
| `test_requested_row_with_partial_result_rejected` | a `REQUESTED` insert control is accepted; the same row with `PARTIAL_RESULT` is rejected |
| `test_old_pairs_behave_as_before` | the three old accepted shapes still accepted; cross pairs and malformed shapes still rejected |
| `test_exhaustive_sweep_matches_independent_oracles` | 336 updates and 72 inserts over the product of state, revision, source state, code, grant and digest, compared with two independent Python rules (the 0016 rule and the 0017 rule). Rows without `PARTIAL_RESULT` must keep the 0016 verdict exactly |
| `test_constraint_name_and_definition` | one constraint under the original name; its `pg_get_constraintdef` equals the definition captured after migrating; `PARTIAL_RESULT` appears once in it and not at 0016 |
| `test_reverse_without_partial_row_restores_old_constraint` | on populated history, reversal succeeds, the definition equals the one captured at 0016, history is unchanged, `PARTIAL_RESULT` is rejected again, an old pair is still accepted, reapplication restores the new definition |
| `test_reverse_refused_with_partial_row_and_schema_unchanged` | with a `PARTIAL_RESULT` row, reversal raises `RuntimeError("Partial extraction results exist; reversal refused")` (exact text), the definition, the rows and the applied-migration record are unchanged |

The runner also checks `makemigrations --check`, captures both definitions from the real database, runs a committed reversal and reapplication on populated history, runs the mutants, and last commits a `PARTIAL_RESULT` row and shows the committed reversal refused.

## Mutants

Each mutant patches the migration source text (exact, unique anchor), loads it under the migration's module name, reverses the real 0017 and applies the mutated one, runs all cases, and rolls everything back. A control trial with no patch must pass first. A mutant is killed only if the case named for it fails. A source patch cannot reach everything:

* **Not mutable here, covered by other means.** The model `Meta.constraints` entry: re-executing the model module would re-register models, and the property is that model and migration agree, which `makemigrations --check` against the unpatched migration covers. The `LOCK TABLE` statement and `atomic` on the migration: a single-session test cannot observe lock mode or a missing transaction boundary. Constraint evaluation itself: covered by the raw SQL cases above, not by a source patch.
