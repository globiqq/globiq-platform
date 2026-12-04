# PostgreSQL migration evidence

The affected migration is `0013_scope_review`, after `0012_field_review`. The proof exercises the current migration graph through `0015_comparison_run` and checks drift, required composite foreign keys, runtime privileges, empty reverse/reapply and populated-history refusal. The runner compares historical state snapshots on both reversal paths. Execution status is recorded in [CI execution](06_CI_EXECUTION_RESULTS.md).
