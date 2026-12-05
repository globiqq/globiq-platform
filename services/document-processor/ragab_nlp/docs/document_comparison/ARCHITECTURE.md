# Architecture — Document Comparison 0.1

Status: Implemented — Pending Owner Manual Verification (a controlled synthetic-document MVP; not production-ready, not accepted by the owner).

## 1. Position
```
Intake → Reading → Understanding → Extraction → Interpretation → Evidence → Output (Stage 07, out-0.1)     ← seven stages, UNCHANGED
                                                                               │  07_output.json ×2  (+ a declared relationship)
                                                                               ▼
                                              comparison/   (read-only consumer; no PDF, no ML, no Backend)
```
Comparison is **not** an eighth stage that edits anything: it reads two finished Output files and writes its own result next to them. Dependency direction is one way — no stage imports `comparison` (tested), and `comparison` reuses only Stage 07's own verifier (`output_stage.validate_output`, read-only; the only module that imports a stage).

## 2. Workflow and where each step lives
```
Output A + Output B + relationship claim
  1 Input validation      validation/input_validation.py   (Stage 07 verifier: schema, vocabulary, recomputed output_id, counts; digest; schema version)
  2 Pair eligibility      pairing/pair_policy.py           (five configured pairs only; same-document, processing outcome, relationship mode/claim)
  3 Field normalisation   normalization/normalizers.py     (N-TEXT … N-DATE; equality only; raw values are always kept)
  4 Rule-based comparison rules/checks.py + engine/items.py + config/comparison_rules.json
  5 Discrepancy analysis  engine/compare.py: assess()      (required checks, blockers, qualifiers, category)
  6 Evidence references   models/document_view.py          (side_reference: evidence id, digest, location only when Stage 06 verified it)
  7 Comparison result     engine/compare.py → cmp-0.1 JSON, validated by validation/result_check.py before it is written
  8 Human-readable report reporting/report.py              (generated only from the result JSON)
```
The engine never compares extracted strings by bypassing the pipeline, never looks at layout or template identity, and never opens a PDF.

## 3. Directory layout (only folders with a responsibility)
```
ragab_nlp/
├── intake/ … output/                      the seven stages (unchanged; hashes pinned by a test)
├── config/comparison_rules.json           NEW rule catalogue (config/comparison_pairs.json untouched)
├── comparison/
│   ├── __init__.py                        versions, schema name
│   ├── run_comparison.py                  command line
│   ├── contracts/cmp-0.1.schema.json
│   ├── models/        vocabulary.py (closed vocabularies) · document_view.py (read-only view of an Output file, evidence side records)
│   ├── pairing/       pair_policy.py      (pair resolution, relationship claims)
│   ├── normalization/ normalizers.py
│   ├── rules/         checks.py           (value-level rules and policies)
│   ├── engine/        compare.py · items.py · findings.py
│   ├── validation/    input_validation.py · result_check.py
│   └── reporting/     report.py
├── tests/comparison/                      145 tests + golden Stage 07 outputs + stage hash snapshot
├── evaluation/comparison_fixtures/        synthetic PDF builder, catalogue, manifests (pdfs/ + manifests/), runners, dataset candidate list
├── evaluation/comparison_manual_review/   the owner's checklist (unticked)
├── evaluation/results/comparison/         GENERATED: stage_outputs/ · results/ · cases_summary.*
└── docs/document_comparison/              this documentation
```
Production code, fixtures, tests, generated results and documentation are in separate trees; nothing generated is written under `comparison/` (tested).

## 4. Design decisions (engineering defaults, none approved)
1. **Declarative where it is cheap, code where it is semantic:** *which* fields a pair compares is data (`comparison_rules.json`); *what* a quantity relation means (partial receipt, partial shipment, partial credit) is a named policy in code.
2. **Conservatism order:** missing → ambiguous → relation → limited-trust guard. A difference is asserted only on verified values.
3. **Any `REQUIRES_REVIEW` blocks "matched"**, even a supporting one (a validator invariant that caught an early engine defect).
4. **Material vs supporting:** a missing/ambiguous *supporting* check stays visible (`unresolved_issues`, severity `info`) but does not by itself block "matched"; a *difference* in either kind always does.
5. **No hidden state:** same inputs + same options ⇒ byte-identical JSON and report; `comparison_id` is a content identity.
6. **Refuse, do not repair:** a damaged input, an unknown schema version or an invalid result is refused with the reason; nothing is corrected, rounded, converted or defaulted silently.
7. **One-way coupling:** comparison depends on Stage 07's contract only; Stage 07 knows nothing about comparison (its vocabulary check still forbids comparison keys inside Output).

## 5. What it deliberately is not
No ML model, no OCR, no Backend call or API, no Backend schema, no human-review storage, no correction tracking, no approval or compliance output, no aggregation across documents, no financial reconciliation. See [`KNOWN_LIMITATIONS.md`](KNOWN_LIMITATIONS.md) and [`BACKEND_INTEGRATION_GAPS.md`](BACKEND_INTEGRATION_GAPS.md).
