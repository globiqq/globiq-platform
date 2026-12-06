# Local Document Agent run report

> **LOCAL SYNTHETIC TEST RUN - machine advice only.** Not an approval, not a Backend record, not a Human Review decision, not production evidence. The relationship between the documents is a tester's declaration and is NOT independently verified.

- Run: `run_af8da39d75d85489`   started 2026-12-06T12:45:51   finished 2026-12-06T12:45:57
- Outcome: **COMPARED** - both documents were processed and the comparison ran; category insufficient_data (machine advice, not an approval)
- Relationship: declared_synthetic   pair requested: invoice_packing_slip   strict units: False
- Report content digest (deterministic part): `c03d1bea0ac541c24bb54199651f5fefbacfcd1bdfc753c11bc28d8d274d2862`

## Documents

| role | label | SHA-256 | type | classifier score / threshold | processing outcome | failed stage |
|---|---|---|---|---|---|---|
| first | inv_base.pdf | `a1082f697f19773dad9253c66536a21f47991005da7114dba7f69de6c392a78e` | invoice (detected) | 0.2917 / 0.26 | processed | - |
| second | ps_no_link_refs.pdf | `d26714447f1a4f0a13d94c62c83b6a7b7d1fbf877a1297b101813d9f28c6e464` | packing_slip (detected) | 0.2789 / 0.26 | processed | - |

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

- State: **compared**   category: insufficient_data   comparison id: `cmp_ef05f74dfafb2175`

| rule | item | outcome | first (raw / normalized) | second (raw / normalized) | evidence ids | reasons |
|---|---|---|---|---|---|---|
| IP-01 | - | MISSING_VALUE | SO70001 / - | - / - | ev_515e19a85305de29 ; - | VALUE_NOT_PRESENT, MISSING_ON_B |
| IP-02 | - | MISSING_VALUE | PO905501 / - | - / - | ev_3a942a15aeb43d87 ; - | VALUE_NOT_PRESENT, MISSING_ON_B |
| IP-03 | - | MATCH | HC00012345 / hc00012345 | HC00012345 / hc00012345 | ev_86bc5fe851329c9f ; ev_e5a960a5c8ae9978 |  |
| IP-04 | - | MATCH | Northgate Cycle Supply Ltd / northgate cycle supply ltd | Northgate Cycle Supply Ltd / northgate cycle supply ltd | ev_7a61637f5db8264e ; ev_e2e97b4ed9c90524 |  |
| IP-05 | - | MATCH | Harbor Components & Co. Ltd / harbor components & co. ltd | Harbor Components & Co. Ltd / harbor components & co. ltd | ev_202f49f90121467b ; ev_46184ad72ba8bb9d |  |
| IP-11 | BK-R201 | MATCH | Road Bike Frame 54cm / road bike frame 54cm | Road Bike Frame 54cm / road bike frame 54cm | ev_4c3175ae1d176382 ; ev_4ba29488216f2266 |  |
| IP-12 | BK-R201 | MATCH | 10 / 10 | 10 / 10 | ev_1f468e46e29c5849 ; ev_60b4fd2d98e076e1 |  |
| IP-11 | HL-K330 | MATCH | Helmet Pro, M / helmet pro, m | Helmet Pro, M / helmet pro, m | ev_867d69a7a0a93011 ; ev_12310828392e768f |  |
| IP-12 | HL-K330 | MATCH | 20 / 20 | 20 / 20 | ev_a632a224abb551e2 ; ev_c14a0f29df789ab2 |  |

### The Stage 08 report, unchanged

# Document comparison report

> **A comparison result is not an approval and not a compliance certification.** Relationship provenance, field outcomes and document processing quality below are three SEPARATE statements; none of them implies another.

Comparison id `cmp_ef05f74dfafb2175` · schema `cmp-0.1` · engine 0.1 · rules cmp-rules-0.1.0

## 1. What was compared

| | Document A (invoice) | Document B (packing_slip) |
|---|---|---|
| File | source.pdf | source.pdf |
| Document id | doc_a1082f697f19 | doc_d26714447f1a |
| Type | invoice | packing_slip |
| SHA-256 | a1082f697f19773dad9253c66536a21f47991005da7114dba7f69de6c392a78e | d26714447f1a4f0a13d94c62c83b6a7b7d1fbf877a1297b101813d9f28c6e464 |
| Output id | out_8cb887d62cae4546 | out_b9f88076aa281605 |
| Processing outcome | processed | processed |

Pair: **Invoice <-> Packing Slip**

## 2. Why they were paired (relationship provenance)

**ASSUMED - synthetic test fixture (trusted fixture assumption, NOT verified)**

* Basis: declared by the fixture manifest local-agent-declaration/1 (case local_a1082f697f19_d26714447f1a); the manifest says the documents are SYNTHETIC and form one test transaction
* Independently verified: **no** (this engine cannot verify a real-world link)
* Relationship provenance is separate from field outcomes and from document processing quality.
* A repeated reference number or a similar name is not proof that two documents belong together.
* The assumption makes the comparison runnable. It does not say the contents agree: the extracted values are still compared and real differences are reported.

## 3. Overall (field-outcome axis)

**INSUFFICIENT DATA**

Insufficient data: the available, trustworthy values are not enough to call the documents matched. See the unresolved issues.

* Human review needed: **yes**
* Outcome counts: MATCH 7, MISSING_VALUE 2
* Qualifiers: `RELATIONSHIP_ASSUMED_BY_FIXTURE`, `UNITS_NOT_STATED`
* Why not 'matched': required check(s) not satisfied: any of IP-01, IP-02

