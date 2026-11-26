# Changes in v0.8 — trade-document reliability

Branch `feat/trade-reliability`, tag `v0.8-trade-reliability`. Results: `docs/RELIABILITY_RESULTS.md`.
Audit and reasons for each change: `docs/RELIABILITY_AUDIT.md`. Readiness: `docs/PRODUCTION_READINESS.md`.

## OCR pipeline (`page_ocr.py`, `layout.py`, `config.py`)

| Change | Why | Switch |
|---|---|---|
| Line split at max(1.2 × median word height, 2.5 × the page's typical word space) (was 2.5 × height) | table cells were merged into one block (box F1 0.77); the spacing term keeps widely spaced fonts in one piece | `Thresholds.line_gap_split` |
| Two extra Tesseract passes on unsharp-masked copies of pages assessed `blurry`; the first is the primary reading, the second the agreement check | 91% of critical errors were on blurred / photographed pages | `Thresholds.sharpen_blurry` |
| A line another pass read where the primary pass read nothing is added, text as read | lines lost in dark photo corners and faint areas | `Thresholds.fill_from_other_passes` |
| `read_page` split into recognition passes + `assemble_blocks()` | block assembly can be tested and replayed without Tesseract | — |

Text is never corrected, normalized or reconstructed: every block's text is one pass's reading of that place.
The handoff 0.1 response format is unchanged; only the `engine.low_confidence_rule` text describes the blurry-page
check. Time: two more Tesseract passes on blurry pages only.

## Review decisions (`field_validation/review.py`) — new API, additive

`review()` / `review_block_value()` → `accepted` / `needs_review` / `rejected`, keeping raw value, extracted value,
validation status, all reasons, confidence, source box and page. A format or checksum pass alone never accepts a
value; a correction is never auto-accepted; ambiguous readings need review. `validate()` and `Result.accepted` are
unchanged. See `docs/REVIEW_DECISIONS.md`.

## Evaluation

- Review-decision tables per field, category, document type and condition (value level and transcription level).
- Document-level bootstrap 95% intervals for the headline metrics; Wilson intervals in the decision table.
- Reading-order accuracy; table-cell exact-block rate.
- Held-out split: `evaluate --build eval/ocr_holdout --split holdout`, then `evaluate --data eval/ocr_holdout --split holdout`.

## Tests

231 tests (v0.7) → 287: review rules, decision evaluation, block assembly and fill, blurry-page passes,
line splitting (table cells, wide spacing), reading order, intervals, and an end-to-end blurred-page regression test
(decimal points and thousands separators read correctly). No test was removed.

## Dependencies

None added.
