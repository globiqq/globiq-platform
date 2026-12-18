# N-2: Migration reversibility

**PROPOSED, pending Founder signature.** Prepared 2026-12-18 on `main` at `016e573`.

## Question
What is the rule for reversing Backend migrations?

## Corrected facts (these replace the earlier onboarding statement that migrations were simply irreversible)
- **[Verified]** Migrations 0003 to 0016 (14 files) each end with `RunPython(noop, guard)`. The guard (`refuse_populated_reversal`, or `protect_history` in 0014 to 0016) locks the tables and **raises `RuntimeError` if any row exists**. Examples: `0004_trade_case.py:6-12,64`, `0014_version_scope_link.py:7-12,66`, `0016_finding.py:9-14`.
- **[Verified]** `RunSQL` appears 13 times in 0004 to 0015. Only one has a `reverse_sql` (`0014`, `RunSQL.noop`). Triggers for append-only history are in 0008, 0010, 0011, 0013 and 0015.
- **[Verified]** 15 `run.py` files under `tests/integration/postgres/` contain the word `reversal`, from `wp_m2_03/run.py` to `wp_m5_02/run.py` (e.g. `wp_m3_01/run.py`). Method: `git grep -li reversal origin/main -- 'tests/integration/postgres/*/run.py'`, 2026-12-18; it counts files that use the word, not tests that assert the refusal. Whether each asserts the refusal, and whether it passes, was not checked and needs a CI result **[Unknown]**.
- **[Inferred]** In Django a `RunSQL` without `reverse_sql` is irreversible. So reversal of those migrations is refused when populated, and is expected to fail with `IrreversibleError` when empty. This was not run.
- **[Verified]** No document states a rule. The Plan strategy says "do not assume irreversible business history can be [reverted]" (`01_IMPLEMENTATION_STRATEGY.md:99`); the WP-M2-01 packet asks to "test reversible candidate migrations".

## Options
- **A. Forward-only after the first row:** document what exists. Reversal is refused once data exists; empty-database reversal is not guaranteed. Lowest cost.
- **B. Reversible when empty:** add `reverse_sql` to the 12 operations that lack it, keep the guard. Security-sensitive migrations and evidence suites change (FLV-7).
- **C. Expand/contract only:** no destructive reversal; recovery is a restore plus a forward fix. Needs the restore capability planned for M6, which does not exist yet.

## Recommendation
A now, C as the long-term rule, B not worth the churn. Every new migration must either give `reverse_sql` or carry a populated-reversal guard, and a docs-integrity check could enforce that later (design only, not built).

Founder signature: ____________________  Date: ____________
