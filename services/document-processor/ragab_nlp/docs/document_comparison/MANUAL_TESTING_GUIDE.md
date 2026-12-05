# Manual testing guide — Document Comparison 0.1 (PowerShell, step by step)

For the project owner. Status: **Implemented — Pending Owner Manual Verification**. Nothing here is accepted; the checklist [`evaluation/comparison_manual_review/OWNER_CHECKLIST.md`](../../evaluation/comparison_manual_review/OWNER_CHECKLIST.md) is left **unticked** for you. All documents are synthetic.

Every command below was executed by the assistant in Windows PowerShell 5.1 (the results quoted are those runs). Your own results go into a folder **you create** (`my_runs`); nothing shipped is overwritten. Do not use `2>&1` with `python` in PowerShell 5.1.

## Step 0 — set up (every new PowerShell window)
```powershell
cd "D:\منهج\year 4\graduation project"
$env:PYTHONIOENCODING = "utf-8"
New-Item -ItemType Directory -Force "D:\gq_tmp_cmp" | Out-Null      # the C: drive may be full; temp files go to D:
$env:TEMP = "D:\gq_tmp_cmp"; $env:TMP = "D:\gq_tmp_cmp"; $env:GQ_TMP = "D:\gq_tmp_cmp"
$mine = "ragab_nlp\evaluation\comparison_manual_review\my_runs"       # YOUR results (created by the commands below)
```

## Step 1 (M1) — the synthetic PDFs are reproducible
```powershell
python ragab_nlp\evaluation\comparison_fixtures\build_fixtures.py --check
```
Expect: `fixture PDFs byte-identical to a fresh rendering: YES (31 files)`. Look at one PDF: `ragab_nlp\evaluation\comparison_fixtures\pdfs\grn_partial.pdf` (the footer says SYNTHETIC) and its manifest `…\manifests\G04_grn_partial_receipt.json` (`"synthetic": true`, the relationship is a *trusted test-fixture assumption*, the SHA-256 of both PDFs, the *intended* result).

## Step 2 (M2) — the automated tests
```powershell
python -m pytest ragab_nlp\tests\comparison -q -p no:cacheprovider
```
Expect: `145 passed` (about 20 s; 10 of them run real PDFs through all seven stages). Then the whole suite, which proves the seven stages still behave as before:
```powershell
python -m pytest ragab_nlp\tests -q -p no:cacheprovider
```
Expect: `1075 passed` (930 existing + 145 new; about 2 minutes). Note: an existing Stage 07 test regenerates `ragab_nlp\evaluation\results\output_demo\` (known, not changed here).

## Step 3 (M4) — run the seven real stages on all fixture PDFs, into YOUR folder
```powershell
python ragab_nlp\evaluation\comparison_fixtures\run_fixture_pipeline.py --out "$mine\stage_outputs"
```
Expect: `32 document(s) run, 0 skipped, 0 with a non-zero runner exit code` (about 30 s). Each folder `$mine\stage_outputs\<doc>\` holds `01_…`–`07_output.json`, the Stage 06 evidence report and annotated PDF. `REFUSED_DEMO_D` ends `not_processed` (the classifier refuses it: that is intended and preserved).

## Step 4 (M5) — compare every case with its intended result
```powershell
python ragab_nlp\evaluation\comparison_fixtures\run_comparison_cases.py --stage-outputs "$mine\stage_outputs" --out "$mine\results"
```
Expect the last line `TALLY: {'MET': 40, 'UNJUDGED': 1}`. `MET` = the engine returned what the case was **designed** to return (not a measure of accuracy). `UNJUDGED` = `DS03alt` has no declared expectation. A `NOT_MET` line would list exactly which finding differs: report it, do not hide it. The summary is `$mine\cases_summary.md`; every case has a `.json` and a `.md` report in `$mine\results\`.

## Step 5 (M6) — read three reports (open the `.md` files)
```powershell
Get-Content "$mine\results\G01_grn_po_matched.md"   -Encoding UTF8 | more
Get-Content "$mine\results\G04_grn_partial_receipt.md" -Encoding UTF8 | more
Get-Content "$mine\results\G07_grn_other_po_reference.md" -Encoding UTF8 | more
```
Check, in each: the title says *not an approval*; section 2 shows the relationship label (**ASSUMED — synthetic test fixture … NOT verified**); the three axes are separate; sections 5–8 put findings under *matched / differed / could not be compared / needs human review*; section 9 lists an **evidence id, page and block** for every compared value.
* **G01** → *matched within checked scope*, yet `GP-03` (buyer) is listed as **not compared** (the GRN has no buyer field in Output) and qualifiers `UNITS_NOT_STATED`, `RELATIONSHIP_ASSUMED_BY_FIXTURE` appear.
* **G04** → `GP-13` **REQUIRES_REVIEW** (468 of 550: *possibly a partial receipt*), overall *potential mismatch*; **not** MATCH and **not** MISMATCH.
* **G07** → `GP-01` **MISMATCH** although the fixture *assumed* the pair: the assumption never overrides the values.

## Step 6 (M7) — refusals and the three axes
```powershell
foreach ($c in "G11_refused_document","G12_unsupported_combination","G13_unresolved_relationship","U02_unsupported_credit_note_po") {
  (Get-Content "$mine\results\$c.json" -Raw -Encoding UTF8 | ConvertFrom-Json).eligibility.reasons | ForEach-Object { "$c -> $($_.code)" } }
