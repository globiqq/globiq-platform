# Trade-document reliability: Phase 1 audit (v0.7 → v0.8)

Scope: the OCR-only component (handoff 0.1). Everything below was measured on the **synthetic development split**
(families 1–3, 408 documents, 429 pages) unless stated. No real trade documents exist in this project, so none of these
numbers say anything about real-world accuracy (section 6).

## 1. Architecture as reviewed (v0.7)

```
page image ─► assess_page (blur, skew, contrast, occlusion, edge cut)
           ─► prepare: orientation, deskew, upscale (2× at ≤170 dpi)  → pass A image (gray)
                                                                     → pass B image (background flattened, rulings removed)
           ─► Tesseract LSTM, psm 11, on A and B  → words (text, conf, box)
           ─► build_lines: rows by vertical overlap; a row is split where the gap > GAP_SPLIT (2.5) × median word height
           ─► primary pass = B if B's confident characters > 1.1 × A's, else A (whole page)
           ─► blocks = primary lines only; low_confidence if min word conf < 80, the other pass disagrees,
              or a text-shape check fires; occluded if the line meets a confirmed occlusion
           ─► handoff 0.1 response (text exactly as read, bbox, min word confidence, flags)
field_validation.validate(field_type, text)  — used by the NLP side after extraction; never changes the response
```

## 2. Where the critical-value errors come from (dev, v0.7)

772 visible critical values were wrong or missing (of 9,066 visible):

| Kind of error | Count | Main condition |
|---|---:|---|
| Separator lost or changed (`51.41` → `5141`) | 304 | blur 232, photo 64 |
| Digits or letters misread | 202 | blur 165 |
| Missing: no OCR line covers the value | 187 | blur 103, photo 62 |
| Space inserted or removed | 30 | blur 21 |
| Look-alike only (O/0, I/1, …) | 26 | spread over all conditions |
| Truncated / partly read | 23 | blur |

**703 of 772 (91%) are on blurred or phone-photo pages.** On clean, rotated, skewed, noisy, low-resolution, stamped and
cropped pages the critical errors are 5–9 per condition. Viewing a blurred crop shows why: at σ = 2 px the decimal
point of `51.41` is a faint grey smear between two digits; Tesseract on the unsharpened image drops it.

Detection (box) errors: 6,241 printed strings sat inside 2,496 merged blocks. Table cells are printed about
1.25 line heights apart, which is about 1.7 *word* heights; `GAP_SPLIT = 2.5` joins them.

## 3. Problem → root cause → component → proposed change → metric

| # | Problem | Root cause (measured) | Component | Proposed change | Verification metric |
|---|---|---|---|---|---|
| P1 | Critical values wrong on blurred / photo pages (91% of critical errors) | Tesseract reads blurred strokes poorly; the two existing passes are both unsharpened | `page_ocr.read_page`, `preprocess` | On pages flagged `blurry` only: two extra passes on unsharp-masked images; the stronger sharpening is primary, the other is the agreement check | critical exact, line CER, per-condition tables |
| P2 | Box F1 0.77; 32% of strings in merged blocks; table cells merged | `GAP_SPLIT = 2.5` word heights is wider than a table-cell gap (≈1.7) | `layout.build_lines` | `GAP_SPLIT = 1.2`, from the measured gap distributions (section 4) | box P/R/F1, merged blocks, fragmented items |
| P3 | Lines missing when the primary pass reads nothing in a region (photo corners, faint areas) | Only the primary pass's lines become blocks | `page_ocr.read_page` | Add a line from another pass when no primary line overlaps it and it has a confident word | text coverage, critical "missing", spurious blocks |
| P4 | A format-valid value is treated as usable; `corrected` reads as accepted | `Result.accepted` is true for `valid` and `corrected`; no decision layer | `field_validation` | New `review()` → accepted / needs_review / rejected with raw value, extracted value, validation status, all reasons, confidence, source box, page | critical warning recall/precision, accepted-value accuracy, auto-accept rate |
| P5 | Critical warning recall 83.6% (dev) / 65.8% (test) | `low_confidence` is a line signal; nothing combines page state, confidence, validation | `review()` policy | Accept only if valid as printed AND line not flagged AND confidence ≥ threshold AND page not blurry (final policy, chosen on dev: `docs/REVIEW_DECISIONS.md`) | same as P4 |
| P6 | No confidence intervals; no per-field decision tables; test split already seen several times | Evaluation gaps | `evaluation/` | Wilson intervals; document-level bootstrap for CER; decision tables per field / document type / condition; a new untouched held-out split | report sections |
| P7 | Reading-order and table-cell quality not reported | Not measured | `evaluation/` | Reading-order: share of correctly ordered adjacent pairs of matched strings; table cells: share of table-cell strings that are their own exact block | new report rows |

## 4. Evidence for each change (dev only), with expected benefit and regression risk

Offline replay: both passes' words were recorded once for every dev page; the post-OCR steps were replayed with the
production functions. The replay reproduces the saved v0.7 responses exactly (429/429 pages).

**P2 — line gap.** Gap between adjacent words of one row, in median word heights:
within one printed string p99 = 0.78 (blur max 0.88, photo 0.91, skew 0.97); between strings p5 = 1.40
(blur 0.73, photo 0.75). Splitting at:

