# OCR evaluation metrics — definitions, matching rules, changes

Applies to `src/globiq_ocr/evaluation/` (metrics.py, detection.py, fields.py, leakage.py, report.py, run.py).
All results are **synthetic-data results** (see section 8). The OCR engine, Tesseract configuration, preprocessing and
quality-flag logic were not changed by this revision; only the evaluation code was.

## 1. Units

| Unit | Meaning |
|---|---|
| item | one string printed on a generated page (ground truth). `occluded` (under the stamp) and `cut` (crossing the crop line) items are *special*: excluded from text and box references, counted and reported separately |
| block | one line returned by the OCR (`blocks[]` of a handoff 0.1 response) |
| field value | a value the generator printed for a named field (invoice number, IBAN, total, ...) |
| page / document | as in the request; a document has 1–2 pages; each generated document is damaged once per condition |

Every rate is a sum of counts over a sum of denominators, and the report prints both (`2.5% (6,447 / 254,650)`).
Page-level rates are never averaged across pages or documents.

## 2. Text recognition

| Key | Definition |
|---|---|
| `text.chars_collapse` (**primary line CER**) | Units: each block with at least one normal item (reference = its items joined by one space, left to right on the upright page), each normal item no block claims (reference = item, hypothesis = ""), and each block over no printed text (reference = "", hypothesis = block). Both strings get runs of whitespace collapsed to one space and ends stripped. Numerator = Levenshtein edits; denominator = length of the reference **after the same normalization**. |
| `text.chars_nospace` | Same units, all whitespace removed from both sides. Ignores spacing errors entirely. |
| `line_cer` (legacy, kept) | Same numerator as `chars_collapse`, but the denominator is the sum of item lengths without the spaces between items in a block. Inconsistent: a missing space between two strings is an error with no reference character. Kept so older reports stay comparable. |
| `text.order_chars` / `order_cer` | Whole page: the reference is the normal items in row order of the upright page; the hypothesis is the blocks in `reading_order`; whitespace collapsed. |
| `text.order_words_raw` / `order_wer` | Same strings, whitespace tokens. Unchanged from the previous definition. |
| `text.order_words_normalized` | Same strings, tokens produced by the normalized-WER operations below. |
| `block_exact` | Blocks whose text equals the reference exactly (whitespace collapsed) / blocks over printed text. |
| `text_coverage` | Normal items attributed to some block by the text rule / normal items. |

Normalized WER applies these operations to both sides and nothing else (`metrics.NORMALIZED_WER_OPS`):
1. Unicode NFKC; 2. split on whitespace; 3. strip a trailing `:` from a token; 4. drop tokens made only of `. : ; , |` or
the middle dot. Case, digits, decimal and thousands separators, currency codes and symbols, `-`, `/`, `#`, and spaces
inside a value are kept, so `608,422.56` vs `608, 422.56`, `GB09` vs `GBO9`, `USD` vs `EUR`, `$17` vs `517`, `18.19` vs
`1819` all remain errors.

Empty strings: `char_errors`/`word_errors` return counts; the rate is `None` when the reference is empty, and
insertions against an empty reference still add to the aggregate numerator. The legacy scalar `cer()`/`wer()` keep their
old convention (1.0 for an empty reference with a non-empty hypothesis). WER can exceed 100%.

**Text attribution rule (unchanged):** an item belongs to the block whose box contains the item's centre (padded by
0.3 × item height); among several, the one with the highest IoU. This rule is only used to pair text; box metrics use
section 3.

## 3. Bounding-box detection (`detection.py`)

- Ground truth: normal items. Predictions: blocks with a bbox (`pred_without_box` counts the others).
- **One-to-one greedy matching**: all (block, item) pairs with IoU ≥ 0.5, taken in descending IoU (ties: lower block
  index, then lower item index), accepted if neither side is used. TP = matched pairs.
- Precision = TP / blocks; Recall = TP / items; F1 = 2PR/(P+R). IoU statistics are over matched pairs only.
- coverage(item, block) = intersection area / item area. *Merged block*: covers ≥ 50% of two or more items.
- Every unmatched block is exactly one of: **merged**, **duplicate** (IoU ≥ 0.5 with an item another block matched),
  **partial** (overlaps an item), **spurious** (overlaps none), or **ignored** (covers ≥ 50% of an occluded/cut item
  and of no normal item — neither TP nor FP).
- Every unmatched item is exactly one of: **in_merged_block**, **partial** (some block overlaps it), **missed**.
- `gt_coverage` = items covered ≥ 50% by any block (text is under a box even if no box matches one-to-one).
- `merged_blocks` counts all merged blocks, including the few that still match one of their items with IoU ≥ 0.5;
  `unmatched_pred.merged` counts only the unmatched ones.
- `box_iou50` (legacy, kept, labelled in the report): share of blocks containing **exactly one** item whose IoU with it
  is ≥ 0.5. It leaves out merged blocks and missed items, so it is not a detection accuracy.

## 4. Warning (`low_confidence`) detection

Positive class = the output is wrong. TP wrong & flagged, FP right & flagged, FN wrong & unflagged, TN right & unflagged.
Precision, recall, F1 and false-negative rate = FN / (TP + FN), each with counts.

- `warning.block`: blocks over printed text; "wrong" = not exactly equal to the reference (whitespace collapsed).
- `warning.block_with_spurious`: also counts blocks over no printed text as wrong outputs.
- `fields.*.warn`: per field value (section 5) with a covering line; positive = value not transcribed exactly.
- The previous `low_conf.errors_caught` = block recall, `low_conf.flag_precision` = block precision (same numbers).

