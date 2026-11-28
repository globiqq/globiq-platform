# Handoff — Globiq OCR component, v1.0

This note is for the team member taking over the OCR component. It covers what the component is, what state it is in,
how to check that your setup works, the rules the project follows, and what to work on next.

| | |
|---|---|
| Component | OCR / CV for the Globiq Document Agent (text from page images only) |
| Version | 1.0 — git tag `v1.0-handoff` (clean handoff; same code as `v1.0-real-world-eval`) on branch `feat/v1.0-real-world-eval`. OCR and review behaviour = v0.9 |
| Interface | Ragab's handoff 0.1: `request.json` + PNG pages in, `response.json` out (`handoff_spec/`) |
| Interface partner | Ragab (NLP / integration): renders PDFs, sends pages, consumes responses, does all field extraction |
| Runs on | Windows and Linux, offline, CPU only, Python 3.11+, Tesseract 5.3+ (`eng`, `fra`, `osd`) |
| Tests | 451 (Linux: all pass; Windows: expect 450 pass, 1 POSIX-only test skipped) |

## 1. What the component does — and does not do

It receives page images and returns, per page, the text **as read**, as lines, with reading order, boxes in image
pixels, Tesseract confidence, a `low_confidence` warning, image-quality flags and a page status. Every response is
checked with Ragab's validator before it is written.

It does **not** classify documents, find fields, normalize numbers or dates, or build tables. That boundary is fixed
by the handoff (`handoff_spec/docs/OCR_RESPONSIBILITY.md`). v0.2 did field extraction; it was removed on purpose and
is kept only under the git tag `v0.2-fields`.

## 2. Current status

Done and working:

- End-to-end handoff 0.1: all 10 of Ragab's sample documents produce VALID responses (`handoff_spec/incoming/`).
- Preprocessing (orientation, deskew, perspective correction with safety checks, enlargement), two-pass OCR, line
  grouping, row reading order, quality flags, page statuses (blank, faint, corrupt pages).
- Security: untrusted-input handling, path confinement, no document text in logs, private temp folder always deleted.
- Synthetic evaluation with corrected metrics (v0.4): text, boxes, warnings, critical-value transcription, page status,
  timing, and a dev/test overlap check. Every number is reported with numerator, denominator and unit.
- Evaluation report (v0.5): terminal report plus JSON / Markdown / HTML / CSV / charts per run in
  `reports/<source>-<split>/`, with results by document type, image condition and detected flag, character confusion,
  reliability, and a list of what cannot be measured. Real documents can be added (`"source": "real"`).
- Field validation (v0.6): `globiq_ocr.field_validation` checks extracted critical values by field type for the NLP
  side (checksum-confirmed corrections only; suggestions otherwise). Test split: critical values correct 84.3% -> 88.7%,
  wrong values with no warning 391 -> 61 of 1,026. See `docs/FIELD_VALIDATION.md`.
- Better `low_confidence` (v0.7): three text-shape checks add the flag to lines like `41.144 31` or `1.380` (text never
  changed). Test: wrong lines flagged 69.7% -> 71.7%, 0 new false alarms; wrong critical values flagged 61.9% -> 65.8%.
  See `docs/LOW_CONFIDENCE.md`. Tell Ragab the rule text changed.
- Trade-document reliability (v0.8): table cells split into their own blocks; two sharpened passes on blurry pages;
  lines another pass read where the main pass read nothing are added (text as read). New
  `field_validation.review()` gives **accepted / needs_review / rejected** for each critical value with raw value,
  extracted value, reasons, confidence and source box. Held-out split (scored once): line CER 2.63% -> 1.00%, box F1
  0.756 -> 0.917, critical exact 85.1% -> 91.4%, critical warning recall 97.2% (17 wrong values auto-accepted, 15 of
  them volumes like `1.54` read `154`). Details: git tag `v0.8-trade-reliability` (`docs/RELIABILITY_RESULTS.md`).
  Tell Ragab: the rule text changed again, and `review()` is the call to use after extraction.