| GAP_SPLIT | box F1 | merged blocks | fragmented items | exact blocks | warning P / R |
|---:|---:|---:|---:|---:|---:|
| 2.5 (v0.7) | 0.773 | 2,496 | 61 | 92.66% | 0.601 / 0.729 |
| 1.5 | 0.948 | 385 | 63 | 93.90% | 0.601 / 0.742 |
| **1.2** | **0.954** | **320** | **67** | **93.74%** | **0.602 / 0.732** |
| 1.0 | 0.963 | 202 | 67 | 93.60% | 0.598 / 0.724 |
| 0.8 | 0.962 | 117 | 176 | 92.92% | 0.592 / 0.675 |

Chosen 1.2, not 1.0: it keeps a margin above the largest within-string gap seen on degraded pages (0.97).
*Expected benefit:* box F1 +0.18; critical values unchanged (they are scored inside the covering line).
*Regression risk:* text with unusually wide word spacing (justified text, letter-spaced headings) can be split
into several blocks; text is unchanged, only block boundaries move. Order CER is unchanged (3.16%).

**P1 — sharpened passes on blurry pages.** 75 dev pages are flagged `blurry` (38/39 blur, 37/39 photo, 0 elsewhere).
Unsharp mask on the upscaled grey image, `g + a·(g − Gaussian(g, σ))`, σ in prepared pixels:

| primary pass on blurry pages | line CER | critical exact (blurry pages) |
|---|---:|---:|
| v0.7 (A or B, v0.7 lines) | 10.8% | 58.1% |
| A or B, with P2 + P3 | 6.6% | 65.5% |
| σ = 2·upscale, a = 1 | 1.6% | 87.8% |
| σ = 3·upscale, a = 2 | 1.4% | 89.1% |
| σ = 2·upscale, a = 2 | 1.1% | 92.5% |
| σ = 2·upscale, a = 3 | 1.0% | 94.2% |
| **σ = 1.5·upscale, a = 3** | **1.3%** | **95.2%** |

(Rows below the first two: sharpened primary with P2 and P3 applied, agreement pass = A.) Every setting tried gives a large gain, so the gain does not depend on
matching the synthetic blur exactly. Chosen: primary σ = 1.5·upscale, a = 3; agreement pass σ = 2·upscale, a = 2
(the pair with the best warning recall among the high-accuracy primaries).
*Expected benefit:* critical exact on blurred pages from ~35% to ~90%, on photos from ~81% to ~95%.
*Regression risk:* only pages flagged `blurry` are affected; a page wrongly flagged blurry gets sharpened text,
which can add noise. Sharpening can wipe out text in dark photo corners — which P3 covers. Two extra Tesseract
passes on blurry pages (about +1.5–3 s per blurry page). Real-world blur (motion, defocus) is not Gaussian:
unverified.

**P3 — fill from other passes.** All dev pages, GAP 1.2: text coverage 97.9% → 99.3%, critical values with no
covering line 187 → 67, line CER 2.66% → 1.92%, spurious blocks 164 → 195. Filled lines are not flagged for being
filled (flagging them: warning recall +1.1 points for precision −8.6 points); they keep the usual flags.
*Regression risk:* a few more spurious blocks (stamps, noise read by one pass).

**P1+P2+P3 together (dev, replay; confirmed by the full run):** line CER 2.73% → 1.21%, normalized WER 6.19% →
2.75%, exact blocks 92.7% → 98.1%, box F1 0.773 → 0.980, critical exact 91.5% → 98.3%. The line-level
`low_confidence` rates fall (recall 72.9% → 47.4%, precision 60.1% → 30.4%) although the counts improve (wrong lines
not flagged 306 → 189, false flags 548 → 390): most errors the flag used to catch are gone.

**P4/P5 — review decisions.** No change to OCR output. The policy thresholds (confidence, which page flags) are
chosen on dev after P1–P3 and frozen before any held-out run.
*Regression risk:* none for the OCR response; for the NLP side, more values go to review than "accepted" did before.

## 5. Prioritized plan

1. P2 line gap, P3 fill, P1 blurry-page passes (one change set in `page_ocr` / `layout`; regression tests for each).
2. P4/P5 review decisions in `field_validation`, evaluated per field, document type and condition.
3. P6/P7 evaluation additions (intervals, decision tables, reading order, table cells, held-out split).
4. Full dev run → policy frozen → old test split → new held-out split, each run once.
5. Production-readiness report.

## 6. What this audit cannot establish

Every number here is from synthetic documents produced by this project's own generator and degraded by its own
damage functions. They are useful for comparing versions of the pipeline. They are not evidence of accuracy on
real scanned or photographed trade documents.

## 7. Addendum after the first test-split run

The first v0.8 run on the old test split showed one regression the dev split could not show: layout family 5 uses
word spaces of about 1.25 word heights, so the fixed 1.2 gap cut its lines into single words (clean-page CER 0.4% →
10.3%). The line threshold is now max(1.2 × median word height, 2.5 × the page's 25th-percentile word gap). This is
neutral on dev and fixed the regression on the old test split. Because the fix was prompted by the old test split,
that split is no longer an independent measurement; the held-out split (families 4–6, unused seeds) is.
Results: `docs/RELIABILITY_RESULTS.md`.