```
Expect `DOCUMENT_NOT_PROCESSED`, `PAIR_NOT_CONFIGURED`, `RELATIONSHIP_UNRESOLVED`, `PAIR_NOT_CONFIGURED`. In their `.md` reports the overall line is **NOT RUN**, there are no findings, and for G11 the classifier score (0.2501) and threshold (0.26) are shown. G13 uses the *same clean documents as G01* but declares no relationship: matching numbers alone never link documents.

## Step 7 (M8) — one comparison by hand
```powershell
python ragab_nlp\comparison\run_comparison.py `
  --a "$mine\stage_outputs\inv_base\07_output.json" --b "$mine\stage_outputs\ps_partial\07_output.json" `
  --fixture-manifest ragab_nlp\evaluation\comparison_fixtures\manifests\IP04_invoice_packing_partial_shipment.json `
  --out-json "$mine\IP04.json" --out-report "$mine\IP04.md"
python ragab_nlp\comparison\run_comparison.py --check "$mine\IP04.json"
```
Expect `COMPARISON DONE | status=compared | category=potential_mismatch | relationship=synthetic_fixture_assumed` (exit code 0) and `CHECK RESULT: PASS (4 passed, 0 failed, 0 unavailable)`. In `$mine\IP04.md`: `IP-12 | BK-R201` is **REQUIRES_REVIEW** `PARTIAL_SHIPMENT_DOCUMENTED` (10 invoiced, 6 shipped, 4 backordered), `HL-K330` matches.
Exit codes: 0 compared, 1 refused/not run, 2 program error or an invalid result file. Try without the manifest (omit `--fixture-manifest`): exit **1**, `RELATIONSHIP_UNRESOLVED`.

## Step 8 (M9) — an UNVERIFIED dataset candidate, experimental mode
```powershell
$aud = "D:\منهج\year 4\graduation project\for Final doc comparison & Humen review"
python ragab_nlp\comparison\run_comparison.py `
  --a "$aud\validation_results\S02\A_goods_received_note__2889b6dd8e898260\07_output.json" `
  --b "$aud\validation_results\S02\B_purchase_order__8060eaed26b11c3b\07_output.json" `
  --audit-manifest "$aud\manifests\SELECTED_SAMPLE_MANIFEST.json" --audit-set S02 --experimental `
  --out-json "$mine\S02.json" --out-report "$mine\S02.md"
```
Expect `category=potential_mismatch | relationship=dataset_candidate_unverified` (the audit's documented partial receipt 468/550) and the label **EXPERIMENTAL — unverified dataset candidate (NOT verified)**. Run it again **without `--experimental`**: exit **1**, `EXPERIMENTAL_MODE_REQUIRED`. The audit folder is only read.
Also look at the audit's refused invoices (`DS03`, `DS04`, `DS04alt` in the case summary): refused, `DOCUMENT_NOT_PROCESSED`, the refusal preserved; and `DS05_S05…` (same order id, different issuer): **not** matched.

## Step 9 (M10) — inspect the evidence of one value
Open the Stage 06 evidence report of a compared document and find the block a finding cites (evidence id, page, block, quote are in section 9 of the report and in the JSON `sides`):
```powershell
Start-Process "$mine\stage_outputs\grn_partial\06_evidence_visual\evidence_report.html"
Start-Process "$mine\stage_outputs\grn_partial\06_evidence_visual\grn_partial_evidence_annotated.pdf"
```
Evidence is **block-level**: it marks the text block that holds the value, not the word.

## Step 10 (M11) — the result checker refuses over-claiming
```powershell
(Get-Content "$mine\IP04.json" -Raw -Encoding UTF8) -replace '"independently_verified": false','"independently_verified": true' | Set-Content "$mine\IP04_tampered.json" -Encoding UTF8
python ragab_nlp\comparison\run_comparison.py --check "$mine\IP04_tampered.json"
```
Expect `RES-1 fail    relationship/independently_verified: False was expected` and `CHECK RESULT: FAIL (1 passed, 3 failed, 0 unavailable)` (RES-1, RES-3 and RES-4 fail), exit code 2 (the relationship can never be `independently_verified: true`). Files saved by Windows PowerShell with a byte-order mark are read correctly. A hand-edited file also fails RES-3 (its `comparison_id` no longer equals its content).

## Step 11 (M12) — determinism
```powershell
python ragab_nlp\comparison\run_comparison.py --a "$mine\stage_outputs\grn_base\07_output.json" --b "$mine\stage_outputs\po_base\07_output.json" --fixture-manifest ragab_nlp\evaluation\comparison_fixtures\manifests\G01_grn_po_matched.json --out-json "$mine\r1.json" --out-report "$mine\r1.md" | Out-Null
python ragab_nlp\comparison\run_comparison.py --a "$mine\stage_outputs\grn_base\07_output.json" --b "$mine\stage_outputs\po_base\07_output.json" --fixture-manifest ragab_nlp\evaluation\comparison_fixtures\manifests\G01_grn_po_matched.json --out-json "$mine\r2.json" --out-report "$mine\r2.md" | Out-Null
(Get-FileHash "$mine\r1.json").Hash -eq (Get-FileHash "$mine\r2.json").Hash
(Get-FileHash "$mine\r1.md").Hash   -eq (Get-FileHash "$mine\r2.md").Hash
```
Expect `True` and `True`.

## Step 12 (M13) — nothing else was touched
```powershell
python -m pytest ragab_nlp\tests\comparison\test_boundaries_and_regression.py -q -p no:cacheprovider
```
Expect `8 passed`: 56 stage/configuration files still equal their SHA-256 snapshot, the pair catalogue is closed and untouched, the threshold is still 0.26, the comparison code imports no ML/PDF/network/Backend library.

## If something differs
Do not edit anything to make it pass. Note the command, the output and the case id in the checklist; the assistant (or you) can then decide whether it is a fixture, an engine or an NLP-stage matter. Deleting `$mine` is always safe; so is `D:\gq_tmp_cmp`.