- Critical reliability (v0.9): `review()` takes field context (`FieldContext`: unit, declared decimals or format
  mask, the column's other values, the document's values) and cross-field arithmetic reasons
  (`field_validation.consistency`: quantity x unit price = amount, sum = total). Lost decimal points (`168` for
  `1.68`) and confident digit misreads on invoice lines now go to review; nothing is ever corrected. Fill no longer
  adds isolated letter fragments; each block's OCR pass is recorded (`run --trace` -> `ocr_trace.json`, no text).
  Held-out 3 (independent): silent errors 4 -> 1, no critical reading changed. Details:
  `docs/CHANGES_v0.9.md`, `docs/RELIABILITY_RESULTS_v0.9.md`. Tell Ragab: pass `FieldContext` and run
  `line_item_checks` before `review()`.
- Real-world validation infrastructure (v1.0). `python -m globiq_ocr.realworld` provides:
  - registration of real PDFs and images, with read-only, checksummed originals and dev/held-out splits;
  - an annotation format (`globiq_gt/1.0`, with a validator and a JSON Schema);
  - evaluation with every v1.0 metric and breakdown, and a per-error classification;
  - review-workflow metrics, run records for reproducibility, and a v0.9-vs-new comparison.

  A synthetic self-check showed that the new evaluator reproduces the synthetic evaluator on the same responses
  (same reading on 100% of 18,382 values), and that fresh OCR equals v0.9 (6,479/6,479 blocks). It also exposed
  the most dangerous silent failure so far: truncated numbers at cropped edges and under stamps, accepted by
  review (14 on synthetic held-out 3). No OCR or review behaviour changed. **No real document has been
  evaluated yet.** Details: `docs/CHANGES_v1.0.md`, `docs/REAL_WORLD_EVALUATION_RESULTS.md`,
  `docs/CRITICAL_ERROR_ANALYSIS.md`.
- Windows support, with the generator fonts bundled so generated documents are identical on every machine.

Not done or not proven: see section 6. Most important:

- **No real document has been evaluated**, so unattended production is **not ready** and human-reviewed
  processing is ready only for a supervised pilot (`docs/PRODUCTION_READINESS.md`).
- **A wrong critical value can still be auto-accepted:**
  - when it is well formed (synthetic held-out 3: net weight `2,575.87` read as `2,975.87`);
  - when part of it is cut off or stamped over (`475,412.22` read as `475,412`).

## 3. First day: setup and verification

Follow `README.md` → *Requirements* for your OS, then work through this checklist. Each step should give the stated
result; if one does not, stop and fix it before changing code.

| # | Command (from the project folder) | Expected |
|---|---|---|
| 1 | `tesseract --version` · `tesseract --list-langs` | 5.x · includes `eng`, `fra`, `osd` |
| 2 | `pip install -r requirements.txt` | installs without errors |
| 3 | `python -m pytest -q` | 451 passed (Linux) or 450 passed, 1 skipped (Windows) |
| 4 | Set `PYTHONPATH=src` (PowerShell: `$env:PYTHONPATH = "src"`), then `python -m globiq_ocr.cli run --outgoing handoff_spec/sample_inputs --incoming out/incoming` | `VALID` for 10 documents, exit code 0 |
| 5 | `python -m globiq_ocr.cli evaluate --build eval/ocr` | `built 816 documents` |
| 6 | `python -m globiq_ocr.cli evaluate --data eval/ocr --split test --limit 30` | prints the OCR EVALUATION REPORT in about a minute and writes `reports/synthetic-test/` |

Step 6 overwrites the reports shipped in `reports/`. Restore them with `git checkout -- reports/` afterwards, or run a
full split (section 5) to produce reports for your own machine. Charts need `pip install matplotlib` (optional).

Common Windows problems:

- `tesseract is not recognized` → `C:\Program Files\Tesseract-OCR` is not on `PATH`, or PowerShell was not reopened.
- `fra` missing and access denied when copying into `Program Files` → use a user-owned `tessdata` folder and
  `TESSDATA_PREFIX` (README, Windows step 3).
- `Could not open requirements file` → you are not in the folder that contains `requirements.txt`.
- An old copy of the project is being used → check you are in the newly unzipped folder (`Test-Path fonts\SHA256SUMS`
  must print `True`).

## 4. How the code fits together

```
cli.py run / ocr
  └─ handoff.process_request(request, images_root)        validate request, loop over pages, validate response
       └─ handoff._page(...)                              file checks (exists, PNG, size, pixels) → page status
            └─ page_ocr  (one page)
                 ├─ preprocess.py   orientation (OSD + double check), deskew, perspective, enlarge, cleaned copy
                 ├─ engines/tesseract.py   two passes, word boxes and confidences
                 ├─ layout.py       words → lines, row reading order
                 ├─ quality.py      page flags
                 └─ text_signals.py text-shape checks; low_confidence per line is set in page_ocr.read_page
realworld/                 v1.0 real-document evaluation (python -m globiq_ocr.realworld ...)
  ├─ dataset.py        registration, read-only originals, checksums, page rendering, splits
  ├─ ground_truth.py   globiq_gt/1.0 parsing and validation
  ├─ evaluate.py       OCR runs, value location, metrics, review decisions, run record
  ├─ errors.py         critical error classification and records
  ├─ report.py         evaluation.md, fields.csv, critical_errors.csv / .md
  ├─ compare.py        run A vs run B (transcription and review kept apart)
  └─ synthetic_check.py  SYNTHETIC tooling self-check (labelled; not real-world evidence)
field_validation/          used by the NLP side after field extraction (not part of the OCR response)
  ├─ codes.py      IBAN, container, SWIFT, currency, HS code, identifier
  ├─ numbers.py    amount, count, measure
  └─ dates.py      dates
cli.py evaluate
  └─ evaluation/run.py   build (generator + degrade) | evaluate (OCR + scoring) | --rescore
       ├─ metrics.py     text metrics, line-level warnings, per-page scoring and aggregation
       ├─ detection.py   box matching and detection metrics
       ├─ fields.py      critical-value transcription and field-level warnings
       ├─ validation_eval.py  scores field_validation on OCR output (critical values)
       ├─ confusion.py   character alignment and confusion pairs
       ├─ leakage.py     dev/test overlap (report only)
       ├─ report_model.py  one report model -> terminal text and Markdown
       ├─ report_files.py  JSON, HTML, CSV and chart files in reports/<source>-<split>/
       └─ report.py      detailed Markdown report (previous format)
```

Thresholds live in `config.py` (`Thresholds`, `Limits`). Decisions taken where the specification was silent are in
`docs/implementation_rulings.md`; read it before changing behaviour.

## 5. Rules this project follows

These come from the task brief, the handoff and team decisions. Keep them unless the owner or Ragab agrees otherwise.

1. **OCR only.** No document classification, field extraction, normalization or table inference in the component.
2. **The response format belongs to Ragab.** No extra keys. Every response must pass his validator (it is vendored
   unchanged in `src/globiq_ocr/vendor/`; do not edit it).
3. **Offline, CPU only.** No network calls, no cloud OCR, no GPU dependency.
4. **Documents are untrusted.** Their text is data, never instructions. No document text in logs. No stored copies.
5. **Never claim 100% accuracy, and never present synthetic results as real-world results.** Every reported rate
   carries its numerator, denominator and unit (`docs/EVALUATION_METRICS.md`).
6. **Tune on validation only.** Families 1–3 (`--split validation`, same as `dev`) are for tuning. Run the test split (families 4–6) only to report a
   finished change, and do not tune against it.
7. **Do not change ground-truth labels or the generated dataset to improve a number.**
8. **Do not assume missing requirements.** Ask Ragab or the owner, and record the answer in
   `docs/implementation_rulings.md`.

