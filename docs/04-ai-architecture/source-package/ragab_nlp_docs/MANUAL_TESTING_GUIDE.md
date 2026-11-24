# Manual testing guide: Understanding (OI-22 zones and labels, Phase 3 party roles) and Track B

This guide lets a person **run the pipeline on chosen PDFs, look at what it did, and judge it**. Every command below was run
on 2026-11-23 on the development machine (Windows, PowerShell, from the project root) and the sample outputs are copied from
those runs. Nothing in this guide is a measurement of real-world accuracy.

## 0. Three different kinds of validation (do not mix them up)

| Kind | What it shows | What it does NOT show | Where |
|---|---|---|---|
| **1. Unit / regression tests** | the deterministic logic behaves as written (synthetic inputs) | that the output is right on real PDFs | `python -m pytest ragab_nlp/tests` (section 1) |
| **2. Manual visual review** | for the PDFs **you** pick, whether regions, labels and roles match the page | any rate or accuracy | `inspect_document.py` (sections 2–4) |
| **3. Independent evaluation (Track B)** | measured performance on real, human-reviewed documents never used for development | nothing yet: **no Track B document exists** | `prepare_track_b.py`, `run_track_b.py` (section 5) |

Passing 1 says nothing about 2; a good-looking 2 on a few PDFs says nothing about 3.

## 1. Environment (verified)

```powershell
cd "D:\منهج\year 4\graduation project"
python --version                         # Python 3.14.6   ((Get-Command python).Source -> D:\anaconda\python.exe)
python -c "import pymupdf, requests, pytest; print(pymupdf.__version__, requests.__version__, pytest.__version__)"
#   1.28.2 2.34.2 9.0.3
```
There is no requirements file in the repository. On a fresh environment the three packages are installed with
`python -m pip install pymupdf requests pytest` (versions above are the ones verified here, not pinned requirements).
No other dependency is used (no web framework, no database).

Keep Python from writing `__pycache__` folders into the project, then run every automated test:
```powershell
$env:PYTHONDONTWRITEBYTECODE = "1"
python -m pytest ragab_nlp/tests -q -p no:cacheprovider
#   369 passed   (intake 16, understanding 98, ml 10, ocr_handoff 190, extraction 44, manual_tools 11)
```

## 2. The inspection tool

