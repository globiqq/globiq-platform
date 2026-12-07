# Local Document Agent run report

> **LOCAL SYNTHETIC TEST RUN - machine advice only.** Not an approval, not a Backend record, not a Human Review decision, not production evidence. The relationship between the documents is a tester's declaration and is NOT independently verified.

- Run: `run_4155c8563b555a8f`   started 2026-12-06T12:47:02   finished 2026-12-06T12:47:09
- Outcome: **COMPARED** - both documents were processed and the comparison ran; category not_comparable (machine advice, not an approval)
- Relationship: declared_synthetic   pair requested: invoice_packing_slip   strict units: False
- Report content digest (deterministic part): `8b4df509c4206317f219cc9f13c57239ba8db72fb6b4912618d6186c143d14de`

## Documents

| role | label | SHA-256 | type | classifier score / threshold | processing outcome | failed stage |
|---|---|---|---|---|---|---|
| first | inv_uom_ea.pdf | `12adcf58be726ef7ce2be9d08e7f46dbfb7e773deb501b5923ba14bfa41cd76a` | invoice (detected) | 0.2824 / 0.26 | processed | - |
| second | ps_uom_box.pdf | `62a1031f883f92f2d5655d247abbaf89bd8e86cbdc6438dd8f5d6ab197a28ce5` | packing_slip (detected) | 0.2957 / 0.26 | processed | - |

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

Issues reported by Output for the first document: APPLICATION_VERSION_NOT_SUPPLIED

Issues reported by Output for the second document: APPLICATION_VERSION_NOT_SUPPLIED

## Comparison (Stage 08)

- State: **compared**   category: not_comparable   comparison id: `cmp_f209886d0ba75601`

| rule | item | outcome | first (raw / normalized) | second (raw / normalized) | evidence ids | reasons |
|---|---|---|---|---|---|---|
| IP-01 | - | MATCH | SO70001 / so70001 | SO70001 / so70001 | ev_78b976304cc7d919 ; ev_79120ae4fc827cd9 |  |
| IP-02 | - | MATCH | PO905501 / po905501 | PO905501 / po905501 | ev_b1a69209a4cd2f5b ; ev_0b0ce7773a21780b |  |
| IP-03 | - | MATCH | HC00012345 / hc00012345 | HC00012345 / hc00012345 | ev_7714ec85652f18d6 ; ev_9da59de03032ba59 |  |
| IP-04 | - | MATCH | Northgate Cycle Supply Ltd / northgate cycle supply ltd | Northgate Cycle Supply Ltd / northgate cycle supply ltd | ev_6d7360131e55de58 ; ev_debbb255c7fbfa1c |  |
| IP-05 | - | MATCH | Harbor Components & Co. Ltd / harbor components & co. ltd | Harbor Components & Co. Ltd / harbor components & co. ltd | ev_70a49d0203c7e43d ; ev_81d8b11f58b68247 |  |
| IP-11 | BK-R201 | MATCH | Road Bike Frame 54cm / road bike frame 54cm | Road Bike Frame 54cm / road bike frame 54cm | ev_250a43b59a734e39 ; ev_ee1b3b0ddccb9b8d |  |
| IP-12 | BK-R201 | NOT_COMPARABLE | 10 / 10 | 10 / 10 | ev_96cd709e42740b1f ; ev_ad55f5c8d4fbb925 | UNIT_DIFFERENT |
| IP-11 | HL-K330 | MATCH | Helmet Pro, M / helmet pro, m | Helmet Pro, M / helmet pro, m | ev_d30a09ab22d45d17 ; ev_8a58c152989afe88 |  |
| IP-12 | HL-K330 | NOT_COMPARABLE | 20 / 20 | 20 / 20 | ev_a9f924fc009a2737 ; ev_371424b076277f6a | UNIT_DIFFERENT |

### The Stage 08 report, unchanged

# Document comparison report

> **A comparison result is not an approval and not a compliance certification.** Relationship provenance, field outcomes and document processing quality below are three SEPARATE statements; none of them implies another.

Comparison id `cmp_f209886d0ba75601` · schema `cmp-0.1` · engine 0.1 · rules cmp-rules-0.1.0

## 1. What was compared

| | Document A (invoice) | Document B (packing_slip) |
|---|---|---|
| File | source.pdf | source.pdf |
| Document id | doc_12adcf58be72 | doc_62a1031f883f |
| Type | invoice | packing_slip |
| SHA-256 | 12adcf58be726ef7ce2be9d08e7f46dbfb7e773deb501b5923ba14bfa41cd76a | 62a1031f883f92f2d5655d247abbaf89bd8e86cbdc6438dd8f5d6ab197a28ce5 |
| Output id | out_0d59a9217f7b0c8c | out_1a8c91815a94fb4e |
| Processing outcome | processed | processed |

Pair: **Invoice <-> Packing Slip**

## 2. Why they were paired (relationship provenance)

**ASSUMED - synthetic test fixture (trusted fixture assumption, NOT verified)**

* Basis: declared by the fixture manifest local-agent-declaration/1 (case local_12adcf58be72_62a1031f883f); the manifest says the documents are SYNTHETIC and form one test transaction
* Independently verified: **no** (this engine cannot verify a real-world link)
* Relationship provenance is separate from field outcomes and from document processing quality.
* A repeated reference number or a similar name is not proof that two documents belong together.
* The assumption makes the comparison runnable. It does not say the contents agree: the extracted values are still compared and real differences are reported.

## 3. Overall (field-outcome axis)

**NOT COMPARABLE**

Not comparable: a material check has different meaning, scope, unit or currency on the two documents.