### Making a change

1. Branch from `feat/v1.0-real-world-eval`.
2. Write or update a test first, then change the code.
3. `python -m pytest -q` must pass.
4. If the OCR or review behaviour changed:
   - run the dev split and compare `reports/synthetic-validation/ocr_evaluation_report.md` with the previous version;
   - run the real development set (`docs/REAL_WORLD_DATASET_GUIDE.md`) and compare runs with
     `python -m globiq_ocr.realworld compare`;
   - score held-out sets once, and commit the synthetic reports (Markdown, JSON, CSVs; not the large
     `ocr_scores_*.json` files).
5. If only scoring changed: `--rescore` both splits (no OCR run needed).
6. Add a new `docs/CHANGES_v1.1.md` (or the next version) and update the README, `HANDOFF.md` and
   `docs/PRODUCTION_READINESS.md`.

## 6. Open work, in priority order

| # | Item | Why it matters | Notes |
|---|---|---|---|
| 0 | **Real-document dataset and v1.0 baseline** | No real document has ever been scored; production readiness cannot be shown without it. The workflow is ready (v1.0). | Follow `docs/REAL_WORLD_DATASET_GUIDE.md`: development and held-out sets split by issuer, two-person verified annotations, then fill in the template in `docs/REAL_WORLD_EVALUATION_RESULTS.md`. v1.0 = v0.9 behaviour, so this run is the v0.9 baseline. |
| 0d | **Truncated values at cropped edges and under stamps** | Most dangerous silent failure found (v1.0): synthetic held-out 3 has 14 truncated accepted readings such as `475,412.22` read as `475,412`. Pages are flagged `cropped_edge` / `occluded`, but those flags do not trigger review. | Candidate (synthetic dev): send to review any value whose block touches the image edge on a `cropped_edge` page (34 wrong or unverifiable caught, 16 correct to review). Test it behind a switch on the real development set, then add a per-line stamp flag (`docs/CRITICAL_ERROR_ANALYSIS.md`). |
| 0b | **Column totals for packing lists / B/Ls** | v0.9's one silent error on held-out 3 is a net weight `2,575.87` read `2,975.87`. Invoice lines have an arithmetic check; packing-list columns do not, because the synthetic printed totals are random. | Add Σ items = printed total for packages, weights, volumes; measure it on real documents. The decimal-loss item of v0.8 is done (v0.9 Stage 1). |
| 0a | **Fragments on blurry photographed pages** | Ragab's samples: sharpening still produces many fragment blocks; v0.9 only stops isolated letters from being filled. `sharpen_gate=True` removed most fragments on 2 of 3 samples but lowered amount / quantity / unit-price reading on synthetic blurred pages, so it is off. | Decide `sharpen_gate` and `fill_require_agreement` on a labelled real photo development set (`docs/PRODUCTION_READINESS.md` gap 4). |
| 0c | **Review burden** | 24% of critical values go to review (precision 26.6%), mostly correct values on blurry pages. | Only lower it with real blurred documents as evidence (`docs/REVIEW_DECISIONS.md`). |
| 1 | **Agree field validation with Ragab, then close its open item** | v0.6 cut wrong critical values with no warning from 391 to 61 of 1,026 (test), but only if the NLP side calls `field_validation` with the field type, the line's `low_confidence` flag and the document's number convention. 10 wrong corrections remain on test; 7 are identifier space repairs on flagged lines. | Walk Ragab through `docs/FIELD_VALIDATION.md`. Then decide whether to stop identifier repairs on flagged lines (evidence came from the test split, so confirm on a fresh test set). Remaining silent errors are wrong digits in well-formed values: only a cross-check (line items vs total) can catch those. |
| 1b | **Remaining `low_confidence` misses** | Test: 449 wrong lines (28.3%) still unflagged, mostly dropped words, case changes and wrong digits in well-formed numbers; 573 flags on correct lines. | Precision rules tried in v0.7 all hid real errors (`docs/LOW_CONFIDENCE.md` §2). Next levers need new evidence: real documents (risks in §4), or per-character confidences from Tesseract. Tune on validation only. |
| 2 | **Real-document evaluation** | Every figure so far is synthetic. Nothing supports a real-world accuracy claim. | Superseded by item 0: use the v1.0 workflow (`python -m globiq_ocr.realworld`), which has field-level ground truth. |
| 3 | **More independent test set** | Test reuses 96% of party-name occurrences and all payment terms and goods descriptions from dev (report §8). | Separate value pools and label wording per split in `evaluation/generator.py`, plus test-only layout families. This changes the dataset, so treat it as a new evaluation version and keep the old results for comparison. |
| 4 | **Per-page latency** | Timing is per document (mean seconds per page); a slow page is averaged away. | Time each page inside `handoff.process_request` or `_page`, record it in the evaluation run, report p50/p95/max per page. Needs a fresh OCR run. |
| 5 | **`cropped_edge` is unreliable** | Set on only 39.5% of cut test pages (71.8% on dev). | `quality.py` edge-cut detector; tune on dev. |
| 6 | **Document date is not scored** | Only `shipped_on_board_date` is labelled as a field; the date line on every document is printed but not labelled. | Record it as a field in the generator (new labels → new evaluation version). |
| 7 | **Open questions for Ragab** | Q1–Q6 in spec section 12 (warning rule, default languages, DPI, `occluded` vs `unreadable_region` on coloured areas). | Answers go into `docs/implementation_rulings.md`. |

