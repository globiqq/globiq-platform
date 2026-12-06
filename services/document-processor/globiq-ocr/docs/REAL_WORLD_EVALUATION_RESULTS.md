# Real-world evaluation results — v1.0

## Status: real-world validation is pending

**No real trade document with verified ground truth has been evaluated. This document contains no real-world
accuracy figure.**

What was available for v1.0:

| Material | Usable as real-world evidence? |
|---|---|
| Two screenshots of the Globiq user interface (mock-ups) | No: not trade documents |
| Ragab's three sample documents in the handoff package | No: synthetic, and no ground truth (using them would also break the rule against tuning on them) |
| The team's requested-fields guide | Used for field names and statuses (`visible`, `unreadable`, `not_present`, `ambiguous`) |

The workspace has no network access, so no public document set could be fetched. As the specification requires,
v1.0 therefore implements the evaluation infrastructure and checks it on synthetic data. Every check is labelled
synthetic.

The first real run needs the dataset described in `REAL_WORLD_DATASET_GUIDE.md`. The template at the end of this
document lists what that run must report.

## What was tested instead: the evaluation tooling

### 1. Automated tests

451 tests pass, 79 of them for the real-document workflow. Every area in the v1.0 list is covered:

| Area (spec §9) | Tests |
|---|---|
| Dataset loading | `test_realworld_dataset.py`: registration of PDFs and images, read-only originals, checksum check before every run, splits, renders, manifest source |
| Ground-truth parsing | `test_ground_truth.py`: statuses, rows and tables, verification rules, boxes, line references, unreadable lines, second-person warning, JSON Schema |
| OCR execution | `test_realworld_eval.py`: requests in handoff 0.1 with opaque ids, no language hint by default, predictions and trace saved |
| Metric calculation | `test_realworld_eval.py`: CER, WER, exact lines, boxes and reading order from annotated lines, in annotation order; text under unreadable lines neither credited nor penalised |
| Field-level evaluation | `test_realworld_eval.py`: value located by box (loose boxes too), read by line alignment or nearest substring; exact versus equivalent |
| Critical error detection | `test_realworld_errors.py`: 17 categories, one record per error with every required detail |
| Review decisions | `test_realworld_eval.py`: decisions from OCR-derived context only (column, unit, line arithmetic, separator inferred from OCR text); context independent of annotation status |
| Report generation | `test_realworld_report.py`, `test_realworld_synthetic_check.py`: evaluation report, CSVs, error analysis, comparison, command line, SYNTHETIC banner |

### 2. Self-check: the new evaluator against the synthetic evaluator

> SYNTHETIC documents in the real-document format. This checks the tooling; it is not real-world evidence.

`python -m globiq_ocr.realworld selfcheck` converts generated documents into the real-document format:

- the damaged page images become lossless TIFF "originals";
- the generator truth becomes annotations, with values under stamps or cut by a crop marked `unreadable`.

It then scores the saved v0.9 responses with the new evaluator and compares every value with the synthetic
evaluator (`src/globiq_ocr/realworld/synthetic_check.py`). The runs are at commit `84d9c40`. Later commits change
only documents and one validator warning.

| | Dev split (families 1–3) | Held-out 3 (families 4–6, seeds 31–33) |
|---|---:|---:|
| Documents / pages | 396 / 428 | 396 / 428 |
| Visible values compared | 9,066 | 9,316 |
| Same OCR reading at the value's place | **100%** | **100%** |
| Same correct / wrong verdict | **100%** | **100%** |
| Same review decision | 99.86% (9,053) | 99.42% (9,262) |
| Values the new evaluator accepts and the synthetic one does not | **0** | **0** |
| CER, new / synthetic | 1.21% / 1.21% | 1.14% / 1.14% |
| WER (normalized), new / synthetic | 2.70% / 2.70% | 4.68% / 4.68% |
| Exact lines, new / synthetic | 98.14% / 98.14% | 94.89% / 94.89% |
| Box precision, new / synthetic | 98.05% / 97.89% | 95.87% / 95.81% |
| Box recall, new / synthetic | 98.16% / 98.16% | 88.39% / 88.39% |
| Reading order, new / synthetic | 99.99% / 99.99% | 99.97% / 99.97% |

The held-out 3 numbers reproduce the v0.9 held-out results in `RELIABILITY_RESULTS_v0.9.md`.

The remaining differences are explained, and in every case the new evaluator is the more cautious one:

- **Decisions (13 on dev, 54 on held-out 3): `needs_review` where the synthetic evaluator said `rejected` or
  `accepted`.**
  - The synthetic evaluator is told each document's number format by the generator, and rejects a value with the
    wrong number of decimals.
  - The new evaluator, like production, only knows the separator it can infer from the OCR text. It sends such a
    value to review.
  - In the other 12 cases, a correct value went to review because of a neighbouring value on the same item line:
    - 10 times the neighbour is under a stamp or cut off. Its OCR text now counts in the line arithmetic, as it
      would in production. The synthetic evaluator leaves hidden cells out of the context.
    - 2 times the neighbour was misread (`21,171.15` read as `27115`). Quantity × unit price ≠ amount then flags
      the whole line.
- **Box precision (+0.06 / +0.16 points): cropped pages only.** A line cut by the page edge is annotated with its
  visible part, so OCR blocks over it are ignored more often.

### 3. Fresh OCR through the new pipeline reproduces v0.9 exactly