## 5. Field-level transcription (`fields.py`)

Handoff 0.1 makes the OCR return lines, not fields; field extraction is the NLP stage. This metric therefore measures
**value transcription**: for each value the generator printed, is it reproduced exactly in the OCR line covering it?

- References: `_base/<type>_f<family>_s<seed>.truth.json` → `fields` (value + box). Each value is mapped to the printed
  item with the same box, or to the labelled item that contains it (`B/L No: MAEU73453929`). Degradation keeps item order,
  so the item index is valid on every damaged copy. On the current dataset all 4,474 printed values map (0 unmapped).
  Regular documents only; the seeded special cases are not field-scored.
- Locating the value in the line: Levenshtein alignment of the line's reference text with the OCR text; the value's
  character span is mapped through the alignment and widened to whole whitespace-delimited tokens. So `INV-12` for
  `INV-1` is wrong, and a look-alike token elsewhere on the same line cannot be credited.
- Outcomes (exactly one per value): `correct` (identical after collapsing whitespace) · `incorrect` (any difference;
  `whitespace_only` marks those that differ only by spaces) · `missing` (no line covers the item) · `not_visible`
  (item occluded or cut).
- Exact match = correct / all values; exact match (visible) = correct / (all − not visible); precision = correct /
  (correct + incorrect); recall = correct / all; F1.
- Categories come from the field dictionary kinds: identifier (code, iban, swift, container, hs, item_code), amount,
  quantity (number, weight), date, currency; everything else is `other`. *Critical* = the first five.
- Limitation: the only date labelled as a field in the ground truth is `shipped_on_board_date`. The document date line
  is printed on every document but not labelled, so it is not scored (labels were not changed).

## 6. Pages, conditions, performance

- `page_status.confusion`: expected × returned status over every page of every document; per-class recall and precision.
- `expected_flag_counts`: per condition, pages carrying the page flag that condition should produce (unit: pages).
  This is a different metric from the per-condition block warning recall (unit: wrong blocks). The previous report
  showed both for `crop_edge` without units (39.5% and 27.9% on test).
- `timing`: unit = document (process_request time / page count). Per-page latency is not measured. p95 = nearest rank;
  median = statistics.median. Timed: request validation, PNG decoding, preprocessing, OCR, quality checks, response
  validation. Not timed: PDF rendering and damage, writing JSON. With `--rescore`, timings are copied from the run that
  produced the responses, and that run's hardware was not recorded. A fresh run records platform, CPU count and Python.
- `peak_rss_mb` is `None` on Windows (the `resource` module is POSIX-only).

## 7. Before vs after (test split; dev in brackets)

All legacy keys reproduce exactly from the same saved OCR responses; nothing about the OCR changed.

| Metric | Previous report | This revision |
|---|---|---|
| Line CER | 2.57% (legacy) [2.73%] | 2.53% = 6,447 / 254,650 (consistent denominator) [2.69% = 7,059 / 262,217]; legacy 2.57% = 6,447 / 250,410 still reported |
| Reading-order WER | 9.25% [6.47%] | raw 9.25% = 3,897 / 42,150 [6.47%]; normalized 8.62% = 3,632 / 42,150 [6.19%] |
| Box "IoU ≥ 0.5" | 99.98% [99.64%] shown as box accuracy | legacy 99.98% = 12,670 / 12,673 single-string blocks, labelled; **detection precision 85.75% = 13,560 / 15,814, recall 66.77% = 13,560 / 20,308, F1 0.7508** [P 87.05%, R 69.58%, F1 0.7734] |
| Unmatched strings | not reported | 6,256 in merged blocks, 17 partial, 475 missed |
| Warning | errors caught 69.67%, flag precision 65.85% | TP 1,105 FP 573 FN 481 TN 13,432; P 65.85%, R 69.67%, F1 0.6771, FNR 30.33% [TP 780 FP 548 FN 351 TN 13,724; F1 0.6344] |
| Critical field values | not measured | exact match 84.29% = 7,900 / 9,372 [89.46%]; 1,026 incorrect, 391 of them unflagged (248 beyond spacing) [585 / 142 / 129] |
| crop_edge | 27.9% and 39.5%, no units | block warning recall 27.9% = 19 / 68 wrong blocks; `cropped_edge` page flag 39.5% = 15 / 38 pages |
| Page status | 439 of 439 [450 of 450] | same, with a 3 × 3 confusion matrix (433 / 3 / 3 on test) |
| Seconds per page | median 2.52 / p95 3.51 [2.55 / 3.47] | median 2.52 / p95 3.51 [2.54 / 3.48]; now labelled per-document; page-weighted mean 2.595 s |

Corrections to the previous audit report (`OCR_EVAL_AUDIT.md`): there were never 916 pages (the data and reports have
889 = 439 test + 450 dev; the figure was an error in the audit); "36 documents per condition" and "38 pages per
condition" are both correct (some documents have two pages); the timed section *does* include PNG decoding; the audit's
"56 unflagged wrong-digit blocks" used a digits-only comparison that treated `8911.46.92` → `8911 46 92` as format-only;
the strict field metric counts it as wrong.

## 8. Dataset limitations

Synthetic only (4 document types, 6 layout families, 3 seeds, English, one renderer, bundled fonts). The test split is
family-disjoint from dev (1–3 vs 4–6), but shares party names (96% of test occurrences), payment terms (100%), goods
descriptions (100%) and about half of the addresses with dev (`leakage.py`, section 8 of each report). No real document
has been evaluated; no figure here is a real-world accuracy figure.
