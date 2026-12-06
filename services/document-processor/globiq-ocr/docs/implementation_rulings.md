# Implementation rulings (v0.3, v0.4, v0.7, v0.8, v0.9)

Choices made where the handoff spec or the brief left one open, each with what it costs if wrong. v0.2 rulings are kept
under the git tag `v0.2-fields`.

- **`low_confidence` = lowest word confidence < 80, or the second pass reads different text at the same place.** The
  handoff allows any engine-specific rule if it is written down. Disagreement catches errors that Tesseract is confident
  about: on the development set it raises errors caught from 58.5% to 69.0%. Cost if wrong: flag precision drops from
  66.5% to 58.7% (more flagged lines that are actually right); Ragab can ask for confidence only (Q1).
- **Line confidence = lowest word confidence.** One number per line is required; the weakest word is the honest one.
  Cost if wrong: naming only; the semantics text says so.
- **Default languages eng+fra when the request has no hint.** Ragab's samples may be French. Cost if wrong: +0.03
  points CER on English pages.
- **`unreadable_region` on pages only, never on blocks.** Unread ink has no line block to carry it. Cost if wrong: Ragab
  cannot locate the unread part from the flag alone (Q3).
- **Reading order is visual rows only.** The handoff forbids inferring tables or columns. Cost if wrong: two-column text is
  interleaved; boxes allow re-ordering on Ragab's side.
- **`confidence_semantics` / `low_confidence_rule` set to `null` when no block has a confidence / no block is flagged.**
  Handoff section 7. Cost if wrong: none (validator accepts both).
- **Blur cut at 4.5 px median letter-edge width at 150 DPI.** Clean and noisy pages measure 2–3.2 px, blur σ = 2 px
  measures 5.8 px or more at every font size, and Ragab's mildly soft but readable sample (d_f3be19b4e2a3) measures 4.2 px.
  Blur up to σ = 1.5 px at 150 DPI still reads perfectly but measures about 5 px, so the flag means "visibly soft", not
  "unreadable". Cost if wrong: Ragab may want the flag only when reading is affected.
- **The old 300-DPI blur test moved from σ = 3 to σ = 4.** σ = 3 at 300 DPI equals σ = 1.5 at 150 DPI, which reads
  perfectly and now measures just under the cut. σ = 4 equals σ = 2 at 150 DPI, where reading breaks. Cost if wrong: a
  moderately soft 300-DPI page is not flagged.
- **Perspective correction only when the whole sheet is visible on a plain background.** On Ragab's camera-style samples
  the detected outline would have cut away a dark sidebar, a footer or a corner. Losing text is worse than reading a
  tilted page. Cost if wrong: photographed pages that run off the image are read without straightening (deskew still runs).
- **Heavily shaded photos are not straightened.** A test for strong uneven lighting was dropped. With the light falling
  off by more than about half, the darkest corner of the sheet is darker than the cut and the outline is rejected (safe
  result: deskew only). Cost if wrong: such photos read worse than they could.
- **Dark areas are inverted in pass B only when they contain light print.** Plain table, shadow and the white fill added
  by deskew are excluded with a mask of real image pixels. Cost if wrong: light text on a dark area thinner than the
  detection size stays unread in pass B (pass A still reads it).
- **An "upright" OSD answer with confidence < 1.0 is double-checked for upside-down only (not 90°/270°).** 180° is the
  miss seen in testing. About a third of upright pages trigger the check (about 0.8 s each); none was turned wrongly in
  53 checked pages. Cost if wrong: a sideways page with an unsure OSD answer is missed.
- **Temp-folder test uses its own temporary root.** Other processes on the machine use /tmp at the same time. Cost if
  wrong: none.
- **Evaluation reference order and merged-line joins use the upright positions of the printed strings.** The truth for
  rotated pages was in image coordinates. Cost if wrong: none; the old numbers for rotated and skewed pages were wrong.

## v0.4 — evaluation rulings

Choices made in the metric revision where the audit request left one open. None of them changes the OCR output.

- **Box matching: one-to-one greedy by descending IoU, threshold 0.5.** This is the PASCAL VOC / COCO convention and is
  deterministic. Cost if wrong: Hungarian matching could add a handful of matches on crowded lines; recall would move by
  well under a point.
- **Merged block = a block covering ≥ 50% of the area of two or more printed strings.** Reported separately rather than
  scored as correct, because the handoff asks for lines, not cells. Cost if wrong: the merged count shifts with the
  threshold; precision, recall and F1 do not depend on it.
- **A block over occluded or cut text only is ignored (neither true nor false positive).** That text is excluded from
  the reference, so the block cannot be judged. Cost if wrong: counting the 60 such blocks on test as false
  positives would lower precision from 85.75% to 85.42%.
- **Field metric = exact transcription of printed values, not field extraction.** The OCR returns no fields under
  handoff 0.1. Exact means identical after collapsing whitespace runs, so a space inside an amount is an error
  (counted separately as `whitespace_only`). Cost if wrong: if Ragab's side strips internal spaces, 271 of the 1,026
  wrong critical values on test would not matter downstream.
