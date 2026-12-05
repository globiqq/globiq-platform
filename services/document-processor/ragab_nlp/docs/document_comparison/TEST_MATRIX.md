# Test matrix — Document Comparison 0.1

Status: Implemented — Pending Owner Manual Verification. All inputs are synthetic or synthetic dataset documents; passing tests say nothing about real-world accuracy. Counts are those of the last run recorded in [`IMPLEMENTATION_REPORT.md`](IMPLEMENTATION_REPORT.md); re-run them yourself (README / manual guide).

Run (from `D:\منهج\year 4\graduation project`): `python -m pytest ragab_nlp\tests\comparison -q -p no:cacheprovider`

| # | Required area | Test file | Tests | What is proven |
|---|---|---|---|---|
| 1 | Comparison input validation | `test_input_and_eligibility.py` | 7 | valid golden Output accepted (5 Stage 07 checks); non-object, unknown schema version, **tampered `output_id`**, missing digest, unreadable file and invalid JSON are refused with a reason, never raised |
| 2 | Pair eligibility | `test_input_and_eligibility.py` | 21 | each of the 5 pairs resolves from the types in **both input orders** with identical findings; no pair added (config + rules identical sets); 5 unsupported combinations refused; same-type refused; explicit pair id must fit; same PDF refused; `packing_slip` ≠ `packing_list`; classifier refusal preserved with score and threshold |
| 3 | Relationship provenance | `test_input_and_eligibility.py` | 10 | assumption runs but never says verified; **a real discrepancy still surfaces under an assumed relationship**; claim bound to document bytes; needs `synthetic: true` and the right pair; dataset candidate needs `--experimental`; unresolved is refused; equal reference numbers never create a relationship; no "verified" mode exists; three axes reported separately; audit category carried unchanged |
| 4 | Field normalisation | `test_rules_and_normalization.py` | 5 | N-TEXT/N-NAME keep punctuation and legal suffix; exact decimals, no guessing; **no unit aliasing**; only ISO dates; N-REF keeps separators |
| 5 | Row / item alignment | `test_items_and_evidence.py` | 7 (+1 clean-pair baseline) | row order independent; join on item code only (never description); duplicate codes AMBIGUOUS and not summed; keyless row; **unaligned row never joined and its counterpart is AMBIGUOUS, not missing**; real pipeline rows with an empty cell block "matched" and produce no MISMATCH; credit-note/invoice coverage semantics |
| 6 | Rule evaluation | `test_rules_and_normalization.py` | 26 | every value kind and **every quantity policy** (equal, received/ordered, invoice/packing incl. documented partial vs short shipment, invoice/shipping order, packing/shipping order, credit/invoiced); units (default, strict, one side, different, no alias); currency basis; money policies; no tolerance; trust guard |
| 7 | Missing and ambiguous values | `test_rules_and_normalization.py`, `test_items_and_evidence.py` | 3 + 5 | two missing values are never a match; missing ≠ 0; flagged values AMBIGUOUS; not-applicable NOT_COMPARABLE; absent link reference / ambiguous quantity / partial receipt / different units on real golden pairs; a supporting gap stays visible |
| 8 | Evidence preservation | `test_items_and_evidence.py` | 11 | for 7 real pairs **every compared value's evidence id exists in its own document** and raw value, states, status, page/block/quote/path equal the source; absent values carry no evidence; **no location is reconstructed** when Stage 06 did not verify it; raw + normalised both kept; inputs are not mutated |
| 9 | Failure and refusal cases | `test_results_report_cli.py` | 5 | refusals have no findings, no category, a reason; processing quality still reported; `failed`/`rejected_inputs`; `partial` can never be matched; **the result checker rejects 9 kinds of over-claiming** (verified relationship, approval key, stale id, matched with REQUIRES_REVIEW, invented evidence, missing evidence, unprocessed document, findings on a refusal, unknown mode) |
| 10 | Output determinism | `test_results_report_cli.py` | 4 | byte-identical JSON on every run; deterministic report without timestamp; `comparison_id` is a content identity; **the id does not depend on where the input files are** |
| 11 | JSON schema validation | `test_results_report_cli.py` | 11 | 10 real results (matched, partial, untrusted row, refusals …) pass RES-1…RES-4; a non-object result fails cleanly |
| 12 | Reporting accuracy | `test_results_report_cli.py` | 5 | three-axis disclaimer, no approval/verification wording, every finding and evidence id present, sections place findings correctly, refusal says NOT RUN, assumed/experimental labels, matched report still lists what was not compared |
| — | Command line | `test_results_report_cli.py` | 6 | compare/write both artifacts, exit codes 0/1/2, `--check`, dataset candidate needs `--experimental`, `--strict-units`, argument errors, **files saved by Windows PowerShell with a BOM are read** |
| 13 | Regression safety of the seven stages | `test_boundaries_and_regression.py` | 8 | SHA-256 snapshot of **56 stage/config files** unchanged; pair catalogue closed and untouched; classifier threshold 0.26 present; comparison imports no ML/PDF/network/Backend library; reads only Stage 07 code; no stage imports `comparison`; layout and no generated files in source folders |
| 13 | Regression suite itself | existing `ragab_nlp/tests/**` | 930 | the whole existing suite, run with the comparison module present (see report for the result) |
| E2E | PDFs → seven real stages → comparison | `test_e2e_pipeline.py` | 10 | fixture PDFs rebuild byte-identically; every Output valid and bound to its PDF's SHA-256; **golden outputs not stale**; classifier refusal preserved end to end (score < 0.26); matched / mismatch / partial receipt / partial shipment / same-template / suspicious row / shipping-order issuer gap, all from real PDFs |

Beyond pytest: `evaluation/comparison_fixtures/run_comparison_cases.py` runs 41 cases (34 synthetic + 7 dataset candidates) and reports every difference from the intended result.

## What is not tested (honest list)
* Nothing runs against a real OCR engine or real (non-synthetic) documents; no accuracy rate is measured or claimed.
* The Backend is neither called nor tested.
* Combinations of a rule with every possible Output state are not exhaustive; the matrix covers each rule branch and the fixture cases, not the whole input space.
* `INPUT_CHECK_UNAVAILABLE` (jsonschema missing) is flagged in code but not exercised.
