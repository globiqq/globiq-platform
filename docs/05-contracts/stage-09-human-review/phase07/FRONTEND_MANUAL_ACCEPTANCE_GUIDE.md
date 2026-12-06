# Stage 09 Phase 07 - Frontend manual acceptance guide (Founder)

For manual testing of the local Document Agent workflow. **Synthetic or test documents only.** Ticking a box here is your own verification; nothing in this repository pre-fills or records it. Windows PowerShell commands; quote every path.

## 0. Start

```powershell
$repo = git rev-parse --show-toplevel

# Terminal A
Set-Location "$repo\services\document-processor"
python -m local_agent serve --port 8765          # use the full path of the Python that has PyMuPDF and scikit-learn if `python` does not

# Terminal B
Set-Location "$repo\apps\web"
npm install
npm run dev
```
Open `http://localhost:5173/dashboard/documents/local-agent` (Document Agent -> **Local Test Run**).

## 1. Golden path (about 1 minute)

| # | Do | Expect | OK |
|---|---|---|---|
| 1 | Open the page | A blue "Local synthetic test" banner; the form is shown (the catalogue came from the agent) | [ ] |
| 2 | Choose scenario `IP03_invoice_packing_quantity_discrepancy` | First = `inv_base`, second = `ps_short9`, pair = Invoice <-> Packing Slip. The declaration box is **not** ticked by the scenario | [ ] |
| 3 | Look at the **Run the workflow** button | It is enabled. Without the declaration the run will be refused by the engine (try step 9 later) | [ ] |
| 4 | Tick the relationship declaration, press **Run the workflow** | The browser moves to Review Workspace with `?local=run_...`; a "Processing" notice appears and then the result | [ ] |
| 5 | Read "Local test run (not a Backend record)" (it is the first section) | Dotted blue frame and badge "Local test run - not a Backend record" on every local card; the Backend sections below still say "Not requested" / "No Backend configured" | [ ] |
| 6 | Document cards | Both SHA-256 values; types `invoice` and `packing_slip`; classifier score against the threshold 0.26 marked uncalibrated; Output `processed` with "not approved, not commercially correct, not human-reviewed" | [ ] |
| 7 | "Processing status per document" | Seven rows (Intake ... Output), every cell green with the stage's own word (`accepted`, `completed`, `understood`, `extracted`, `interpreted`, `evidenced`, `processed`) | [ ] |
| 8 | "Stage 08 comparison" | Result **Potential mismatch**; "The engine asks for a human look"; findings `MATCH 8 - MISMATCH 1` | [ ] |
| 9 | "Relationship between the documents" | "ASSUMED - synthetic test fixture ... NOT verified"; Independently verified: **No** | [ ] |
| 10 | "Field-level findings", row `IP-12` item `BK-R201` | "Machine: values differ"; document A raw 10 / interpreted 10 / normalized 10; document B raw 9 / interpreted 9 / normalized 9; reason `QUANTITY_DIFFERS`; both evidence ids (`ev_...`), `location_verified`, `page 1 - block N` | [ ] |
| 11 | "Source documents and evidence" | Original PDF visible for the first document; switch to the second; switch to "PDF with evidence boxes" and "Stage 06 evidence report" | [ ] |
| 12 | "Reports" | Links for the Markdown report, JSON report, comparison JSON and Markdown, advisory JSON; the digest line. Open `report.md`: it states the local/synthetic/non-authoritative status | [ ] |

## 2. Negative and boundary checks

| # | Do | Expect | OK |
|---|---|---|---|
| 13 | Run `G13_unresolved_relationship` **without** the declaration | Both documents processed; comparison **refused** `RELATIONSHIP_UNRESOLVED`; "You did not declare a relationship"; "Nothing was compared, so there are no findings" | [ ] |
| 14 | Run `G11_refused_document` with the declaration | First document `not_processed`, type unresolved, score below the threshold, extraction `type_unresolved`; comparison refused `DOCUMENT_NOT_PROCESSED` | [ ] |
| 15 | Run `U02_unsupported_credit_note_po` | Refused `PAIR_NOT_CONFIGURED` | [ ] |
| 16 | Run `IP05_invoice_packing_different_uom` | Category **Not comparable**; the quantity finding says not comparable | [ ] |
| 17 | Run `IP04_invoice_packing_partial_shipment` | The quantity finding says "needs a human look", never "values equal" | [ ] |
| 18 | Switch the second slot to **Upload a test PDF** and choose a `.txt` file renamed `x.pdf` | After Run, the first/second card shows Intake `rejected`, later stages `not_run`, comparison refused `DOCUMENT_NOT_PROCESSED` | [ ] |
| 19 | Upload a PDF larger than 10 MB | The form says the file is larger than 10 MB; nothing is sent | [ ] |
| 20 | Upload your own two **synthetic** PDFs of a supported pair and declare them | The workflow runs the same way; results are real, whatever they are | [ ] |
| 21 | Stop the agent (Ctrl+C in Terminal A), reload the Review Workspace page | "The local agent is not reachable" with the command to start it; no sample values appear | [ ] |
| 22 | Open `.../review?local=run_0000000000000000` | "Run not found" | [ ] |
| 23 | Open `.../documents/review` (no `local`) | The local section is an empty card with a link to start a run | [ ] |
| 24 | Press "Delete this local run now" on a finished run | The run disappears ("Run not found") | [ ] |
| 25 | Narrow the browser to phone width | No horizontal page scroll; tables scroll inside their cards | [ ] |

## 3. What you must NOT see

An "Approve", "Reject" or "Close" button; the word "verified" for the relationship; any Backend record badge on a local card; a number invented for a missing value; a highlight where the page says highlighting is unavailable.

## 4. Record

Date, tester, browser and the failed steps: write them in your own PR comment. This guide is not a verification record.
