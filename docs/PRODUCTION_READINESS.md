# Production readiness — Globiq OCR component v0.8

## Verdict

**Unattended production use is not justified.** There is no evidence from real documents: every result in this
project comes from synthetic documents produced and damaged by our own code. Even on that data, v0.8 misses five of
the seven engineering targets on the held-out split, including the two that matter most for trade documents
(critical exact transcription 91.4% vs 99%; critical warning recall 97.2% vs 99%).

What v0.8 can support today: **assisted use with mandatory human review**. OCR output goes to the NLP side;
every critical value passes through `field_validation.review`; a person checks `needs_review` and `rejected`
values against the page image. On the held-out set, 0.25% of auto-accepted critical values were wrong (17 of
6,884). That rate is not known for real documents.

## Evidence we have

| question | evidence | strength |
|---|---|---|
| Does v0.8 read synthetic trade documents better than v0.7? | Held-out split, scored once: line CER 2.63% → 1.00%, box F1 0.756 → 0.917, critical exact 85.1% → 91.4% (`docs/RELIABILITY_RESULTS.md`) | good, for this generator |
| Is every change explained, tested and reversible? | `docs/RELIABILITY_AUDIT.md`; 288 tests; each change has a `Thresholds` switch | good |
| Does the OCR return text as read, never corrected? | blocks hold one pass's reading; tests for fill, review and text-shape flags check text is unchanged | good |
| Does the review layer avoid accepting wrong critical values? | held-out: 17 of 601 wrong values auto-accepted (97.2% caught) | moderate; one known gap (below) |
| Robust to real scans, phone photos, fonts, languages, stamps? | **none** | **missing** |
| Calibrated confidence? | Tesseract confidence is not a probability; thresholds chosen on synthetic dev | **missing** |

## Known gaps, most serious first

1. **No real-document evaluation.** Ragab's sample inputs have no ground truth. Needed: at least a few hundred
   labelled pages of real invoices, packing lists, B/Ls and POs (scans and phone photos) that were never used for
   tuning, with exact field values. Until then, no number here describes production accuracy.
2. **Silent decimal loss in measures.** 15 of the 17 silent errors on held-out are volumes like `1.54` read as
   `154`: well formed, so neither the format check nor the line confidence objects. Mitigation for the NLP side
   now: pass `decimals` for measures when the document's other values of the same field show decimals; treat a
   value without decimals in such a column as `needs_review`. Not yet built or measured.
3. **Blur.** Sharpening raised blurred-page critical accuracy from 31% to 72% on held-out, but 72% is far from
   usable. Every critical value on a blurry page goes to review. Real blur (motion, defocus, compression) is not the
   Gaussian blur of the synthetic set.
3b. **Sharpening on photographed pages unlike the generator's.** On Ragab's three sample documents that have a blurry page
   (photographs with a dark surround, no ground truth), v0.8 returns 113, 200 and 263 blocks where v0.7 returned
   36, 72 and 59. The extra blocks are mostly short fragments in the dark border and textured areas, amplified by sharpening
   and added by the fill step. 90% of the v0.8 blocks in these documents are flagged `low_confidence`, but there are
   also 51 unflagged blocks against 29 in v0.7, and nobody knows whether their text is right. The synthetic `photo`
   condition does not reproduce this. Mitigations to measure on real documents: use the sharpened reading only when
   it reads more confident text than passes A/B (the v0.7 strength rule), and add a filled line only with several
   confident characters. Switches available now: `Thresholds(sharpen_blurry=False)` and
   `Thresholds(fill_from_other_passes=False)`.
4. **Review burden.** 24% of critical values go to review (warning precision 26.6%). Most of these are
   correct values on blurry pages. Lowering the burden means trusting sharpened readings, which has not been shown
   to be safe.
5. **Line-level `low_confidence`.** Recall 52% and precision 49% on held-out. It is useful as one signal but cannot
   be relied on alone.
6. **Layout.** Widely spaced fonts were split into words until the spacing term was added. That term was prompted by
   the old test split and confirmed only on the held-out split, which has the same three layout families. Other
   layouts (multi-column, rotated text, handwriting) are untested.
7. **Space errors and HS-code dots** (family 5): extra or missing spaces are the most frequent remaining error.
   They are mostly caught or harmless (same canonical value), but the transcription is not exact.

## Operational facts (synthetic held-out, 2-core container)

- Time per page: median 2.6 s, p95 5.1 s; blurry pages run 4 Tesseract passes instead of 2. Page timeout 60 s.
- Peak memory: about 260 MB per worker.
- Offline, CPU only, no new dependencies in v0.8. Document text is never logged or stored by the component.

## Before production, in order

1. Collect and label a real-document test set (scans and photos, all four document types), kept apart from any tuning.
2. Run `evaluate --source real` on it. Re-check `ACCEPT_CONFIDENCE`, `REVIEW_PAGE_FLAGS` and the sharpening settings
   on a separate real development set, not on the test set.
3. Close gap 2 (measure decimals) on the NLP side and measure it.
4. Define the review workflow: who checks `needs_review` / `rejected` values, against which image region
   (`source_box`), and how the corrections are recorded for later measurement.
5. Agree a go/no-go threshold with the team, based on the real-document silent-error rate and its interval.
