# Local Document Agent run report

> **LOCAL SYNTHETIC TEST RUN - machine advice only.** Not an approval, not a Backend record, not a Human Review decision, not production evidence. The relationship between the documents is a tester's declaration and is NOT independently verified.

- Run: `run_d593fe3196bd9c73`   started 2026-12-06T12:46:20   finished 2026-12-06T12:46:26
- Outcome: **COMPARISON_REFUSED** - the comparison engine refused: DOCUMENT_NOT_PROCESSED
- Relationship: declared_synthetic   pair requested: grn_po   strict units: False
- Report content digest (deterministic part): `542a4bd6296ba1506e33fcb536bd9d2ea4d86e948d080efea72d1bc1a1e29da5`

## Documents

| role | label | SHA-256 | type | classifier score / threshold | processing outcome | failed stage |
|---|---|---|---|---|---|---|
| first | REFUSED_DEMO_D.pdf | `41805a06e1d258d1530486b091aa816e79999c49b1eb463412e152bae3baa9d7` | - (unresolved) | 0.2501 / 0.26 | not_processed | - |
| second | po_base.pdf | `e57002c0bb31ba1d271433fd66c923319a3a980a552de577687fefabe5d5ba52` | purchase_order (detected) | 0.5105 / 0.26 | processed | - |

## Processing status per stage (native statuses, unmodified)

| stage | first document | second document |
|---|---|---|
| intake | accepted | accepted |
| reading | completed | completed |
| understanding | understood | understood |
| extraction | type_unresolved | extracted |
| interpretation | not_interpreted | interpreted |
| evidence | not_evidenced | evidenced |
| output | not_processed | processed |

Issues reported by Output for the first document: TYPE_UNRESOLVED

Issues reported by Output for the second document: APPLICATION_VERSION_NOT_SUPPLIED, UNMAPPED_LABEL

## Comparison (Stage 08)

- State: **refused**   category: None   comparison id: `cmp_8830c82f49efe54e`
- Refused because: DOCUMENT_NOT_PROCESSED

### The Stage 08 report, unchanged

# Document comparison report

> **A comparison result is not an approval and not a compliance certification.** Relationship provenance, field outcomes and document processing quality below are three SEPARATE statements; none of them implies another.

Comparison id `cmp_8830c82f49efe54e` · schema `cmp-0.1` · engine 0.1 · rules cmp-rules-0.1.0

## 1. What was compared

| | Document A (?) | Document B (?) |
|---|---|---|
| File | source.pdf | source.pdf |
| Document id | doc_41805a06e1d2 | doc_e57002c0bb31 |
| Type | - | purchase_order |
| SHA-256 | 41805a06e1d258d1530486b091aa816e79999c49b1eb463412e152bae3baa9d7 | e57002c0bb31ba1d271433fd66c923319a3a980a552de577687fefabe5d5ba52 |
| Output id | out_e9ac1ad3cfeb6742 | out_d479e038fa37c9fd |
| Processing outcome | not_processed | processed |

Pair: **not resolved**

## 2. Why they were paired (relationship provenance)

**ASSUMED - synthetic test fixture (trusted fixture assumption, NOT verified)**

* Basis: declared by the fixture manifest local-agent-declaration/1 (case local_41805a06e1d2_e57002c0bb31); the manifest says the documents are SYNTHETIC and form one test transaction
* Independently verified: **no** (this engine cannot verify a real-world link)
* Relationship provenance is separate from field outcomes and from document processing quality.
* A repeated reference number or a similar name is not proof that two documents belong together.
* The assumption makes the comparison runnable. It does not say the contents agree: the extracted values are still compared and real differences are reported.

## 3. Overall (field-outcome axis)

**NOT RUN** — the comparison was refused.

* `DOCUMENT_NOT_PROCESSED`: first document: processing outcome is not_processed (extraction status 'type_unresolved': document type unresolved. Safe refusal: no candidate is delivered); classifier status unresolved, score 0.2501 against threshold 0.26. The refusal is preserved; no value exists to compare.

## 4. Document processing quality (separate axis)

* **first** — outcome `not_processed`, classifier `unresolved` (score 0.2501, threshold 0.26), 0 attention item(s), flags: PROCESSING_OUTCOME_NOT_PROCESSED
* **second** — outcome `processed`, classifier `detected` (score 0.5105, threshold 0.26), 9 attention item(s), flags: none

## 5. What matched

*none*

## 6. What differed

*none*

## 7. What could not be compared

*none*

## 8. What needs human review

*none*

## 9. Where to inspect the evidence

*no values were compared*

Open the Stage 06 evidence report and annotated PDF of each document (links recorded in the Output file's `artifacts`):

* first — evidence_report_html `06_evidence_visual/evidence_report.html` (exists: True)
* first — evidence_annotated_pdf `06_evidence_visual/source_evidence_annotated.pdf` (exists: True)
* second — evidence_report_html `06_evidence_visual/evidence_report.html` (exists: True)
* second — evidence_annotated_pdf `06_evidence_visual/source_evidence_annotated.pdf` (exists: True)

## 10. Unresolved issues

* [blocking] `DOCUMENT_NOT_PROCESSED`  — first document: processing outcome is not_processed (extraction status 'type_unresolved': document type unresolved. Safe refusal: no candidate is delivered); classifier status unresolved, score 0.250…

## 11. Limits of this result

* Evidence is block-level only (Stage 06): a reference points at the text block that holds the value, not at the word.
* Stage 07 `processed` does not mean values or table alignment are accurate; this engine adds conservative checks (row alignment, flagged cells, evidence status) but cannot repair Stage 07.
* The shipping-order issuer is not carried by Stage 07 Output: that party check reports MISSING_VALUE until Stage 07 is extended (proposal only).
* No unit is converted, no tolerance is applied, and several documents are never summed against one (each pair is compared separately).
* A comparison result is not an approval and not a compliance certification; relationship provenance is declared, never verified.


## Stage 09 advisory

- State: built

## Limitations

- Local, synthetic, internal test only. This is not production approval, regulatory compliance or authorization to process real customer documents.
- The relationship between the two documents is a tester's declaration (a test assumption) or unresolved. It is never independently verified by this tool.
- A comparison result is machine advice. It is not an approval, not a Backend ComparisonRun or Finding, not a Human Review decision and not a statement that the documents are correct.
- The document-type classifier score is uncalibrated. Below its threshold the document type stays unresolved and nothing is compared.
- Evidence locations are block-level: a box marks the text block that contains a value, not the value itself. Where no box exists, source highlighting is unavailable.
- Quantities are compared as numbers; a missing unit of measure is flagged, never assumed. No unit conversion is performed.
- Nothing is stored in the Backend. The run folder is temporary and is deleted automatically.
