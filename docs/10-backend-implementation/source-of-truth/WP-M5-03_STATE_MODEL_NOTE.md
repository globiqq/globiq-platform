# WP-M5-03 S1 — State-model note for a partial extraction

**Status: PROPOSED. A planning note, not a record of acceptance.** It grants no authority, changes no Work Package status and adds no ledger event. It does not change code, constraints or migrations. Slice S1 of WP-M5-03 is contract text and a reference oracle only. The contract is [extraction_result/1](../../../packages/contracts/extraction_result/README.md), PROPOSED and NOT FROZEN until the AI owner agrees in writing.

## 1. Decision recorded for this slice

The Founder chose **option A**: a partial extraction is **not stored as a result.** A producer sends a complete result or an explicit error, and never a partial. The AI side keeps its partial output. The intended Backend failure code is `PARTIAL_RESULT`, PROPOSED / OPEN.

The Backend cannot store that code today (section 2). Until S3 does the work in section 4, **the mapping of a partial to an attempt state is UNSPECIFIED.** `INVALID_RESULT` is not used for it.

## 2. Evidence: why a new code needs a migration

| What | Where | Finding |
|---|---|---|
| The column | `ExtractionAttempt.failure_code = CharField(max_length=24)` ([extraction_models.py:73](../../../apps/api/src/globiq/capabilities/trade_execution/documents/extraction_models.py#L73)) | `PARTIAL_RESULT` is 14 characters, so the column width is not the obstacle. |
| The closed set of codes | CheckConstraint `extract_attempt_lifecycle` ([extraction_models.py:92](../../../apps/api/src/globiq/capabilities/trade_execution/documents/extraction_models.py#L92)) | A `FAILED` attempt must be `source_state=UNAVAILABLE` with `SOURCE_UNAVAILABLE`, or `source_state=VERIFIED` with `INVALID_RESULT`. No other pair is allowed. |
| The constraint in the database | [0008_document_extraction.py:110](../../../apps/api/src/globiq/platform/identity/migrations/0008_document_extraction.py#L110) | The same constraint is created by migration 0008. |
| The only writers | [extraction_jobs.py:311-313](../../../apps/api/src/globiq/capabilities/trade_execution/documents/extraction_jobs.py#L311) | Maps a custody failure to `SOURCE_UNAVAILABLE` and a bad mock result to `INVALID_RESULT`. |

A third code therefore means dropping and recreating `extract_attempt_lifecycle` in a new migration. That is FLV-7 territory (migrations and the worker command path). It is outside S1, which adds no migration and touches nothing under `apps/api`.

## 3. Options considered and what each touches

Option A was chosen. The others are kept so the choice stays visible. [Verified] for the cited constraints and consumers; migration size is [Inferred].

| | **A (chosen)**: not stored; attempt ends `FAILED` with a new code | B: `COMPLETED` with per-field `UNAVAILABLE` | C: new terminal state `PARTIAL` |
|---|---|---|---|
| Meaning | Delivered fields are not stored. The AI side keeps them | A failure is hidden inside a `COMPLETED` attempt | Keeps delivered fields |
| Constraints touched | `extract_attempt_lifecycle` | `extract_candidate_values`, `extract_candidate_contract` | `extract_attempt_lifecycle` and the job state shape |
| Consumers affected | none (see section 5) | candidate read, review, comparison would all see `COMPLETED` with holes | none: they filter on `COMPLETED`, so a `PARTIAL` attempt stays invisible |
| Migration | yes (section 4) | yes | yes |
| Information loss | high, accepted | none, but misleading | none |

## 4. Consequences for S3 (nothing here is implemented in S1)

So the work is not forgotten, S3 would have to do all of the following, under its own Founder GO and the FLV-7 evidence:

1. **Migration.** A new numbered migration in `platform/identity/migrations/` that drops and recreates `extract_attempt_lifecycle`, with a populated-reversal guard like the existing ones, and a decision on `RunSQL` reversibility (see [ENGINEERING_CONVENTIONS.md](ENGINEERING_CONVENTIONS.md) section 8).
2. **The constraint pair.** Decide the `source_state` that goes with `PARTIAL_RESULT`, and amend the model constraint to match the migration.
3. **Worker mapping.** Decide how producer errors map to Backend states. The mapping of `PARTIAL_RESULT`, `UNSUPPORTED_INPUT` and `PRODUCER_FAILURE` is UNSPECIFIED today. The execute path at [extraction_jobs.py:311-313](../../../apps/api/src/globiq/capabilities/trade_execution/documents/extraction_jobs.py#L311) knows only the two existing codes.
4. **Related constraints that the contract's evidence rule would also touch.** `extract_candidate_contract` ([extraction_models.py:114](../../../apps/api/src/globiq/capabilities/trade_execution/documents/extraction_models.py#L114)) fixes evidence to one reason constant. A closed list of reasons needs that relaxed.
5. **Value type.** The contract carries decimals as strings, while review checks `type(...) is int` and fixed quantities. Either the projection keeps the Backend's integer form or those consumers change. Founder decision.
6. **Canonical digest.** `result_payload` hashes without sorting keys ([extraction.py:211-214](../../../apps/api/src/globiq/capabilities/trade_execution/documents/extraction.py#L211)). The canonical form is Q-B7.
7. **Tests.** Product-suite cases (real PostgreSQL, hosted CI only) for: a partial rejected with no candidate rows; `PARTIAL_RESULT` stored and never `COMPLETED`; replay with the same digest has one effect; a different digest conflicts; a late result after a terminal state is rejected; version-echo mismatch; extra decision keys; re-qualification after every wait; audit rolling back with the result; review and comparison still ignoring non-`COMPLETED` attempts.
8. **Mutants.** Each anchored to exact source text, for example: the partial check removed, the version-echo comparison removed, the closed-key check removed, `PARTIAL_RESULT` mapped to `COMPLETED`, the replay re-qualification removed. Report which died, only after a hosted CI run.
9. **CI and evidence.** A new job in `backend-harness.yml` and an evidence file, per [ENGINEERING_CONVENTIONS.md](ENGINEERING_CONVENTIONS.md) section 9.
10. **A residual case.** An attempt that never receives a result stays `REQUESTED`, and its job is quarantined by the retry limit ([extraction_jobs.py:85-89](../../../apps/api/src/globiq/capabilities/trade_execution/documents/extraction_jobs.py#L85)). Write that down in S3.

## 5. What does not change in S1

Review, comparison and candidate reads filter on `attempt.state == "COMPLETED"` ([extraction.py:244](../../../apps/api/src/globiq/capabilities/trade_execution/documents/extraction.py#L244), [review.py:130](../../../apps/api/src/globiq/capabilities/trade_execution/documents/review.py#L130), [comparison/services.py:292](../../../apps/api/src/globiq/capabilities/trade_execution/comparison/services.py#L292)). A failed attempt stores no candidate rows, so those consumers see nothing from a partial. S1 changes none of them.

## 6. What this note does not show

It does not show that any producer behaves as the contract proposes, that the Backend accepts the message, or that any migration is safe. It records no test run beyond the reference checks of S1, which are `EXECUTED_REFERENCE_ONLY`. The AI owner's agreement and the S3 decisions remain OPEN. See the OPEN table in the contract README.
