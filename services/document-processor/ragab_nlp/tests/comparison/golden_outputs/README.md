# Golden Output files for the comparison tests

These eleven `*.07_output.json` files are **real Stage 07 (`out-0.1`) results**: the synthetic fixture PDFs in `evaluation/comparison_fixtures/pdfs/` (same names) were run through the seven
unchanged stages by `evaluation/comparison_fixtures/run_fixture_pipeline.py`, and the resulting `07_output.json` was copied here byte for byte. They are test inputs, not comparison results.

* All documents are **synthetic** (invented names, numbers and amounts); they say nothing about real-world accuracy.
* `REFUSED_DEMO_D` is the existing safe-refusal demo PDF: the classifier refuses it (`not_processed`) and the refusal is preserved.
* `grn_missing_cell` and `so_missing_cell` contain a deliberately incomplete table row (an empty cell): Extraction marks the row ambiguous.
* `test_e2e_pipeline.py` re-runs the real stages on the PDFs and checks that the `output_id` of `grn_base` still equals the golden file, so a stale golden file is detected.
* To regenerate (only after an intended change of a stage): delete `evaluation/results/comparison/stage_outputs/`, run `build_fixtures.py` and `run_fixture_pipeline.py`, copy the files again and review the diff.
