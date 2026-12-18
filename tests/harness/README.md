# Backend test and contract harness (WP-M0-03)

This harness gives the Backend one repeatable way to run tests and report their status honestly, before any Backend product exists. It does not depend on a framework: it uses the standard-library `unittest` plus one pinned validator (`jsonschema`). The framework is chosen in M1, and that work plugs its product suite in here.

## Run it

```sh
python3 -m venv .venv
.venv/bin/pip install --require-hashes --no-deps --only-binary :all: -r tests/harness/requirements.lock
.venv/bin/python tests/harness/run.py            # add --json report.json or --verbose
```

On Windows, use `.venv\Scripts\python`. CI runs the same commands in the [`backend-harness`](../../.github/workflows/backend-harness.yml) workflow.

Inputs are read from the **Git index**, not the working tree, as with the docs-integrity checks. Run `git add` on changed inputs before running the harness.

| Exit | Meaning |
| --- | --- |
| `0` | Every executed suite passed, with no convention violation. The overall label is `REFERENCE_CHECKS_PASSED; PRODUCT_NOT_RUN`. |
| `1` | `FAILED`: a test failed, errored or unexpectedly passed, or a convention rule was broken. |
| `2` | `BLOCKED_ENV`: a dependency is missing, so a suite could not run. This is never reported as a pass. |

## Suites

| Suite | Evidence class | What it checks |
| --- | --- | --- |
| `harness-selftest` | `EXECUTED_REFERENCE_ONLY` | [`test_harness.py`](test_harness.py) runs deliberately bad tests and checks that the reporter rejects each one. It uses the standard library only, so it runs even when the dependencies are missing. |
| `contract` | `EXECUTED_REFERENCE_ONLY` | [`test_contracts.py`](test_contracts.py) checks the 13 Stage 6 candidate schemas against their qualified synthetic examples, using the Draft 2020-12 validator.<br>It also covers: P0 negatives for Viewer redaction, AI cannot approve, and synthetic catalog provenance; the fixture manifest; the Stage 11 copy; and the Stage 11 OpenAPI draft invariants.<br>One strict XFAIL documents that a schema cannot prove authority. |
| `fixtures` | `EXECUTED_REFERENCE_ONLY` | [`test_fixtures.py`](test_fixtures.py) checks the WP-M0-04 [synthetic Invoice / Packing List fixtures](../fixtures/synthetic/invoice_pl/README.md): the inventory and its digests, the family and version, the 12 fields and their value states, and that no evidence locator is invented.<br>It also checks that each expected extraction matches the Stage 6 schema, and that the test-only demo-rule oracle ([`oracles.py`](oracles.py)) reproduces the expected `comparison_detail`.<br>Its P0 negatives cover: fictional parties, no verification claims, reliance always `UNKNOWN`, no `OPEN` outcome, supersession changing freshness only, and the catalog source staying NOT_QUALIFIED. |
| `environment` | `EXECUTED_REFERENCE_ONLY` | [`test_environment.py`](test_environment.py) checks the WP-M0-05 [dev environment](../../infra/local/README.md) rules without any database. It uses the standard library only, with fake process runners and throwaway Git repositories.<br>It checks that the synthetic config rejects permissive tenant access, egress, secret-like keys and values, production markers and remote hosts. It also checks the test-DB plan, name guards and password stripping, that missing tools give BLOCKED_ENV, and that a database is still dropped after a failure. Teardown must refuse tracked, outside and symlinked paths. |
| `extraction-scorer` | `EXECUTED_REFERENCE_ONLY` | [`test_extraction_scorer.py`](test_extraction_scorer.py) checks the WP-M5-03 S2 [offline scorer](../ai-evals/extraction-scorer-v1.md) (`extraction_scorer_v1.py`). It feeds wrong, partial, reordered and malformed answers and requires the exact counts to move, that rejected answers stay out of every field metric, that zero denominators are `NOT_SCORABLE`, and that the committed [worked report](../ai-evals/extraction-scorer-v1.worked-report.txt) equals the scorer's output byte for byte. Labels are `NOT_INDEPENDENT`; the worked numbers are tautological and say nothing about extraction quality. No threshold exists. |
| `product` | `DESIGNED_NOT_RUN` | [`product_status.py`](product_status.py) reports the 103 planned product tests from `TEST_TO_WORK_PACKAGE.csv` as **NOT_RUN**. The runner is `NOT_IMPLEMENTED` until M1 or M2. If the register ever claims an execution, the harness fails. |

**A green run is not a product pass.** The contract suite checks candidate, non-frozen contracts statically. It proves nothing about authority, tenant isolation, rights, authenticity or a running API.

## Status vocabulary

The vocabulary comes from the plan's quality gates (`07_QUALITY_GATES_DOR_DOD.md`).

- **Per test:** `PASS`, `FAIL`, `ERROR`, `SKIP`, `XFAIL` (expected failure), `XPASS` (an expected failure that passed, which counts as a failure).
- **Per suite:** `EXECUTED_REFERENCE_ONLY`, `FAILED`, `BLOCKED_ENV`, `NOT_RUN`.
- Reserved for later work: `EXECUTED_PRODUCT`, `BLOCKED_POLICY`, `WAIVED_WITH_AUTHORITY`.

## Negative-test convention

[`reporting.py`](reporting.py) enforces these rules, and `run.py` fails the run if any is broken:

1. Name negative tests `test_neg_<oracle>`, and classify each one with `@p0` or `@p1`.
2. Skip only with `skip(code, why)`, where `code` is `BLOCKED_ENV`, `BLOCKED_POLICY` or `NOT_RUN`. A bare `unittest.skip` is a violation.
3. A `@p0` test may not be skipped or marked XFAIL unless `@waived("L-NNN")` names an existing `WAIVED_WITH_AUTHORITY` event in the [approval ledger](../../docs/10-backend-implementation/source-of-truth/APPROVAL_LEDGER.md).
4. Expected failures use `xfail(reason)`. They are strict: an unexpected pass fails the run.
5. Do not use `subTest`. Generate one test per case, so that each result is reported.
6. A suite that runs no tests fails.
7. Each mutation negative first checks that its unmutated example validates. Without that positive control, a negative could pass for the wrong reason.

## Fixtures and dependencies

- **Fixtures.** [`FIXTURES.csv`](FIXTURES.csv) is the GQ-02 fixture manifest. It lists the 13 synthetic examples and their SHA-256 values, qualified for WP-M0-03 contract tests only under ledger event L-015. Mutations are generated in code. If a digest changes, the harness fails until the fixture is re-qualified. Never add real, derived or customer data.
- **Dependencies.** [`requirements.lock`](requirements.lock) pins exact versions and wheel hashes, approved under L-014. Changing either is a dependency change and needs owner review.

## When the Backend exists (M1/M2+)

These are not implemented yet. The [execution record](../../docs/10-backend-implementation/source-of-truth/WP-M0-03_EXECUTION_RECORD.md) records them as `DESIGNED_NOT_RUN`:
- product unit, integration and P0 security-negative suites;
- PostgreSQL integration (WP-M2-01);
- lint, format and type checks; coverage;
- OpenAPI conformance;
- backward-compatibility diffs, once a contract is frozen.

M1 adds its runner through the `product` slot in `product_status.py`, and must keep these status rules.
