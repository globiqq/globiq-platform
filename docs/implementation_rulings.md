# Implementation rulings (v0.3)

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