- 132 dev documents (seed 1, every damage condition) went through the full real-document path: original → page
  PNG → handoff request → OCR → response.
- The output was compared with the responses saved by the v0.9 synthetic run.
- **132/132 documents and 6,479/6,479 blocks were identical** (text, box, confidence, flags).

### 4. Comparison tool: v0.9 against v1.0

> SYNTHETIC: same 132 documents (`reports/realworld_selfcheck/compare_v0.9_vs_v1.0_synthetic.md`).

| Metric | v0.9 (saved responses) | v1.0 (fresh OCR) | Difference |
|---|---:|---:|---:|
| **OCR transcription** | | | |
| CER | 1.20% | 1.20% | 0 |
| WER (normalized) | 2.49% | 2.49% | 0 |
| Exact lines | 98.23% | 98.23% | 0 |
| Box F1 | 0.981 | 0.981 | 0 |
| Critical exact | 98.61% | 98.61% | 0 |
| **Validation and review** | | | |
| Warning recall | 100.00% | 100.00% | 0 |
| Silent critical errors | 0 | 0 | 0 |
| Correct values sent to review | 421 | 421 | 0 |
| Accepted readings of unreadable values | 12 | 12 | 0 |

Values whose OCR reading changed: **0**. OCR transcription is unchanged from v0.9, and so are review decisions.
v1.0 changed no OCR or review behaviour.

### 5. Defects the self-check found in the new evaluator, all fixed before any result was recorded

| Defect | Effect before the fix | Fix |
|---|---|---|
| Requests sent the annotated language as an OCR hint | OCR ran English-only instead of the production default English + French | No hint by default; `--language-hint` is opt-in and recorded |
| Lines inside an OCR block were ordered by x position | On upside-down pages, 86 held-out 3 values were read from the wrong part of a line. WER was 27% instead of 4.7% on rotated, skewed and photographed pages | Reading order is the order of the annotated lines |
| Text under a stamp or a cut edge had no annotation form | OCR text there counted as an error, so CER was inflated on stamp and crop pages | Lines can be `unreadable` (box, no text) |
| Review context left out cells annotated unreadable | The annotation (ground truth) changed the decision inputs | Context uses every located OCR reading |
| Pages with no visible text were in the text metrics | 1 page of extra OCR text counted as errors | Left out |

All five were found on the synthetic dev and held-out 3 sets. The held-out set was used only to check that the
evaluator scores the same way as the synthetic evaluator. No OCR, threshold or review rule was changed because of
it.

### 6. What the new evaluator shows that the synthetic evaluation did not

The synthetic evaluator excluded values under stamps and cut by crops from all decision metrics. The real-document
format counts every reading that review accepts where a person could not read the value.

On held-out 3 there are **17 such accepted readings**:

- 14 are truncated numbers, such as `475,412.22` read as `475,412` at a cropped edge, or `54.16` read as `54.1`
  under a stamp;
- 1 has its separators changed;
- 2 are complete.

On dev there are 35 (9 truncated, 2 otherwise wrong, 24 complete). Details are in `CRITICAL_ERROR_ANALYSIS.md`.
This is the most dangerous silent failure found in v1.0.

## Reference numbers on synthetic held-out 3, through the new evaluator

> SYNTHETIC. Not real-world accuracy. Full report: `reports/realworld_selfcheck/heldout3/evaluation.md`.

| Metric | Value |
|---|---|
| CER / WER (normalized) / exact lines | 1.14% / 4.68% / 94.89% |
| Box precision / recall / F1 | 95.87% / 88.39% / 0.920 |
| Critical exact (v1.0 critical list, 7,095 visible values) | 90.97% (document bootstrap 89.0–92.7%) |
| Warning recall / precision | 99.76% (421/422) / 25.76% |
| Silent critical errors (visible values) | 1: net weight `2,575.87` read as `2,975.87` |
| Accepted readings of values marked unreadable | 17 (14 truncated, 1 separators changed, 2 complete) |
| Documents needing review / critical fields needing review | 59.85% / 23.03% |
| False-positive review rate (correct among values sent to review) | 74.24% |

Critical exact here (90.97%) differs from the v0.9 figure (91.87%) only because the critical list differs. v1.0
uses the fields named in the specification. v0.9 counted every identifier, amount, quantity, date and currency
field, including `package_count`, `po_number` and `bl_number`. Those are still reported per field.

## Template for the first real-world run

Fill in from `runs/<run id>/results/evaluation.md`. Run development and held-out separately, and report the
held-out run once.

| Item | Development | Held-out |
|---|---|---|
| Dataset name / version / manifest hash | | |
| Commit / configuration | | |
| Documents (by type, by quality tag, by language) | | |
| CER / WER / exact lines / box P, R, F1 / reading order, with intervals | | |
| Critical exact, with document bootstrap interval | | |
| Per critical field: exact, missing, wrong & accepted, wrong & caught, correct sent to review | | |
| Silent critical errors (list every one) | | |
| Accepted readings of unreadable values (list every one) | | |
| Warning recall / precision | | |
| Documents and critical fields needing review; false-positive review rate | | |
| Top review reasons (wrong vs correct values) | | |
| Error categories (`error_analysis/critical_errors.md`) | | |
| Seconds per page | | |

Then compare it with the synthetic held-out numbers above. A large gap means synthetic results are not a reliable
guide to real documents, which is exactly what the specification warns about.