* Human review needed: **yes**
* Outcome counts: MATCH 7, NOT_COMPARABLE 2
* Qualifiers: `RELATIONSHIP_ASSUMED_BY_FIXTURE`
* Why not 'matched': a material check is not comparable (different meaning, scope, unit or currency)

Required checks:

* ✔ any of IP-01, IP-02 — 2 finding(s): MATCH
* ✘ IP-12 — 2 finding(s): NOT_COMPARABLE

## 4. Document processing quality (separate axis)

* **A** — outcome `processed`, classifier `detected` (score 0.2824, threshold 0.26), 9 attention item(s), flags: none
* **B** — outcome `processed`, classifier `detected` (score 0.2957, threshold 0.26), 0 attention item(s), flags: none

## 5. What matched

| Rule | Item | Document A: raw → compared | Document B: raw → compared | Reason | Explanation |
|---|---|---|---|---|---|
| IP-01 | (header) | `SO70001` → `so70001` | `SO70001` → `so70001` | - | The two references are equal after N-REF normalisation. |
| IP-02 | (header) | `PO905501` → `po905501` | `PO905501` → `po905501` | - | The two references are equal after N-REF normalisation. |
| IP-03 | (header) | `HC00012345` → `hc00012345` | `HC00012345` → `hc00012345` | - | The two references are equal after N-REF normalisation. |
| IP-04 | (header) | `Northgate Cycle Supply Ltd` → `northgate cycle supply ltd` | `Northgate Cycle Supply Ltd` → `northgate cycle supply ltd` | - | The two names are equal after N-NAME normalisation. |
| IP-05 | (header) | `Harbor Components & Co. Ltd` → `harbor components & co. ltd` | `Harbor Components & Co. Ltd` → `harbor components & co. ltd` | - | The two names are equal after N-NAME normalisation. |
| IP-11 | BK-R201 | `Road Bike Frame 54cm` → `road bike frame 54cm` | `Road Bike Frame 54cm` → `road bike frame 54cm` | - | The two names are equal after N-NAME normalisation. |
| IP-11 | HL-K330 | `Helmet Pro, M` → `helmet pro, m` | `Helmet Pro, M` → `helmet pro, m` | - | The two names are equal after N-NAME normalisation. |

## 6. What differed

*none*

## 7. What could not be compared

| Rule | Item | Document A: raw → compared | Document B: raw → compared | Reason | Explanation |
|---|---|---|---|---|---|
| IP-12 | BK-R201 | `10` → `10` | `10` → `10` | UNIT_DIFFERENT | The quantities are in different units (ea / box). No conversion is applied. |
| IP-12 | HL-K330 | `20` → `20` | `20` → `20` | UNIT_DIFFERENT | The quantities are in different units (ea / box). No conversion is applied. |

## 8. What needs human review

*none*

## 9. Where to inspect the evidence

| Rule | Item | Doc | Evidence id | Evidence status | Location |
|---|---|---|---|---|---|
| IP-01 | (header) | A | `ev_78b976304cc7d919` | location_verified | p.1, block 7 |
| IP-01 | (header) | B | `ev_79120ae4fc827cd9` | location_verified | p.1, block 6 |
| IP-02 | (header) | A | `ev_b1a69209a4cd2f5b` | location_verified | p.1, block 9 |
| IP-02 | (header) | B | `ev_0b0ce7773a21780b` | location_verified | p.1, block 8 |
| IP-03 | (header) | A | `ev_7714ec85652f18d6` | location_verified | p.1, block 8 |
| IP-03 | (header) | B | `ev_9da59de03032ba59` | location_verified | p.1, block 7 |
| IP-04 | (header) | A | `ev_6d7360131e55de58` | location_verified | p.1, block None |
| IP-04 | (header) | B | `ev_debbb255c7fbfa1c` | location_verified | p.1, block None |
| IP-05 | (header) | A | `ev_70a49d0203c7e43d` | location_verified | p.1, block None |
| IP-05 | (header) | B | `ev_81d8b11f58b68247` | location_verified | p.1, block None |
| IP-11 | BK-R201 | A | `ev_250a43b59a734e39` | location_verified | p.1, block 15 |
| IP-11 | BK-R201 | B | `ev_ee1b3b0ddccb9b8d` | location_verified | p.1, block 16 |
| IP-12 | BK-R201 | A | `ev_96cd709e42740b1f` | location_verified | p.1, block 15 |
| IP-12 | BK-R201 | B | `ev_ad55f5c8d4fbb925` | location_verified | p.1, block 16 |
| IP-11 | HL-K330 | A | `ev_d30a09ab22d45d17` | location_verified | p.1, block 16 |
| IP-11 | HL-K330 | B | `ev_8a58c152989afe88` | location_verified | p.1, block 17 |
| IP-12 | HL-K330 | A | `ev_a9f924fc009a2737` | location_verified | p.1, block 16 |
| IP-12 | HL-K330 | B | `ev_371424b076277f6a` | location_verified | p.1, block 17 |

Open the Stage 06 evidence report and annotated PDF of each document (links recorded in the Output file's `artifacts`):

* first — evidence_report_html `06_evidence_visual/evidence_report.html` (exists: True)
* first — evidence_annotated_pdf `06_evidence_visual/source_evidence_annotated.pdf` (exists: True)
* second — evidence_report_html `06_evidence_visual/evidence_report.html` (exists: True)
* second — evidence_annotated_pdf `06_evidence_visual/source_evidence_annotated.pdf` (exists: True)

## 10. Unresolved issues

* [blocking] `UNIT_DIFFERENT` IP-12 / BK-R201 — NOT_COMPARABLE: The quantities are in different units (ea / box). No conversion is applied.
* [blocking] `UNIT_DIFFERENT` IP-12 / HL-K330 — NOT_COMPARABLE: The quantities are in different units (ea / box). No conversion is applied.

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