`ragab_nlp/evaluation/manual_review/inspect_document.py` runs **Reading -> Understanding -> Extraction 0.1** on one PDF and
writes, into `manual_review_output\<name>\` (project root, outside `ragab_nlp/`):

| File | What it is | How to view |
|---|---|---|
| `report.html` | every page as an image with the detected regions, labels, item rows, item-table frame and party links drawn on top; legend; tables of party roles, item tables, item rows, header fields and **all blocks** (page, block order, bbox, zone, region, labels, raw text). Hover a box for its details. | `Start-Process manual_review_output\<name>\report.html` |
| `overlay_p<N>.png` | the same boxes on a plain image per page (no browser needed) | `Start-Process manual_review_output\<name>\overlay_p1.png` |
| `reading.json` | Reading's raw output: page statuses, raw text, blocks with order and boxes, tables | any editor; `notepad` |
| `understanding.json` | zones and `region` per block, label matches, document type with evidence, `item_tables`, `parties` (regions, issuer, roles, context) | any editor |
| `extraction.json` | Extraction 0.1: header fields and item rows as printed, with references | any editor |
| `party_roles.md` | the party-role table also printed on the console | any editor / Markdown viewer |

Input choices:
```powershell
# a dataset document already on this machine (offline): Reading is re-run on its PDF from the Intake folder
python ragab_nlp\evaluation\manual_review\inspect_document.py --dataset-doc test__invoice__4459
# a local PDF
python ragab_nlp\evaluation\manual_review\inspect_document.py --pdf pdfs_for_testing\pdf2.pdf
# a dataset document fetched now (network; Intake -> Reading -> Understanding -> Extraction)
python ragab_nlp\evaluation\manual_review\inspect_document.py --from-dataset --config invoice --split test --offset 4459
# compare with a declared type, as the application would pass it
python ragab_nlp\evaluation\manual_review\inspect_document.py --dataset-doc test__invoice__4459 --declared-type "Purchase Order" --out-dir manual_review_output\test__invoice__4459_declared_po
```
`--dataset-doc` names are `<split>__<config>__<offset>`; they work only for documents fetched before on this machine (the
Reading cache `%TEMP%\ragab_nlp_eval_cache` and the PDF in `%TEMP%\ragab_nlp_intake`). If the tool says the cache or PDF is
missing, use `--from-dataset` with the same config/split/offset (needs internet; Hugging Face may answer HTTP 429 — Intake
waits and retries).

**Legend** (also in the report): dark red = document header (title, issuer) · grey = metadata (header fields, header grid) ·
blue = party heading and its block (a line joins them) · dark green = item-table header · green = item row (numbered) ·
cyan = detail line of the row above · orange = totals/summary · violet = notes, payment terms, bank details, signatures ·
magenta = footer / page marker / repeated text · **black dashed = unknown (no evidence for any region)** ·
**thick yellow dashed = ambiguous (issuer or party link not resolved)**. A dashed green frame surrounds each whole item table.
Every box is tagged `b<block order>` plus the ids of the labels found in it.

**Coordinates and OI-25.** Boxes are Reading's block boxes: PDF points, origin top-left, in *unrotated* page space; they
are drawn on an image of the page at 110 dpi (scale 110/72). For pages with rotation 0 this is exact. For a rotated page
the boxes and the image are in different spaces (OI-25, unresolved, deliberately not fixed): the tool draws **no overlay** on
such a page and prints a red warning; use the block table instead. Pages that are not text-readable (they need OCR) are
shown without overlay too. A box is a **block** box: Reading has no line boxes, so a value's location is its block.

The original PDF is opened read-only and never saved (a test checks its SHA-256 before and after).

## 3. Zone and label scenarios (OI-22)

For each scenario: run the command, open `report.html` (or `overlay_p1.png`), compare with the page.

### Z1 — Invoice with an item table (real dataset document)
```powershell
python ragab_nlp\evaluation\manual_review\inspect_document.py --dataset-doc test__invoice__4459
Start-Process manual_review_output\test__invoice__4459\report.html
```
Console (actual run):
```
== test__invoice__4459: document doc_558b24c6fe37, 1 page(s), Reading completed
   type: invoice (detected, top_score_clear); understanding understood; extraction extracted
   regions (blocks per category): {'header': 2, 'unknown': 6, 'metadata': 12, 'party': 4, 'table_header': 1, 'table_row': 6, 'section': 4, 'summary': 5, 'footer': 1}
   item table p1_t1 page 1: 6 rows, ends at section_label, continues None, bbox [45, 375, 550, 511]
```
**Correct:** the green frame starts at the header "Item / Description / Qty / Unit price / Disc. / Amount" and ends below
the 6th row ("067 Laughing Lumberjack Lager"); rows are numbered 1–6; Subtotal, Freight, two Tax lines and Total are orange
and outside the frame; PAYMENT TERMS and BANK DETAILS are violet; NUMBER/DATE/... grid grey; BILL TO and SHIP TO blue with
lines to their own blocks; footer magenta. The tagline, logo "CW", address block and thank-you line are black dashed
(unknown: nothing claimed). **Failure:** a row outside the frame, a total inside it, the frame covering only the header
(the old OI-22 defect), a party heading linked to the wrong block.

### Z2 — Purchase order with party regions (real; French sidebar layout and English header grid)
```powershell
python ragab_nlp\evaluation\manual_review\inspect_document.py --dataset-doc test__purchase_order__0
python ragab_nlp\evaluation\manual_review\inspect_document.py --dataset-doc train__purchase_order__1153
```
Console for the first (actual): `item table p1_t1 page 1: 4 rows, ends at section_label, ..., bbox [198, 272, 550, 374]`.
**Correct:** FOURNISSEUR linked to "Norstan Bike Hut ..." (blue line); "Transporteur / Overnight J-Fast" one blue block; the
header split over two blocks ("Réf. … Prix unitaire" and "Remise / Montant HT") is one header (two dark-green boxes inside
one frame); 4 rows. For 1153: VENDOR and DELIVER TO each linked to their own address block; the CARRIER cell value
"Cargo / Transport 5" kept whole. **Failure:** a party heading without a line, a line to an address of the other party.

### Z3 — Shipping order / packing slip (real)
```powershell
python ragab_nlp\evaluation\manual_review\inspect_document.py --dataset-doc test__shipping_order__4403
```
Actual: `item table p1_t1 page 1: 5 rows, ends at section_label, continues None, bbox [45, 351, 550, 466]`.
**Correct:** CONSIGNEE and CARRIER blue; 5 rows; Packages / Declared value / Freight terms / Freight orange; HANDLING
INSTRUCTIONS and the signature line violet.

### Z4 — Multi-page PDFs (real)
```powershell
python ragab_nlp\evaluation\manual_review\inspect_document.py --dataset-doc test__packing_slip__4995
python ragab_nlp\evaluation\manual_review\inspect_document.py --pdf pdfs_for_testing\pdf_for_testing.pdf
```
Actual (packing slip):
```
   item table p1_t1 page 1: 16 rows, ends at page_end, continues None, bbox [45, 375, 550, 760]
   item table p2_t1 page 2: 4 rows, ends at section_label, continues p1_t1, bbox [45, 51, 550, 157]