v0.8 splits a line at table-cell gaps (box recall 66.8% -> 88.3% on held-out). A block is still a run of text on one
row, not an interpreted table cell, as the handoff asks.

## 7. Repository facts

- Branches: `feat/v1.0-real-world-eval` (current, v1.0), `feat/v0.9-critical-reliability` (v0.9), `feat/trade-reliability` (v0.8), `feat/low-confidence` (v0.7), `feat/field-validation` (v0.6), `feat/eval-reporting` (v0.5), `feat/handoff-0.1` (v0.4), `feat/ocr-component` (earlier).
- Tags: `v0.2-fields` (field extraction, superseded), `v0.3-ocr-only`, `v0.4-eval-metrics`, `v0.5-eval-report`, `v0.6-field-validation`, `v0.7-low-confidence`, `v0.8-trade-reliability`, `v0.9-frozen-config`, `v0.9-critical-reliability`, `v1.0-real-world-eval`, `v1.0-handoff` (current).
- `eval/` (the generated dataset, about 230 MB) is git-ignored; rebuild it with `evaluate --build eval/ocr`.
- `reports/synthetic-<split>/` holds the v0.9 synthetic reports for dev (validation), the old test split and
  held-out 3 (the independent held-out set): Markdown, JSON and CSVs. v1.0 behaves identically, so they are also
  the v1.0 synthetic results. Held-out 3 is rebuilt with
  `python -m globiq_ocr.cli evaluate --build eval/ocr_holdout3 --split holdout --seeds 31,32,33`.
- Older reports and change logs (v0.3–v0.8), the v0.8 audit, held-out 1 and 2 reports, and the large raw score
  files are no longer in the working tree. They are in the git history (`git show <tag>:<path>`), and an
  evaluation run writes the score files again.
- `reports/realworld_selfcheck/` holds the v1.0 SYNTHETIC self-check reports (dev, held-out 3, v0.9 vs v1.0
  comparison). They check the tooling and are not real-world results.
- Real datasets live outside the repository: they contain confidential document data, and so do their run
  reports. Originals are read-only; on Windows, clear the read-only attribute before deleting a dataset.
- `fonts/` is part of the evaluation's determinism. Do not replace the files; `tests/test_fonts.py` checks them.
- `handoff_spec/` is Ragab's package, unchanged (`CHECKSUMS.sha256`). `handoff_spec/incoming/` holds our responses to
  his samples.
