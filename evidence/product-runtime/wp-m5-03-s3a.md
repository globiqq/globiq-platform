# WP-M5-03 S3a — PARTIAL_RESULT attempt pair (migration 0017)

**Status: DRAFT. NOT RUN in hosted CI.** No hosted result exists for this change. Nothing here is a verification, an approval or a risk acceptance. The Founder / Backend Lead records any of those in a dated PR comment and the ledger (FLV-3, FLV-4). Run links, case results and mutant results are **NOT RUN** until a hosted run on the final head exists and is read.

Baseline: `origin/main` at `c2ae6555dc7327580679d9dcd82f5cf378330dd7`. Branch: `feat/wp-m5-03-s3a-partial-result-migration`. Scope: the migration, its model constraint, a product suite and one CI job. No service, reader, oracle or contract file changed. No code path writes `PARTIAL_RESULT`.

## Change

Migration `0017_extraction_partial_result` (depends on `0016_finding`) drops and recreates `extract_attempt_lifecycle` in one transaction with the same name and adds one `FAILED` pair, `source_state=VERIFIED` with `failure_code=PARTIAL_RESULT`. The existing branches and the two existing pairs are unchanged. The new pair is a separate `OR` term, so the existing `INVALID_RESULT` term was not rewritten into an `IN` list.

Reversal guard: the last operation, so it runs first on reverse. It locks `identity_extractionattempt` and raises `RuntimeError("Partial extraction results exist; reversal refused")` only if a `PARTIAL_RESULT` row exists. It does not refuse on every populated table because the table predates the migration and the old constraint accepts every existing row, and because the product runners reverse past 0017 with populated attempts.

## Constraint, rendered from the migration conditions (SQLite rendering of the Django condition; the PostgreSQL definition is captured by the CI run)

Before (0008 and model at `c2ae655`), FAILED branch:

```text
"result_digest" = '' AND "result_grant" IS NOT NULL AND "revision" = 2 AND "state" = 'FAILED' AND (
  ("failure_code" = 'SOURCE_UNAVAILABLE' AND "source_state" = 'UNAVAILABLE')
  OR ("failure_code" = 'INVALID_RESULT' AND "source_state" = 'VERIFIED'))
```

After, FAILED branch (the added term is the last line):

```text
... AND "state" = 'FAILED' AND (
  ("failure_code" = 'SOURCE_UNAVAILABLE' AND "source_state" = 'UNAVAILABLE')
  OR ("failure_code" = 'INVALID_RESULT' AND "source_state" = 'VERIFIED')
  OR ("failure_code" = 'PARTIAL_RESULT' AND "source_state" = 'VERIFIED'))
```

The REQUESTED and COMPLETED branches render identically before and after.

## Cases (CI only, NOT RUN)

`tests/integration/postgres/wp_m5_03_s3a/constraint_cases.py`, eight cases, listed in that directory's README. Each constraint case is an UPDATE from a real REQUESTED attempt or an INSERT of a REQUESTED copy, runs in a rolled-back savepoint, and asserts the constraint name reported by PostgreSQL, so the 0008 transition trigger cannot make a negative case pass for the wrong reason.

| Case | Hosted result |
| --- | --- |
| `test_new_pair_accepted` | NOT RUN |
| `test_partial_result_rejected_in_every_other_combination` | NOT RUN |
| `test_requested_row_with_partial_result_rejected` | NOT RUN |
| `test_old_pairs_behave_as_before` | NOT RUN |
| `test_exhaustive_sweep_matches_independent_oracles` | NOT RUN |
| `test_constraint_name_and_definition` | NOT RUN |
| `test_reverse_without_partial_row_restores_old_constraint` | NOT RUN |
| `test_reverse_refused_with_partial_row_and_schema_unchanged` | NOT RUN |
| Runner: `makemigrations --check`, committed reversal and reapplication on populated history, committed refusal with a `PARTIAL_RESULT` row | NOT RUN |

## Mutants (CI only, NOT RUN)

A control trial with no patch must pass first (NOT RUN).

| Mutant | Killed by | Hosted result |
| --- | --- | --- |
| `guard_removed` | reverse refused case | NOT RUN |
| `guard_runs_last_on_reverse` | reverse refused case | NOT RUN |
| `guard_never_raises` | reverse refused case | NOT RUN |
| `guard_message_changed` | reverse refused case | NOT RUN |
| `guard_checks_wrong_code` | reverse refused case | NOT RUN |
| `guard_refuses_every_populated_table` | reverse without PARTIAL_RESULT case | NOT RUN |
| `new_pair_dropped` | new pair case, definition case | NOT RUN |
| `new_pair_accepts_any_source_state` | every-other-combination case | NOT RUN |
| `existing_invalid_result_pair_dropped` | old pairs case | NOT RUN |
| `existing_source_unavailable_pair_widened` | old pairs case | NOT RUN |
| `failed_branch_allows_a_result_digest` | every-other-combination case | NOT RUN |
| `new_constraint_renamed` | definition case | NOT RUN |
| `old_constraint_not_removed` | forward migration fails | NOT RUN |

**Properties no source-text mutant reaches.** The model `Meta.constraints` entry (re-executing the model module re-registers models); coverage is `makemigrations --check` against the unpatched migration. The `LOCK TABLE` statement and the migration's `atomic` setting (a single-session test cannot observe lock mode or a missing transaction boundary); not covered by any case. Constraint evaluation itself; covered by the raw-SQL cases, which are tests, not mutants.

## Local results (this machine, Windows, CPython 3.13.2; no Docker, no PostgreSQL)

| Check | Result |
| --- | --- |
| `manage.py check` (pinned Django 5.2.19, DRF 3.18.3, asgiref, sqlparse, typing-extensions installed from `requirements.lock` with `--require-hashes`; no psycopg; dummy database engine) | no issues |
| `manage.py makemigrations --check --dry-run` (same environment) | no changes detected; with 0017 removed it reports the constraint as a pending change, so the check does detect drift |
| SQLite rendering of the old and new conditions against the two test oracles, 2304 rows each | 0 mismatches (a local sanity check of the oracles, not PostgreSQL evidence) |
| `python -m unittest discover -s scripts/docs_integrity/tests` | 29 tests OK |
| Six docs-integrity scripts | all OK |
| `tests/harness/run.py` | exit 0, reference checks only: 24 PASS, 1 SKIP (symlink test, BLOCKED_ENV on this account), product NOT_RUN |
| New product suite | **BLOCKED_ENV**: the CI gate refuses a local run; not attempted |

## Runners that cross 0017 (CI only, NOT RUN)

Reverse past 0017 on populated history (`migrate identity <earlier>`), so the guard and the restored constraint are exercised: `wp_m2_02`, `wp_m2_03`, `wp_m2_05`, `wp_m2_06`, `wp_m3_01`, `wp_m3_02`, `wp_m3_03`, `wp_m3_04`, `wp_m3_05`, `wp_m3_06`, `wp_m3_07` (with `o22/run_o22.py` and `o22/s2/run_b3.py`), `wp_m3_08`, `wp_m3_09`, `wp_m3_11`, `wp_m5_01`, `wp_m5_02` (and `wp_m5_04`, which imports the `wp_m5_02` runner). They pass only if the guard does not refuse when no `PARTIAL_RESULT` row exists. Every suite that migrates to head applies 0017 forward and is affected in that sense.

## Not run, not proven

Any writer of `PARTIAL_RESULT`, the receiving function, the validator, the worker paths, any producer, provider, real data, production. Residual risks and the risk acceptance are for the Founder to record; none is recorded here.