```
**Correct:** page 2's repeated header is dark green (a header, not row 1), `continues p1_t1`; Packages and Units on hand on
page 2 orange; page numbers in the block table match the PDF. The second file is a real 5-page UN OCHA guidance note (not a
trade document): actual `type: None (unresolved, no_candidate)`, `item tables: none found`, 54 blocks unknown, footers
magenta, the organisation name at the top drawn as an *ambiguous* issuer. **Correct** = nothing is forced.

### Z5 — Table header with many body rows (real)
Same packing slip as Z4: 16 rows on page 1, several with a wrapped Unit cell ("10 boxes x 20 / bags"): the wrapped part is a
separate small green box on the same row number. **Failure:** a wrapped part numbered as its own row.

### Z6 — Missing or ambiguous labels (real)
```powershell
python ragab_nlp\evaluation\manual_review\inspect_document.py --dataset-doc train__account_statement__487
python ragab_nlp\evaluation\manual_review\inspect_document.py --dataset-doc validation__shipping_order__0
```
- Account statement 487 (actual: `type: None (unresolved, best_score_below_min_score)`, `item tables: none found`): the title
  is split into two blocks "STATEMENT OF" / "ACCOUNT" (OI-22 (d), still open), so the type stays unresolved; the
  transaction table (Date/Description/Debit/Credit/Balance) is not claimed as an item table (account statements are not
  supported) and its rows are black dashed. **Correct** = unresolved and unknown, not a guessed type.
- Shipping order validation 0 shows a **real failure (finding F-3)**: the column heading "Weight (kg)" is printed on two
  lines that Reading puts in two blocks; the table gets an unknown 4th column "Weight", "(kg)" becomes a non-item text row,
  and row 2 is reported **ambiguous** (Qty or Weight). Ambiguity is the safe outcome; the column heading split is the defect.

### Z7 — Several zones close together (real)
```powershell
python ragab_nlp\evaluation\manual_review\inspect_document.py --dataset-doc test__credit_note__4412
```
**Correct:** the NUMBER/DATE/ORIGINAL INVOICE/CUSTOMER ID grid, the BILL TO box, and the second ORIGINAL INVOICE/REASON grid
are three separate grey/blue groups; the item table (1 row) does not swallow the Subtotal/Tax/Total block below it; NOTES
violet. Z1 also has BILL TO and SHIP TO side by side, each with its own line.

### What to answer for each zone scenario
1. Does the dashed green frame start at the column header and end after the **last** item row? (Item rows are numbered.)
2. Is any row missing a number, or is the header numbered as a row? (header-only failure = frame around the header only.)
3. Are party headings blue, each with a line to the right block?
4. Are Subtotal/Tax/Total orange and **outside** the frame; are row amounts inside?
5. Are blocks with no evidence black dashed (unknown) rather than forced into a region?
6. Hover (or use the block table): does the page number and the bbox of a block sit on the text it names?

## 4. Party-role scenarios (Phase 3)

The console and `party_roles.md` print, for every party region and the issuer:
`| Region | Detected Role | Status | Evidence | Reason |`. Status values:

| Status | Meaning |
|---|---|
| `EXPLICIT (heading names the role)` | the printed heading is the role name (CONSIGNEE, SUPPLIER, VENDOR, FOURNISSEUR, CARRIER, MANUFACTURER) |
| `CANDIDATE (type convention, proposal)` | inferred from the document type with the guide 05 §6.2 table (`config/party_role_rules.json`, not approved) |
| `AMBIGUOUS` | the issuer or the heading-to-block link is not resolved (alternatives in the Reason column) |
| `CONFLICT (not chosen)` | two sources name different parties for one role; neither is chosen |
| `NO ROLE (...)` | the region is a billing/delivery party or an issuer whose type has no convention: no commercial role |
| `UNRESOLVED` | no evidence for this role in the document |

**None of these is a confirmed party identity.** Real = dataset document (template-generated) or a real local PDF;
SYNTHETIC = generated by `make_synthetic_pdfs.py` (every page says "SYNTHETIC TEST DOCUMENT").

Generate the synthetic files once:
```powershell
python ragab_nlp\evaluation\manual_review\make_synthetic_pdfs.py --track-b-demo
```

| # | Scenario | Command (`python ragab_nlp\evaluation\manual_review\inspect_document.py ...`) | Kind | Actual result |
|---|---|---|---|---|
| P1 | Invoice issuer vs buyer | `--dataset-doc test__invoice__4459` | real | issuer "Cobalt Wholesale Ltd" → supplier_seller CANDIDATE; BILL TO "France restauration" → buyer CANDIDATE |
| P2 | PO issuer vs supplier | `--dataset-doc test__purchase_order__0` | real | issuer "Union Sports SAS" → **buyer** CANDIDATE; FOURNISSEUR "Norstan Bike Hut" → supplier_seller EXPLICIT; Transporteur → carrier EXPLICIT |
| P3 | Seller vs shipper | `--dataset-doc test__shipping_order__4403` (compare with P1) | real | the same company "Cobalt Wholesale Ltd" is **shipper** CANDIDATE here and supplier on the invoice; supplier_seller UNRESOLVED on the shipping order |
| P4 | Buyer vs consignee | `--dataset-doc test__shipping_order__4403` | real | CONSIGNEE "Hanari Carnes" → consignee EXPLICIT; buyer UNRESOLVED (a consignee is never the buyer) |
| P5 | Supplier vs manufacturer | `--pdf manual_review_output\synthetic_pdfs\synth_invoice_manufacturer.pdf` | SYNTHETIC | MANUFACTURER "Forge Works GmbH" → manufacturer EXPLICIT; supplier stays the issuer "Testing Goods Ltd" |
| P6 | Several companies | `--dataset-doc test__invoice__4459` | real | three companies: issuer (supplier candidate), BILL TO (buyer candidate), SHIP TO "Laughing Bacchus Wine Cellars" → NO ROLE (delivery_party) |
| P7 | Missing party headings | `--pdf manual_review_output\synthetic_pdfs\synth_invoice_no_party_headings.pdf` | SYNTHETIC | buyer UNRESOLVED; only the issuer → supplier_seller CANDIDATE |
| P8 | Conflicting party headings | `--pdf manual_review_output\synthetic_pdfs\synth_invoice_conflicting_supplier.pdf` | SYNTHETIC | issuer "Testing Goods Ltd" and SUPPLIER "Other Trading Co." both shown as supplier_seller **CONFLICT (not chosen)** |
| P9 | Unresolved document type | `--dataset-doc train__account_statement__487` and `--pdf pdfs_for_testing\pdf2.pdf` | real | type None; CUSTOMER region NO ROLE; every convention role UNRESOLVED "document type unresolved: no convention-based role" |
| extra | Ambiguous issuer | `--dataset-doc train__credit_note__12` | real | issuer "Delta Components SPRL" → supplier_seller **AMBIGUOUS** ("fewer than two kinds of evidence": the legal form SPRL is not in the configured list, finding F-2) |
| extra | Declared-type conflict | `--dataset-doc test__invoice__4459 --declared-type "Purchase Order" --out-dir manual_review_output\test__invoice__4459_declared_po` | real | `declared check: conflict; CONFLICT declared=purchase_order detected=invoice`; roles follow the detected type |
| extra | Known failure F-1 | `--pdf manual_review_output\synthetic_pdfs\synth_invoice_heading_address_one_block.pdf` | SYNTHETIC | BILL TO printed directly on the address forms ONE block; the buyer candidate's name text is `'Harbor Retail Group\n77 Pier Road\n20002 Bayview'` (name + address). **This is a failure** of the same-block rule; see section 7 |

Sample console (P4, actual):
```
Document type: shipping_order (detected, top_score_clear); declared check: not_given
| 'CONSIGNEE' -> 'Hanari Carnes' | consignee | EXPLICIT (heading names the role) | p1 label b17, value b20; block_below_label | the heading 'CONSIGNEE' names the role |
| 'CARRIER' -> 'Speedy Express' | carrier | EXPLICIT (heading names the role) | p1 label b18, value b19; block_below_label | the heading 'CARRIER' names the role |
| (issuer, no heading) 'Cobalt Wholesale Ltd' | shipper | CANDIDATE (type convention, proposal) | p1 b0; legal_form, contact_block_nearby, name_repeated_elsewhere | shipping_order: issuer -> shipper (guide 05 6.2 row 4 ...) |
| - | buyer | UNRESOLVED | - | no explicit 'buyer' heading and no shipping_order convention for this role |
```
**How to check a row:** open `report.html`, find the block named in Evidence (`p1 b20` = page 1, block order 20; the block table
lists it), confirm the name is printed there and the heading is the one quoted. **Failure:** a role given from SHIP TO /
DELIVER TO, a consignee as buyer, a candidate whose block does not hold the name, an address inside a name (F-1).

## 5. Track B: independent evaluation on real documents

**Status: no Track B document exists.** The tools below are ready; the numbers they print are only meaningful once a person
has collected and reviewed real documents.

### A. Prepare the set
1. **Collect** real text-based trade PDFs from sources you are allowed to use (own company documents with permission,
   public sample documents published by a trade body or a supplier). Record the source of each.
2. **Never** use dataset documents (the tool excludes every PDF already in `%TEMP%\ragab_nlp_intake`), the files in
   `pdfs_for_testing\`, or anything already looked at while writing rules (`--exclude-dir`, `--exclude-hashes`).
3. **Redact** personal data before adding a file (or leave the file out); never commit the PDFs.
4. Put them in a workspace **outside** `ragab_nlp\`:
```powershell
New-Item -ItemType Directory -Force track_b_workspace\pdfs
# copy the PDFs into track_b_workspace\pdfs, then:
python ragab_nlp\evaluation\real_pdf_eval\prepare_track_b.py --pdf-dir track_b_workspace\pdfs --workspace track_b_workspace --exclude-dir pdfs_for_testing
```
The tool checks the text layer with Reading (no text layer → EXCLUDED), hashes every file, assigns `TB-0001`, `TB-0002`, ...,
writes `track_b_workspace\manifest.csv` (with `true_type`, `reviewer`, `review_date` **empty**) and one **empty** annotation
skeleton per document in `track_b_workspace\annotations\TB-xxxx.json` (`review_status: "draft"`). It fills no ground truth.

### B. Annotate (human, before looking at any pipeline output)
Fill each `annotations\TB-xxxx.json` following `ragab_nlp\evaluation\real_pdf_eval\annotation_template.json`:
`document_type.true_type` (a registry id from `config\document_types.json`, or `unknown_type`) and its `evidence`; `parties`
(heading or null for the issuer, page, name as printed, `expected_role` or `none`/`ambiguous`, optional bbox); `regions`
(type, page, bbox in PDF points, `expected_rows` for item tables); `labels` (heading text, page, expected region);
`labels_complete`; `ambiguity_notes`; `reviewer`, `review_date`, `review_status: "reviewed"`. Copy `true_type`, `reviewer` and
`review_date` into `manifest.csv`. Keep `set` = `holdout`.
Boxes can be measured in a PDF viewer, or read from the "All blocks" table of an inspection report **only after the
annotation of types, parties and labels is locked**.

### C. Run
```powershell
python ragab_nlp\evaluation\real_pdf_eval\run_track_b.py --workspace track_b_workspace
```
The runner refuses (exit code 2, reasons printed) if any file is missing or changed after review, a type is not a registry
id, a reviewer/date is empty, or an annotation is not `reviewed`. Outputs: `track_b_workspace\results\track_b_report.md`,
`track_b_results.json`, `predictions\TB-xxxx.json` (Reading summary + full Understanding output with every source reference).
The older type-only runner still works: `python ragab_nlp\evaluation\real_pdf_eval\run_real_pdf_eval.py --manifest track_b_workspace\manifest.csv --pdf-dir track_b_workspace\pdfs`.

### D. Metrics in the report (N/A when there is no valid denominator)
- **Classification:** accuracy, per-type precision/recall/F1, wrong rate, unresolved rate, coverage (share answered).
- **Zones:** share of blocks inside each annotated region box that got the expected region (type correct when ≥ 50%),
  mean coverage; item tables: IoU with the predicted table, rows found = rows counted, header-only failures, no table found.
- **Labels:** recall; precision only for documents with `labels_complete: true`; wrong label-to-region associations.
- **Party roles:** correct / wrong / ambiguous / unresolved; evidence reference correct (needs an annotated party bbox).

### E. Contamination
- Report and keep `holdout` results separately. If a result makes you change a rule, vocabulary or threshold, set those
  documents' `set` to `development` in the manifest and annotation, record it, and collect a **new untouched holdout**.
- `synthetic_demo` results are never an evaluation. The runner prints each set under its own banner.

### Demonstration with the SYNTHETIC demo workspace (NOT an independent evaluation)
```powershell
python ragab_nlp\evaluation\manual_review\make_synthetic_pdfs.py --track-b-demo
python ragab_nlp\evaluation\real_pdf_eval\run_track_b.py --workspace manual_review_output\track_b_demo
```
Actual output (excerpt):
```
## Set: synthetic_demo
> SYNTHETIC DEMO: generated files and script-written annotations. NOT AN INDEPENDENT EVALUATION and not evidence of accuracy.
documents scored 3 (excluded, no text layer: 0); accuracy 1.0; wrong rate 0.0; unresolved rate 0.0; coverage (answered) 0.6667
item tables annotated 2: mean IoU 0.8138; row count equal 1.0; header-only failures 0; no table found 0
annotated 4: recall 1.0; precision N/A (documents with a complete label list: 0); wrong label-to-region associations 0 of 4
annotated parties 5: correct 1.0, wrong 0.0, ambiguous 0.0, unresolved 0.0; evidence reference correct N/A
```
The annotations were written by the script that wrote the PDFs, so these numbers only show the runner works.

## 6. Manual review checklist (per PDF)

- [ ] Page count and page numbers in the report match the PDF; no rotation warning (or, if there is one, no overlay drawn).
- [ ] Document type and its evidence (title block) are right, or `unresolved` when the title is missing/unknown.
- [ ] Item-table frame: from the column header to the last item row; every item row numbered once; no total inside.
- [ ] Header-only failure absent (rows are green, not only the header).
- [ ] Repeated header on a later page is dark green and the table `continues` the previous one.
- [ ] Totals/summary orange and outside the table; row amounts inside.
- [ ] Every party heading blue with a line to the right block; no address inside a party name.
- [ ] Roles: EXPLICIT only where the heading is the role name; CANDIDATE only where the type convention applies; no role from SHIP TO / DELIVER TO; consignee ≠ buyer; shipper ≠ supplier.
- [ ] Ambiguous/unknown blocks are dashed, not forced into a region.
- [ ] Hover 3 random boxes: page, block order and bbox sit on the quoted text.
- [ ] Write down every failure with: file, page, block order, expected, actual.

## 7. Findings from the manual runs (2026-11-23; recorded, NOT fixed)

| Id | Where | What happens | Effect |
|---|---|---|---|
| F-1 | synthetic `synth_invoice_heading_address_one_block.pdf` | when a party heading and its address form one block, the same-block rule takes **all** remaining lines as the name | buyer candidate name contains the address. The dataset never prints this layout; real documents may |
| F-2 | real `train__credit_note__12` | Belgian legal form `SPRL` is not in `issuer_evidence.legal_forms` | issuer only `ambiguous`; supplier role AMBIGUOUS |
| F-3 | real `validation__shipping_order__0` | column heading "Weight (kg)" wrapped into two blocks | unknown 4th column, "(kg)" as a non-item row, one row ambiguous Qty/Weight |

They are candidates for OI-22/OI-26 decisions; changing the rules would make the affected documents development data.

## 8. Troubleshooting

| Message | Cause | Fix |
|---|---|---|
| `...: no Reading cache in ...` / `the PDF ... is not on this machine` | `--dataset-doc` only works for documents fetched before | use `--from-dataset --config <config> --split <split> --offset <n>` (network) |
| `Intake did not accept the document: ... source_rate_limited` | Hugging Face HTTP 429 | wait a few minutes and run again |
| `PDF not found` | wrong path | paths are relative to the project root; quote paths with spaces |
| A rotation warning and no boxes | page rotation ≠ 0 (OI-25) | use the block table; do not read boxes off the image |
| `Consider using the pymupdf_layout package...` on the console | a notice printed by PyMuPDF | harmless; ignore |
| `NOT RUN. The workspace does not meet the Track B protocol` (exit 2) | missing review, changed file, bad type id | fix the listed lines; it never prints numbers on an incomplete set |
| Arabic characters look garbled in the console | console code page | open the `.md`/`.html` files instead; they are UTF-8 |
