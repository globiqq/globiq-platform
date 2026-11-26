# Changes from v0.6 to v0.7 — better `low_confidence` detection

**First change to the OCR output since v0.3.** Only the `low_confidence` flag changes: it is added to more lines.
Text, boxes, confidences, reading order, page flags and the response schema are unchanged (verified line by line on
both splits). The text of `engine.low_confidence_rule` is extended; tell Ragab.

## Changed

| What | Where |
|---|---|
| Three text-shape checks add `low_confidence` to lines whose text has a shape OCR errors produce: split decimal (`41.144 31`), number in the other convention than the page (`1.380`), long ungrouped number in a table row (`70,951.51 7662763 100`) | `src/globiq_ocr/text_signals.py`, `page_ocr.read_page` |
| Switch `Thresholds.text_shape_checks` (default on) | `config.py` |
| Rule text in `engine.low_confidence_rule` | `page_ocr.LOW_CONFIDENCE_RULE` |
| Reports regenerated from **fresh OCR runs** of both splits (not a rescore) | `reports/` |
| Our responses to Ragab's 10 samples regenerated (blocks identical; only the rule text differs) | `handoff_spec/incoming/` |

## Results (synthetic)

Test split: wrong lines flagged 69.67% → 71.69%, precision 65.85% → 66.49%, F1 0.677 → 0.690, wrong critical values
flagged 61.9% → 65.8%, 0 new false alarms. Wrong critical values with no warning after field validation: 61 → 49.
Validation split: recall 69.0% → 72.9%, F1 0.634 → 0.659. Ragab's 10 samples: no line gains a flag (only the rule text
changes). The test split was scored twice (four checks, then three); see `docs/LOW_CONFIDENCE.md` section 3.

## Dropped after Ragab's samples

A fourth check (digit 0/1 inside an upper-case word, `1QF`) fired on every UK postcode (`EC1A 1BB`) and was removed;
the long-ungrouped check now judges only table rows, after it fired on a standalone order number (`17219`).

## Not changed, on purpose

Precision rules that remove false alarms all hid real errors on the validation split (best: −47 false alarms,
−21 caught errors), so none was adopted. Evidence in `docs/LOW_CONFIDENCE.md` section 2.

## Tests

231 tests (194 in v0.6; 37 new): each check with hand-made positive and negative examples (IBANs, container numbers,
HS codes, dates, ZIP codes, UK postcodes, standalone reference numbers and `0.125` must not fire), page-convention detection, and an end-to-end test that renders
a page, runs the real pipeline with the checks on and off, and confirms the text is identical.