- **Primary line CER = whitespace collapsed on both sides.** It keeps numerator and denominator consistent and still
  counts a missing space between strings. The previous definition and a whitespace-free variant are reported beside
  it.
- **Normalized WER removes only label colons and punctuation-only tokens.** Anything that can change a value (digits,
  separators, currency, case, spaces inside a value) is kept. Cost if wrong: normalized WER stays slightly
  pessimistic.
- **Leakage is reported, not fixed.** The audit request said not to change the dataset. Fixing it needs a new
  evaluation version (HANDOFF.md, open work #3).

## v0.7 — `low_confidence` rulings

- **Text-shape checks only add the flag.** The text is the handoff's "text as read"; a check that suspects an error
  can only ask for review. Cost if wrong: none to the text; a false alarm costs a review.
- **Kept only checks that fired on unflagged wrong lines on the validation split, with zero false alarms there.**
  Checks that only re-flagged already flagged lines were dropped (no benefit, more code).
- **The page's number convention needs two agreeing unambiguous numbers and a 4:1 majority.** Below that the two
  convention checks stay off, so pages with few numbers or mixed styles get no new flags. Cost if wrong: missed
  catches on number-poor pages.
- **`long_ungrouped` only on lines with two or more numbers and no letters (table rows).** On Ragab's samples a
  standalone order number (`17219`) fired; ZIP codes sit in lines with letters. Cost if wrong: a damaged amount alone
  on its line, or next to a label, is not flagged by this check.
- **`digit_in_word` (`1QF`) dropped.** It fired on every UK postcode in Ragab's samples (`EC1A 1BB`), and its
  validation catches were one recurring product name; on the test split it caught nothing. Cost if wrong: OCR errors
  of the `IQF` -> `1QF` kind are flagged only by confidence or pass disagreement.
- **No precision rule.** Every rule that removed false alarms on validation also hid real errors (best: −47 / −21).
  Revisit with real documents.

## v0.8 — trade-document reliability rulings

Each ruling: what was decided — why — what it costs if wrong.

1. **No approval gate between the audit and the changes.** The task said "do not stop"; the audit
   (`docs/RELIABILITY_AUDIT.md`, now in the git history at tag `v0.8-trade-reliability`) states the expected benefit and regression risk of every change before it was
   made, and the user was sent a progress summary. — Cost if wrong: the user would have preferred a different scope.
2. **Sharpened passes only on pages assessed `blurry`.** On dev the flag fired on 75/78 blur/photo pages and on no
   other page. — A real page wrongly assessed blurry is read from a sharpened copy (more noise); a blurred page not
   assessed blurry gets no benefit.
3. **Sharpening settings chosen on dev among six settings (σ 1–3 × upscale, amount 1–3).** All six improved blurred
   pages a lot; the pair with the best accuracy and warning recall was taken. — Synthetic blur is Gaussian; real
   motion or defocus blur is not. Unverified on real documents.
4. **Lines from another pass are added only where the primary pass read nothing**, and are not flagged for that
   alone (flagging cost 8.6 points of precision for 1.1 points of recall on dev). — A stamp or noise read by one
   pass can appear as an extra block (spurious blocks on dev 164 → 195).
5. **Review policy: confidence ≥ 80 and `blurry` pages to review, chosen on dev and frozen before the test and
   held-out runs.** — Precision of the review queue is low (about 6% on dev): every critical value on a blurry page
   goes to a person.
6. **Old test split used for diagnosis.** The first v0.8 test run showed a widely spaced font (layout family 5) cut
   into single words by the fixed 1.2 gap. The line threshold now also scales with the page's own word spacing
   (neutral on dev). Because this fix was prompted by the test split, the test split is no longer an independent
   measurement for v0.8; the held-out split is. — If more test-only problems exist, the held-out run will show them.
7. **Held-out split = layout families 4–6 with seeds 11–13**, built once into `eval/ocr_holdout/`. A first held-out
   run started automatically after the first test run; it was stopped after about 35 documents, before any score was
   computed or looked at, and its responses were deleted. — Same generator vocabulary and the same three layout
   families as the old test split: it is new data, not a new kind of document.
8. **Ambiguous readings go to review, not rejection** (`1,234` with no known convention is a valid amount under one
   convention). Decided from dev (705 false rejections without hints) before the final runs. — None for the
   convention-known scenario, which has no ambiguous readings.
9. **`Result.accepted` (v0.6) is kept unchanged for compatibility**; the new `review()` is the decision to use.
   — A consumer that keeps using `Result.accepted` still treats checksum-confirmed corrections as accepted.
10. **The v0.8 configuration was not changed after the held-out run**, although the regenerated responses for Ragab's
    sample inputs show many extra fragment blocks on their three blurry photographed pages. Changing it now would
    leave the held-out numbers describing a different configuration, or use the held-out split a second time. The
    finding is reported as a known gap with concrete mitigations and the existing switches
    (`docs/PRODUCTION_READINESS.md`, gap 3b). — Cost if wrong: Ragab receives noisier blocks on blurry photos until
    the mitigation has been measured.

## v0.9 — critical reliability rulings

1. **Context is evidence, a declaration is a rule.** Column or document precision only sends a value to review;
   only a format the caller declares (decimals, mask) makes a value invalid. — If a column convention is wrong
   (e.g. a legitimately different value), the cost is one extra review, never a rejection.
2. **The unknown-convention rule needs a unit.** Quantities use the same `measure` validator as CBM; without this,
   correct unit-less quantities went to review (found by the decision diff). — A weight or volume written without
   a unit and with no column evidence is not held to the rule.
3. **Line arithmetic flags the whole line.** A mismatch cannot tell which value is wrong. — About 9 correct values
   per split went to review with a wrong neighbour.
4. **No column-total check for packages / weights / volumes.** The synthetic printed totals are random, so the check
   could not be evaluated. — The dev package-count misread (`211` → `241`) is not caught by any rule.
5. **No change to the blurry-page review rule** although it causes most of the review burden: it alone catches
   2 (dev) / 3 (old test) wrong values that no other signal separates. — Precision stays far below the target.
6. **Sharpening gate and agreement-for-fill built but off by default; short confident numbers are filled.** The
   first frozen version had the gate on and a plain 3-character fill rule. Per-value reading diffs then showed both
   cost real readings (unit prices, quantities and amounts on blurred dev pages; short package counts and quantities
   on dev and held-out), which the task ranks first. Both were corrected and the configuration frozen again; Ragab's
   samples were only observed. — With the gate off, fragment blocks on photographed pages are only reduced, not
   removed; turning the gate on must be justified on labelled real photographs.
7. **Held-out 3 (seeds 31–33) is the independent measurement for v0.9.** Held-out 1 (seeds 11–13) drove the CBM
   work; held-out 2 (seeds 21–23) was seen with the first frozen version before the Stage 4 correction. Both are
   reported and marked not independent; the old test split remains diagnosis-used. — Same generator, same layout
   families 4–6: new values and damage, not new kinds of document.
8. **The pass identifier is reported beside the response, not in it** (`ocr_trace.json`, no text): the handoff 0.1
   schema does not allow extra block fields, and changing the schema is an interface change for the NLP side.

## v1.0 — real-world validation rulings

1. **No real data, so no real numbers.** The only materials available were UI mock-ups, Ragab's synthetic samples
   without ground truth, and the requested-fields guide, and there was no network. v1.0 builds and checks the
   infrastructure and reports real-world validation as pending. — Cost if wrong: none to the system. The baseline
   run waits for the dataset.
2. **No OCR or review change in v1.0.** The specification requires a real-world baseline first. The truncation
   finding (accepted readings at cropped edges and under stamps) is therefore reported, with a measured candidate
   rule, not implemented. — Cost if wrong: the pilot depends on the process rule in `PRODUCTION_READINESS.md`
   (check every critical value on pages flagged `cropped_edge` or `occluded`) until the rule has been tested.
3. **Critical fields follow the v1.0 list,** with any date field counting as "Date". Other validated fields
   (`package_count`, `po_number`, `bl_number`, …) are still evaluated and reported per field. — Synthetic critical
   exact differs from v0.9's figure (90.97% vs 91.87% on held-out 3) only because the set of fields differs.
4. **Requests carry no language hint by default,** as in production (Ragab's samples carry none), so OCR uses
   English + French. The annotated language is breakdown metadata; `--language-hint` sends it and is recorded. —
   An evaluation with hints would measure a configuration production does not use.
5. **Reading order is the order of the annotated lines,** not image geometry: annotators read the upright page,
   while images may be rotated, skewed or photographed. — Annotators must list lines in reading order. The guide and
   the schema say so.
6. **Review inputs never depend on annotation status.** Column and line context use every located OCR reading,
   including cells a person could not read, because in production nobody knows which those are. — In a few cases a
   correct value goes to review because a stamped neighbour's OCR text breaks the line arithmetic (10 on synthetic
   data).
7. **Synthetic hidden strings map to `unreadable`.** A string covered by a stamp or cut by a crop in the generator
   truth becomes an unreadable value or line, because a person could not read it fully. — Some covered strings may
   have been partly legible (24 complete accepted readings on dev). They count as accepted readings with nothing to
   verify against, not as errors.
8. **Held-out 3 was used once, for the evaluator self-check.** It checked that the real-document evaluator scores
   v0.9's saved responses the way the synthetic evaluator does. The ordering defect it revealed (upside-down lines)
   was an evaluator bug: fixing it made the two evaluators agree, and changed no OCR, threshold or review rule. —
   Held-out 3 is now also known for its truncation failures. Future OCR or review changes need a fresh synthetic
   held-out set, and above all the real one.
