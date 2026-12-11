# Testing and acceptance report

Runs on 2026-12-10, Windows 11, Python 3.14.6 (Anaconda), openpyxl 3.1.5, Node 24.14.1, headless Google Chrome. Every number below comes from an actual run on this machine. No predetermined result replaced an engine execution: the UI fixtures were written by `make_xl_ui_fixtures.py` from a real server + engine run on the genuine synthetic `.xlsx` files.

## Results

| Suite | Command (see LOCAL_WORKFLOW_GUIDE.md §8) | Result |
|---|---|---|
| Engine: intake, normalization, formulas, mapping, reconciliation, evidence, determinism, fixtures | `unittest discover -s excel_reconciliation/tests` | **57 / 57 passed** |
| Local server, Excel routes (golden path via uploads, boundaries, tamper, delete, TTL, engine boundary) | `test_excel_flow.py` | **11 / 11 passed** |
| Existing local agent security and boundaries (now also scanning `excel_flow.py`, `excel_worker.py`) | `test_security_and_boundaries.py` | **33 / 33 passed** |
| Existing PDF end-to-end (real seven NLP stages + Stage 08, 14 scenarios) | `test_workflow_e2e.py` | **21 passed, 1 skipped** (the gated full sweep, as before) |
| Existing ragab_nlp suite | `pytest ragab_nlp` | **1073 passed, 1 failed, 1 skipped** — the failure is the pre-existing Stage 08 snapshot test (`test_the_seven_stages_and_their_configuration_are_unchanged`), deferred by the Founder; no ragab_nlp file was changed |
| Web: Excel client, view model, components | `node --test tests/excel/*.test.mjs` | **37 / 37 passed** |
| Web: existing local + review tests | `node --test tests/local/*.test.mjs tests/review/*.test.mjs` | **98 passed, 11 failed — identical on unmodified `origin/main` (2cd0674)**: `useTheme must be used inside <ThemeProvider>`, introduced by PR #89 (shared components now need the theme context that these page-level tests do not provide). Not caused and not changed by this work. |
| Web build | `npx vite build` | **passed** (the existing > 500 kB chunk warning remains) |
| Type checks | — | **not available**: the web app has no TypeScript or type checker configured; the build is the only static check |
| Real browser golden path | `browser_excel_e2e.py` | **24 / 24 checks passed**, no console errors — see `evidence/browser/browser_checks.json` and screenshots |

## Coverage of the required scenarios

| Requirement | Where verified |
|---|---|
| ≥ 300 rows each | A 313 data rows, B 310 (`test_inputs_are_genuine_300_row_workbooks`) |
| Matching and reordered items | `test_reordered_rows_still_match` (same code on different rows; 300 in both) |
| Missing item codes | `test_missing_items_both_directions`, key variant as possible explanation only |
| Duplicate rows | `test_duplicates_are_ambiguous_and_not_compared` |
| Changed quantities / unit costs / financial differences | `test_changed_po_quantities_signed_b_minus_a`, `test_changed_unit_costs_and_financial_differences`, `test_financial_totals_separate_positive_and_negative` |
| Unresolved currency and unit | `test_unresolved_currency_withholds_financial_conclusions`, `test_different_currencies_are_not_comparable`, `test_units_declared_different_…` |
| Dated returns with reasons | `test_returns_keep_recorded_reasons_and_are_not_netted`, `test_returns_recorded_twice_…`, timeline in UI tests and browser |
| Received vs scheduled ambiguity | `test_received_versus_scheduled_ambiguity` (unresolved dated columns → AMBIGUOUS, no mismatch), `test_scheduled_quantities_explained_as_possible_only` |
| Formula / cached-value ambiguity | `test_formula_and_cached_value_cases` (stale cache, no cache, error cell, typed amount) |
| Invalid workbook input; malicious or unsupported structures | `IntakeRefusals` (empty, size, OLE/encrypted, not ZIP, truncated, no workbook part, `../` member, macros ×2, DTD/entity ×2, ZIP bomb ×2, too many sheets/rows, external links, no content in messages); server: PDF bytes and a macro workbook refused at inspection |
| Workbook hash binding | `test_hash_binding_rejects_tampered_bytes`, server `test_tampered_source_or_snapshot_makes_evidence_unavailable` |
| Exact cell evidence | `test_every_reference_verified_by_independent_reparse` (616/616), `test_primary_cells_resolve_with_openpyxl` |
| Source highlight correctness | `test_highlight_points_at_the_item_row_of_the_right_column`; UI "only verified mismatch cells"; browser: highlighted `E12=48` / `F3=60` equal the evidence |
| Report determinism | `test_same_inputs_same_digest_and_same_report_bytes`; server digest equals a direct engine run |
| Upload boundary protection | `test_upload_boundary` (415, 413/400, empty, Host, Origin, path in label), `test_attestation_and_source_validation`, client id validation |
| File cleanup and run deletion | `test_delete_and_cleanup`, `test_expiry_and_startup_purge`; browser delete via UI → 404 |
| Existing PDF workflow regression | rows above; browser: PDF start page renders its form |
| Frontend review and evidence navigation | `excelComponents.test.mjs` (acceptance criteria 1–7), browser checks |

## Refinement acceptance criteria (discrepancy-first viewer)

| # | Criterion | Evidence |
|---|---|---|
| 1 | Default view focuses on discrepancies | navigator renders exactly the 105 findings; matching values only in their own tab, loaded on request |
| 2 | Matching cells are not highlighted | no finding has status MATCH; UI and browser: matched view has no highlight class |
| 3 | Differences calculated from actual source values | UI test checks B − A against the values; browser compares UI values with the agent's result |
| 4 | Every highlighted cell resolves to its worksheet location | only `verified` refs highlighted; 616/616 re-parse check; browser compares cell + value |
| 5 | Recorded reasons and possible explanations distinguishable | distinct classes in UI tests; browser computed styles differ (solid gold vs dashed blue) |
| 6 | Unknown reasons reported honestly | `test_unknown_reasons_are_reported_honestly`, UI test |
| 7 | Selecting a finding navigates to the correct rows | UI test (focus rows contain the item rows), browser (focused rows in both panes) |
| 8 | Automated frontend and integration tests verify these | the suites above |
| 9 | Existing PDF evidence behaviour unchanged | no PDF evidence file changed; PDF suites as above |

## Synthetic golden run (CLI and browser, identical engine output)

105 findings: missing item 21, duplicate 2, quantity mismatch 13, financial difference 17, outstanding difference 36, returns/exceptions 8, calculation check 2, missing/ambiguous data 6. 1,490 comparisons (1,420 MATCH). PO amount differences in XTS: +3384.6 (6 items), −1282 (6 items). 616 / 616 references verified. Digest of the CLI demo: see `evidence/golden_run/cli_demo_output.txt`. The browser run uses a slightly different mapping (column A left unresolved; identity typed / confirmed through the form) and produced the same headline counts.

## Not verified

Real company workbooks (not processed, by policy), Excel files produced by other spreadsheet applications beyond the openpyxl-readable OOXML used here, browsers other than Chrome, the Founder's manual run, and anything involving the Backend or PostgreSQL.
