# Local Document Agent run report

> **LOCAL SYNTHETIC TEST RUN - machine advice only.** Not an approval, not a Backend record, not a Human Review decision, not production evidence. The relationship between the documents is a tester's declaration and is NOT independently verified.

- Run: `run_bc1efb0372b28ed4`   started 2026-12-06T12:46:56   finished 2026-12-06T12:47:02
- Outcome: **COMPARISON_REFUSED** - the comparison engine refused: RELATIONSHIP_UNRESOLVED
- Relationship: unresolved   pair requested: grn_po   strict units: False
- Report content digest (deterministic part): `4180f5b34504cd350a079214d86ec30a1498a0ac821bcda950fb4f7cbe3671af`

## Documents

| role | label | SHA-256 | type | classifier score / threshold | processing outcome | failed stage |
|---|---|---|---|---|---|---|
| first | grn_base.pdf | `b894cb9c0c777a38f798e364af6fdf34183b21eaf3ad064262f138bd89dc128a` | goods_received_note (detected) | 0.4906 / 0.26 | processed | - |
| second | po_base.pdf | `e57002c0bb31ba1d271433fd66c923319a3a980a552de577687fefabe5d5ba52` | purchase_order (detected) | 0.5105 / 0.26 | processed | - |

## Processing status per stage (native statuses, unmodified)

| stage | first document | second document |
|---|---|---|
| intake | accepted | accepted |
| reading | completed | completed |
| understanding | understood | understood |
| extraction | extracted | extracted |
| interpretation | interpreted | interpreted |
| evidence | evidenced | evidenced |
| output | processed | processed |

Issues reported by Output for the first document: APPLICATION_VERSION_NOT_SUPPLIED, UNMAPPED_LABEL

Issues reported by Output for the second document: APPLICATION_VERSION_NOT_SUPPLIED, UNMAPPED_LABEL

## Comparison (Stage 08)

- State: **refused**   category: None   comparison id: `cmp_02a8a0ff23c98bd6`
- Refused because: RELATIONSHIP_UNRESOLVED

### The Stage 08 report, unchanged

# Document comparison report

> **A comparison result is not an approval and not a compliance certification.** Relationship provenance, field outcomes and document processing quality below are three SEPARATE statements; none of them implies another.

Comparison id `cmp_02a8a0ff23c98bd6` · schema `cmp-0.1` · engine 0.1 · rules cmp-rules-0.1.0

## 1. What was compared

| | Document A (goods_received_note) | Document B (purchase_order) |
|---|---|---|
| File | source.pdf | source.pdf |
| Document id | doc_b894cb9c0c77 | doc_e57002c0bb31 |
| Type | goods_received_note | purchase_order |
| SHA-256 | b894cb9c0c777a38f798e364af6fdf34183b21eaf3ad064262f138bd89dc128a | e57002c0bb31ba1d271433fd66c923319a3a980a552de577687fefabe5d5ba52 |
| Output id | out_786e00764490f662 | out_d479e038fa37c9fd |
| Processing outcome | processed | processed |

Pair: **GRN <-> PO**

## 2. Why they were paired (relationship provenance)

**UNRESOLVED - no relationship declared**

* Basis: no relationship was declared
* Independently verified: **no** (this engine cannot verify a real-world link)
* Relationship provenance is separate from field outcomes and from document processing quality.
* A repeated reference number or a similar name is not proof that two documents belong together.

## 3. Overall (field-outcome axis)

**NOT RUN** — the comparison was refused.

* `RELATIONSHIP_UNRESOLVED`: no declared relationship: the engine does not link documents by their contents and refuses an authoritative comparison

## 4. Document processing quality (separate axis)

* **first** — outcome `processed`, classifier `detected` (score 0.4906, threshold 0.26), 0 attention item(s), flags: none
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

* [blocking] `RELATIONSHIP_UNRESOLVED`  — no declared relationship: the engine does not link documents by their contents and refuses an authoritative comparison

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
