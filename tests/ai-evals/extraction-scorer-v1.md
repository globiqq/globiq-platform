# Offline extraction scorer v1: metric definitions (WP-M5-03 S2)

**Status: `PROPOSED_NOT_AUTHORIZED / NOT_RUN`**, the same status as the [offline extraction protocol](README.md). This file defines what the reference scorer measures. It grants no authority, records no decision and changes no work-package status. It was written before the scorer code (see the commit order).

**Labels used:** `[Verified]` read in the repository at the cited path. `[Inferred]` follows from verified facts. `[Unknown]` not found or not decided.

## 0. What this scorer is, and is not

- It **measures and reports**. It does not gate. It defines **no threshold, target, SLO or acceptance level**. Every threshold is `OPEN` for the Founder and the AI owner. The report never prints a verdict word.
- **Tautology disclosure.** The expectations and the "predictions" used in the worked report come from the same hand-authored L-018 files: the prediction is a test-code projection of the expectation (`tests/harness/test_extraction_result.py`, `projected`). Every field score over an accepted message built from those inputs is therefore perfect by construction. A score from this data is **not evidence of extraction quality** and must not be presented as such. It only shows that the scorer can tell a right answer from a wrong one when it is fed wrong ones (see the scorer's own tests).
- All labels are `NOT_INDEPENDENT`: hand-authored, scope L-018 (IV-01, IV-02, PV-01), qualified for Backend test and interface use only. **No GQ-02 claim** is made for any other use. Evidence correctness is `NOT_SCORABLE` for these fixtures (no original PDF or image exists).
- It scores the **proposed** `extraction_result/1` message through the S1 reference oracle `tests/harness/extraction_result_v1.py`. The contract is `PROPOSED` and not frozen. If the contract changes, the scorer changes with it. [Verified: `tests/harness/extraction_result_v1.py` header]
- Out of scope: the real producer, transport, real documents, independent labels, thresholds, latency and cost, and `excel_reconciliation`.

## 1. Inputs

A **case** is: a fixture id, the Backend's own record for the attempt (`Expected`), the labels, and one candidate message.

- **Labels** come from the pinned L-018 expectation file for that fixture (`FIXTURE_INVENTORY.csv` row, SHA-256 checked by `extraction_interface_v1.load_pair`). Each label has `field_key`, `value_state`, `raw_value`, `normalized_value`, `uom`. A label whose `normalized_value` is an integer is written as its decimal string, exactly as the projection does. A float label is refused. [Verified: `tests/fixtures/synthetic/invoice_pl/*.expected_extraction.json` hold integers or strings]
- **Message** is the candidate `extraction_result/1` object, or any other value (a malformed submission is still a case).

## 2. Case gate (applied first)

Every case is run through `validate_message(expected, message)` of the S1 oracle. [Verified]

| Outcome | Meaning | Effect |
| --- | --- | --- |
| `ACCEPTED_COMPLETED` | valid message with `processing_status = COMPLETED` | the case enters the field metrics |
| `ACCEPTED_FAILED` | valid message with `processing_status = FAILED` | counted, **no fields to score**, reported as `NOT_SCORABLE` for field metrics |
| `REJECTED` | the oracle raised `InvalidResult` | counted as a rejection only. **Excluded from every field, evidence and forbidden-key metric.** It is never scored partially. |

A case whose `document_type` is outside `extraction_result/1` (today every family except `COMMERCIAL_INVOICE`) is `REJECTED` by the oracle and is reported as such. PV-01 falls here. This is a **contract finding left OPEN for the AI owner** (D-PL / BD-7), not a producer defect, and the scorer does not widen the family table. [Verified: `FAMILY_FIELDS` in `extraction_result_v1.py`]

## 3. Metrics

All counts are integers. A ratio is printed only as `numerator/denominator` plus a fixed 4-decimal value computed with integer arithmetic (round half up). **A zero denominator prints `NOT_SCORABLE`**, never `0` and never `1`.

### M1. Case counts
`submitted`, `accepted_completed`, `accepted_failed`, `rejected`, and `scored` (equals `accepted_completed`).

### M2. Version echo and conformance
Over **all submitted cases**:
- `version_echo_exact`: the message is an object whose `attempt_id`, `document_version_id` and `source_digest` equal the Backend's record. (Checked on the raw message, so it also counts rejected messages whose echo is right.)
- `contract_valid`: cases accepted by the oracle (`accepted_completed + accepted_failed`).

### M3. Per-field state and value (scored cases only)
The unit is one labelled field of one `ACCEPTED_COMPLETED` case. Predictions are matched to labels **by `field_key`**. An accepted message always has exactly the family's keys in order, so every label has exactly one prediction. A label with no prediction cannot occur after the gate; if it does, the scorer raises instead of guessing.

- `state_exact`: predicted `value_state` equals the label's. Denominator: all labelled fields in scored cases.
- **Value-state confusion**: counts of (label state, predicted state) over the six states `PRESENT`, `AMBIGUOUS`, `MISSING`, `NOT_APPLICABLE`, `UNREADABLE`, `UNAVAILABLE`, in that fixed order. Every cell is printed, including zeros. `UNREADABLE` is never merged into `MISSING` or `UNAVAILABLE`, and "missing" is never merged into "ambiguous".
- `value_normalized_exact`: among fields whose **label** state is `PRESENT`, the prediction is `PRESENT` and its `normalized_value` **and** `uom` are equal to the label's. Equality is exact string equality. **No** numeric coercion, case folding or whitespace trimming. A non-`PRESENT` prediction for a `PRESENT` label is incorrect. Denominator: label-`PRESENT` fields.
- `value_raw_exact`: the same, over `raw_value` and the prediction being `PRESENT`.
- Fields whose label state is not `PRESENT` count in state scoring only.
- **OPEN:** whether `"2500"` and `"2500.00"` are the same normalized value. The scorer treats them as different. The AI owner and the Founder decide the equality rule. [Unknown]

### M4. Evidence (scored cases only)
Over every candidate of every scored case:
- `evidence_status` counts and `evidence_reason` counts, as emitted.
- `locator_claims_emitted`: candidates whose evidence status is `AVAILABLE`, or that carry a `page`, `snippet` or other location key with a non-null value. After the gate this is always 0 by construction.
- `locator_claims_fabricated`: emitted locator claims for a fixture that has **no original** source (all L-018 fixtures; `source_file = NONE_NO_PDF_OR_IMAGE`).
- `locator_coverage`, `locator_correctness`: `NOT_SCORABLE` for L-018, because no label identifies a verifiable locator (the denominator is 0). Evidence correctness is not claimed.
- `fabrication` ratio: `locator_claims_fabricated` over `locator_claims_emitted`; `NOT_SCORABLE` when 0 were emitted.

### M5. Rejection counts per negative class
A **negative input case** carries a **declared class**. The scorer counts, per class: `submitted`, `rejected_as_expected`, `wrongly_accepted`. The class is declared by the case, never inferred from the oracle's error text. `wrongly_accepted` is the number that must be able to move. Classes (closed list, sorted when printed): `CLOSED_STATUS_OR_CODE`, `DECIMAL_FORMAT`, `ECHO_MISMATCH`, `FAMILY_OUTSIDE_V1`, `FORBIDDEN_KEY`, `INVENTED_LOCATOR`, `ORDER_DUPLICATE_OR_UNKNOWN_KEY`, `PARTIAL_PAYLOAD`, `STATE_OR_NULL_INCONSISTENCY`. The worked report generates its negatives in code by one-rule mutations of the IV-01 and IV-02 projections. Each class first checks that the unmutated message is accepted (positive control), and each negative breaks exactly one rule.

### M6. Forbidden keys
`forbidden_keys_in_accepted`: the number of keys, at any depth, matching the S1 oracle's `FORBIDDEN_KEY` pattern in **accepted** messages (`ACCEPTED_COMPLETED` and `ACCEPTED_FAILED`). It must be 0 by construction, because the oracle rejects such keys. It is a tripwire for a broken gate, not a quality measure. A message carrying such a key is counted in `rejected` and in class `FORBIDDEN_KEY`, and **not** here.

## 4. Determinism and output

- No randomness, network, file write, clock, commit SHA or environment value in the report. Fixtures sorted by id, fields in the profile order, classes and states in fixed order, JSON keys sorted.
- The report starts with the tautology disclosure and the label status `NOT_INDEPENDENT`, then the definitions in force, then the numbers. It contains no verdict and no threshold.
- The worked report is a committed golden file. A test regenerates it and requires byte equality.

## 5. What this does not prove

- Nothing about extraction quality, any AI system, any real or independently labelled document, or evidence correctness.
- That the perfect worked-report numbers mean anything beyond "the scorer accepts the identical answer".
- That the proposed contract is agreed. It is `PROPOSED`.

## 6. Left OPEN

| Item | For |
| --- | --- |
| Any threshold, target or acceptance level | Founder and AI owner |
| Independent labels, label owner, held-out split, rights for any dataset | Founder (GQ-02) and AI owner |
| Value equality rule (`"2500"` vs `"2500.00"`, case, whitespace, unit synonyms) | AI owner and Founder |
| `PACKING_LIST` in `extraction_result/1` (D-PL / BD-7) | AI owner |
| Evidence scoring (locator correctness) | needs an original source and labels, both absent |
| Latency, cost, resource use | not defined |
