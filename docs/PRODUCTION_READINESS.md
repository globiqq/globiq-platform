# Production readiness — Globiq OCR component v0.9

## Verdict

| Use | v0.9 | Why |
|---|---|---|
| Controlled testing (team, pilots, labelled samples) | **Suitable** | Behaviour is explained, switchable and traceable; every critical value comes with a decision and its reasons |
| Human-reviewed trade-document processing | **Suitable, with mandatory review of every `needs_review` and `rejected` critical value** | On the independent synthetic held-out set, 1 of 512 wrong critical values was auto-accepted; real-document error rates are unknown |
| Partially automated processing (auto-accepting `accepted` values) | **Not justified** | Only synthetic evidence. The auto-accept rule has not been measured on a single real document |
| Unattended production processing | **Not justified** | No real-document evidence; 5 of 7 engineering targets missed even on synthetic data |

The deployment recommendation is unchanged from v0.8. A person reviews critical values until representative,
labelled real documents support a different policy.

## What v0.9 changed in the evidence (synthetic)

| Held-out 3 (seeds 31–33, independent, scored once) | v0.8 | v0.9 |
|---|---:|---:|
| Wrong critical values auto-accepted (silent errors) | 4 | **1** |
| Critical warning recall | 99.22% | 99.80% (511/512; Wilson 98.9–99.97%) |
| Correct critical values sent to review | 1,580 | 1,583 |
| Critical exact transcription | 91.87% | 91.87% |
| Critical values whose OCR reading changed | — | 0 of 9,316 |
| Line CER | 1.14% | 1.14% |

On held-out 1 (seeds 11–13, not independent: it identified the CBM problem), silent errors went from 17 to 0. On
held-out 2 (seeds 21–23, not independent: seen with the first frozen version), they went from 1 to 0. Full tables:
`docs/RELIABILITY_RESULTS_v0.9.md`.

## Known gaps, most serious first

1. **No real-document evaluation.** Every number comes from documents generated and damaged by this project's own
   code. Needed: labelled real invoices, packing lists, B/Ls and POs (scans and phone photos), split into a real
   development set (for thresholds) and a real test set that is never tuned on.
2. **Confident digit misreads outside invoice lines.** The remaining held-out 3 silent error is a net weight
   printed `2,575.87`, read `2,975.87`: a well-formed value in a well-formed column. Invoice lines are now protected
   by quantity × unit price = amount. Packing-list and B/L columns have no such check, because the printed column
   totals in the synthetic data are random and the check cannot be evaluated here. On real documents, a column-total
   check (Σ items = printed total) should be the next safeguard.
3. **Review burden.** About 22% of critical values go to review (warning precision about 24%). Most of them are
   correct values on blurry pages, which the blurry-page rule sends to review (Stage 3 analysis). No other signal
   currently separates the few wrong values on those pages. Lowering the burden needs a per-value multi-pass
   agreement signal, measured on real blurred photographs.
4. **Photographed pages.** On Ragab's samples, sharpening produces many fragment blocks. v0.9 stops isolated
   letters from being filled, but the sharpened reading still dominates. `Thresholds(sharpen_gate=True)` removed
   most fragments on two of the three samples, but it lowered amount, quantity and unit-price reading on synthetic
   blurred pages, so it is off by default. Decide it on labelled real photographs.
5. **Synthetic blur.** Critical accuracy on blurred pages is still far from usable (every value there goes to review).
6. **Space errors, HS-code dots, IBAN look-alikes** remain the most frequent transcription errors. Most are caught
   or harmless (same canonical value), but the transcription is not exact.

## Supporting a real-document workflow

- `evaluate --source real` scores labelled real documents with the same metrics (`docs/EVALUATION_METRICS.md`).
- Keep two real sets: a development set for thresholds (`ACCEPT_CONFIDENCE`, `REVIEW_PAGE_FLAGS`, the sharpening
  and fill switches), and a test set scored once per version.
- `run --trace` records which OCR pass read each block, so review corrections can be tied to the pass and
  preprocessing that produced them.
- For the NLP side, pass `FieldContext` with the column's values, the unit and any declared format. Run
  `consistency.line_item_checks` on invoice lines before calling `review()`.

## Operational facts (synthetic held-out 3, 2-core container)

- Time per page: median 2.8 s, p95 5.4 s. Blurry pages run 4 Tesseract passes. Page timeout 60 s.
- Peak memory: about 260 MB per worker. Offline, CPU only, no new dependencies in v0.9.
- Document text is never logged; `ocr_trace.json` holds block ids and pass names only.

## Before production, in order

1. Collect and label the real development and test sets.
2. Re-check the review policy and the sharpening and fill switches on the real development set.
3. Add a column-total check for packages, weights and volumes, and measure it on real documents.
4. Define the review workflow: who checks values, against which image region (`source_box`), and how the corrections
   are recorded for later measurement.
5. Agree a go/no-go threshold based on the real-document silent-error rate and its interval.
