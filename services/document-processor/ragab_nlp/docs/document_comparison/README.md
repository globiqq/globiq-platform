# Document Comparison 0.1 (Phase 08) — controlled synthetic-document MVP

**Status: Implemented — Pending Owner Manual Verification.** Nothing here is accepted by the owner, production-ready, integrated with the Backend, or evidence of real-world accuracy. All documents behind it are **synthetic**. A comparison result is **not an approval and not a compliance certification**.

A deterministic, rule-based consumer of finished Stage 07 (`out-0.1`) Output files. It runs **after** the seven NLP stages (unchanged) and compares two Output documents of one of the **five configured pairs** (Invoice ↔ Packing Slip, Invoice ↔ Shipping Order, Packing Slip ↔ Shipping Order, Credit Note ↔ Invoice, GRN ↔ PO) under a **declared relationship**. Three things are always reported separately: *relationship provenance*, *field outcomes* and *document processing quality*.

## Read in this order
| File | Answers |
|---|---|
| [`IMPLEMENTATION_REPORT.md`](IMPLEMENTATION_REPORT.md) | what was built, the actual results of every test and case, what is open |
| [`ARCHITECTURE.md`](ARCHITECTURE.md) | position, workflow, layout, design decisions |
| [`COMPARISON_CONTRACT.md`](COMPARISON_CONTRACT.md) | the `cmp-0.1` result: keys, outcomes, evidence, validation |
| [`PAIRING_POLICY.md`](PAIRING_POLICY.md) | pairs, relationship modes, refusals |
| [`RULE_CATALOG.md`](RULE_CATALOG.md) | normalisation, every rule and quantity policy |
| [`SYNTHETIC_FIXTURE_GUIDE.md`](SYNTHETIC_FIXTURE_GUIDE.md) | the fixtures and honest notes on how they were made |
| [`TEST_MATRIX.md`](TEST_MATRIX.md) | requirement → test mapping |
| [`MANUAL_TESTING_GUIDE.md`](MANUAL_TESTING_GUIDE.md) | PowerShell, step by step, for the owner |
| [`KNOWN_LIMITATIONS.md`](KNOWN_LIMITATIONS.md) | what it cannot do, proposed Stage 07 changes |
| [`BACKEND_INTEGRATION_GAPS.md`](BACKEND_INTEGRATION_GAPS.md) | why nothing is integrated and what is undecided |

## Commands (PowerShell, from the project root `D:\منهج\year 4\graduation project`)
```powershell
cd "D:\منهج\year 4\graduation project"
$env:PYTHONIOENCODING = "utf-8"
New-Item -ItemType Directory -Force "D:\gq_tmp_cmp" | Out-Null          # the C: drive may be full
$env:TEMP = "D:\gq_tmp_cmp"; $env:TMP = "D:\gq_tmp_cmp"; $env:GQ_TMP = "D:\gq_tmp_cmp"

# 1 The comparison tests (145: unit, boundary and end-to-end through the seven real stages)
python -m pytest ragab_nlp\tests\comparison -q -p no:cacheprovider

# 2 The whole existing suite + the comparison tests (regression of the seven stages)
python -m pytest ragab_nlp\tests -q -p no:cacheprovider

# 3 Every case (34 synthetic + 7 dataset candidates), results versus the intended results
python ragab_nlp\evaluation\comparison_fixtures\run_comparison_cases.py

# 4 One comparison by hand (a documented partial receipt: 468 of 550)
python ragab_nlp\comparison\run_comparison.py `
  --a ragab_nlp\evaluation\results\comparison\stage_outputs\grn_partial\07_output.json `
  --b ragab_nlp\evaluation\results\comparison\stage_outputs\po_base\07_output.json `
  --fixture-manifest ragab_nlp\evaluation\comparison_fixtures\manifests\G04_grn_partial_receipt.json `
  --out-json "$env:TEMP\G04.json" --out-report "$env:TEMP\G04.md"
python ragab_nlp\comparison\run_comparison.py --check "$env:TEMP\G04.json"
```
Everything you can do step by step, with expected results and a checklist: [`MANUAL_TESTING_GUIDE.md`](MANUAL_TESTING_GUIDE.md).

## Where things are
| What | Path (under `ragab_nlp\`) |
|---|---|
| engine, rules, schema, CLI | `comparison\` · `config\comparison_rules.json` |
| tests (+ golden Stage 07 outputs, stage hash snapshot) | `tests\comparison\` |
| synthetic PDFs, case manifests, builders, runners | `evaluation\comparison_fixtures\` |
| generated seven-stage outputs, case results, summary | `evaluation\results\comparison\` (`stage_outputs\`, `results\`, `cases_summary.md`) |
| owner checklist (unticked) | `evaluation\comparison_manual_review\OWNER_CHECKLIST.md` |
| documentation | `docs\document_comparison\` |

## What was not touched
The seven stages, their configuration, models and thresholds · `config\comparison_pairs.json` · the readiness-audit folder `for Final doc comparison & Humen review\` · the dataset and the sample PDFs · every Backend file. `README.md`, `config\manifest.json` and `HANDOFF_CONTEXT.md` of `ragab_nlp` were **not edited** (they still say "no comparison"; see `KNOWN_LIMITATIONS.md` §D).