Required checks:

* ✘ any of IP-01, IP-02 — 2 finding(s): MISSING_VALUE
* ✔ IP-12 — 2 finding(s): MATCH

## 4. Document processing quality (separate axis)

* **A** — outcome `processed`, classifier `detected` (score 0.2917, threshold 0.26), 9 attention item(s), flags: none
* **B** — outcome `processed`, classifier `detected` (score 0.2789, threshold 0.26), 0 attention item(s), flags: none

## 5. What matched

| Rule | Item | Document A: raw → compared | Document B: raw → compared | Reason | Explanation |
|---|---|---|---|---|---|
| IP-03 | (header) | `HC00012345` → `hc00012345` | `HC00012345` → `hc00012345` | - | The two references are equal after N-REF normalisation. |
| IP-04 | (header) | `Northgate Cycle Supply Ltd` → `northgate cycle supply ltd` | `Northgate Cycle Supply Ltd` → `northgate cycle supply ltd` | - | The two names are equal after N-NAME normalisation. |
| IP-05 | (header) | `Harbor Components & Co. Ltd` → `harbor components & co. ltd` | `Harbor Components & Co. Ltd` → `harbor components & co. ltd` | - | The two names are equal after N-NAME normalisation. |
| IP-11 | BK-R201 | `Road Bike Frame 54cm` → `road bike frame 54cm` | `Road Bike Frame 54cm` → `road bike frame 54cm` | - | The two names are equal after N-NAME normalisation. |
| IP-12 | BK-R201 | `10` → `10` | `10` → `10` | - | Invoiced quantity equals shipped quantity. Neither document prints a unit: only the numbers are equal. |
| IP-11 | HL-K330 | `Helmet Pro, M` → `helmet pro, m` | `Helmet Pro, M` → `helmet pro, m` | - | The two names are equal after N-NAME normalisation. |
| IP-12 | HL-K330 | `20` → `20` | `20` → `20` | - | Invoiced quantity equals shipped quantity. Neither document prints a unit: only the numbers are equal. |

## 6. What differed

*none*

## 7. What could not be compared

| Rule | Item | Document A: raw → compared | Document B: raw → compared | Reason | Explanation |
|---|---|---|---|---|---|
| IP-01 | (header) | `SO70001` → `-` | *absent* (Output records the field as not_present…) | VALUE_NOT_PRESENT, MISSING_ON_B | Side B: the field is not present on the document (a missing value is not zero). |
| IP-02 | (header) | `PO905501` → `-` | *absent* (Output records the field as not_present…) | VALUE_NOT_PRESENT, MISSING_ON_B | Side B: the field is not present on the document (a missing value is not zero). |

## 8. What needs human review

*none*

## 9. Where to inspect the evidence

| Rule | Item | Doc | Evidence id | Evidence status | Location |
|---|---|---|---|---|---|
| IP-01 | (header) | A | `ev_515e19a85305de29` | location_verified | p.1, block 7 |
| IP-02 | (header) | A | `ev_3a942a15aeb43d87` | location_verified | p.1, block 9 |
| IP-03 | (header) | A | `ev_86bc5fe851329c9f` | location_verified | p.1, block 8 |
| IP-03 | (header) | B | `ev_e5a960a5c8ae9978` | location_verified | p.1, block 6 |
| IP-04 | (header) | A | `ev_7a61637f5db8264e` | location_verified | p.1, block None |
| IP-04 | (header) | B | `ev_e2e97b4ed9c90524` | location_verified | p.1, block None |
| IP-05 | (header) | A | `ev_202f49f90121467b` | location_verified | p.1, block None |
| IP-05 | (header) | B | `ev_46184ad72ba8bb9d` | location_verified | p.1, block None |
| IP-11 | BK-R201 | A | `ev_4c3175ae1d176382` | location_verified | p.1, block 15 |
| IP-11 | BK-R201 | B | `ev_4ba29488216f2266` | location_verified | p.1, block 14 |
| IP-12 | BK-R201 | A | `ev_1f468e46e29c5849` | location_verified | p.1, block 15 |
| IP-12 | BK-R201 | B | `ev_60b4fd2d98e076e1` | location_verified | p.1, block 14 |
| IP-11 | HL-K330 | A | `ev_867d69a7a0a93011` | location_verified | p.1, block 16 |
| IP-11 | HL-K330 | B | `ev_12310828392e768f` | location_verified | p.1, block 15 |
| IP-12 | HL-K330 | A | `ev_a632a224abb551e2` | location_verified | p.1, block 16 |
| IP-12 | HL-K330 | B | `ev_c14a0f29df789ab2` | location_verified | p.1, block 15 |

Open the Stage 06 evidence report and annotated PDF of each document (links recorded in the Output file's `artifacts`):

* first — evidence_report_html `06_evidence_visual/evidence_report.html` (exists: True)
* first — evidence_annotated_pdf `06_evidence_visual/source_evidence_annotated.pdf` (exists: True)
* second — evidence_report_html `06_evidence_visual/evidence_report.html` (exists: True)
* second — evidence_annotated_pdf `06_evidence_visual/source_evidence_annotated.pdf` (exists: True)

## 10. Unresolved issues

* [info] `VALUE_NOT_PRESENT` IP-01 — MISSING_VALUE: Side B: the field is not present on the document (a missing value is not zero).
* [info] `VALUE_NOT_PRESENT` IP-02 — MISSING_VALUE: Side B: the field is not present on the document (a missing value is not zero).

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
