# AI evaluation — planned

Separate measurements for input parsing/OCR, per-field extraction with source references, cross-document discrepancy detection, safe missing/ambiguous handling, human-review burden, tenant/prompt-injection resistance, cost and latency.

Keep labelled evaluation cases isolated from development samples. Test on appropriately licensed/authorized datasets; distinguish synthetic examples from representative real-world performance.

Thresholds, expert ground truth, evaluation runner and test results are **open**.

## WP-M5-03 offline extraction protocol

**Status `PROPOSED_NOT_AUTHORIZED / NOT_RUN`.** The Backend's reference suite
checks the interface with the exact L-018 pairs IV-01, IV-02 and PV-01. Their
tracked [inventory](../fixtures/synthetic/invoice_pl/FIXTURE_INVENTORY.csv)
records the source and expectation hashes. These hand-authored structured JSON
sources have no original PDF or image and their paired expectations are not
independent labels. The split and training overlap are unknown. Original
evidence correctness is `NOT_SCORABLE` for these fixtures. The historical
PV-05 gross-weight discrepancy remains open, with both artifacts preserved.

For a future authorized dataset, freeze document version, digest, family,
profile, run configuration and independently reviewed labels before execution.
Group related versions and near-duplicates together when assessing overlap.
Keep the evaluation process isolated from protected Backend state. Ragab is a
proposed AI/Data owner pending assignment. Human QA is deferred.

| Measure | Proposed denominator and treatment |
| --- | --- |
| State classification | Count each independently labeled field in a six-state confusion matrix. Report missing, ambiguous and unreadable handling separately. |
| Exact value and normalization | Count correctly reported values or normalized values and units against applicable, independently labeled `PRESENT` fields. A missing or ambiguous prediction for a labeled present value is incorrect. Keep non-applicable fields in state scoring only. |
| Evidence | Report locator coverage over eligible fields, correctness over independently verifiable returned locators, and fabrication over all emitted locator claims, with counts for both. Record zero-denominator metrics as `NOT_SCORABLE`. |
| Version and conformance | Count exact source-version matches and contract-valid results over all submitted cases. Report expected tenant and rights denials separately over predeclared rejection cases. |
| Optional performance | Report latency and resource use for completed runs with sample count, environment and workload, plus counts of timeouts or failed runs. |

The fixed profile covers supplier name, buyer name, invoice number, PO number,
total value, currency, incoterms, item description, quantity, UOM, net weight
and gross weight. Commercial Invoice covers all twelve. Packing List marks
total value, currency and incoterms `NOT_APPLICABLE`. Keep `PRESENT`,
`AMBIGUOUS`, `MISSING`, `NOT_APPLICABLE`, `UNREADABLE` and `UNAVAILABLE`
distinct throughout scoring. Unscorable cases are reported separately.

Offline evaluation requires separate Founder or qualified rights-owner
authorization for exact dataset identities and hashes, permitted operations,
evaluation outputs, independent labels, methodology and accountable AI/Data
ownership. No provider access, dataset transfer or model scores are authorized
by the Backend interface slice.

### Reference scorer (WP-M5-03 S2): what it measures, and what it does not prove

The protocol status above is unchanged. S2 adds test code only: a deterministic
reference scorer ([definitions](extraction-scorer-v1.md), code in
`tests/harness/extraction_scorer_v1.py`, run by the `extraction-scorer` suite of the
[harness](../harness/README.md)) and a committed
[worked report](extraction-scorer-v1.worked-report.txt) over IV-01, IV-02 and PV-01.

- **What is measured.** Per-field exact match on state and on normalized value and unit; a six-state confusion
  matrix; evidence status and reason counts and locator claims; version-echo and contract-valid counts; rejection
  counts per declared negative class; and a count of forbidden keys in accepted messages, which must be zero by
  construction.
- **How.** Every message first passes the S1 reference oracle. A rejected message is counted as a rejection only and
  never scored partially. A zero denominator prints `NOT_SCORABLE`, never 0 or 1.
- **On what data.** Only the existing L-018 pairs. All labels are `NOT_INDEPENDENT`. No GQ-02 claim.
- **Tautology.** The worked messages are test-code projections of the labels, so the field metrics over accepted
  messages are perfect by construction. The scorer's tests, not the worked numbers, show that a wrong, partial,
  reordered or malformed answer moves the metrics. Never present a worked number as evidence of extraction quality.
- **What it does not prove.** Extraction accuracy of any real or mock producer on any independent document; evidence
  correctness (`NOT_SCORABLE`: no original source exists); anything about `PACKING_LIST` (outside
  `extraction_result/1`, so PV-01 is rejected by the oracle); that the contract is agreed (it is `PROPOSED`).
- **Open (no threshold is defined).** Any threshold, target or acceptance level (Founder and AI owner); independent
  labels, label owner and held-out split (Founder and AI owner, GQ-02); the equality rule for normalized values
  (`"2500"` vs `"2500.00"`); `PACKING_LIST` in the contract (AI owner, D-PL / BD-7).
