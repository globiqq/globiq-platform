# Handoff context for a new chat (written 2026-11-24)

Read this first, then `README.md` (status, results, open items), `config/manifest.json` (decisions, version policy, open-items register) and `MANUAL_TESTING_GUIDE.md` (working commands). Project root: `D:\منهج\year 4\graduation project`. Windows, PowerShell. Python 3.14.6, pymupdf 1.28.2, requests 2.34.2, pytest 9.0.3. Run tests with `$env:PYTHONDONTWRITEBYTECODE="1"; python -m pytest ragab_nlp/tests -q -p no:cacheprovider` (369 passed on 2026-11-23).

## Who and what
Mohamed Ragab's NLP/PDF workstream (`ragab_nlp/`) of Globiq's Document Agent (shared with Asmaa, OCR/CV). Pipeline: 1 Intake, 2 Reading, 3 Understanding, 4 Extraction, 5 Interpretation, 6 Evidence, 7 Output.

## Standing rules (from the owner; keep applying them)
- Edit only what the task allows. Never modify `documentation/`, datasets or sample PDFs. Never modify `prepearing_for_the_project/Trying_company_data.py`. Do not delete `D:\montage_never_used_2` (a stray `x.py` is there; the owner handles it).
- The 12 core fields and the 5 comparison pairs must not change. Invoice = Commercial Invoice = canonical id `invoice`.
- The general Ragab-Asmaa technical contract stays DEFERRED (owner decision 2026-11-20); the only exception is the OCR handoff v0.1 (approved 2026-11-21, a starting proposal, not final).
- Do not claim real-document accuracy or real OCR accuracy: all results come from a template-generated dataset and generator labels; no OCR engine output exists; Track B (real human-reviewed PDFs) has no documents.
- Never claim a test passed unless it was run. No invented dataset facts. No ZIP unless asked.
- Do not fix the Reading rotation issue (OI-25) unless told to; do not tune rules on held-out or Track B documents (that makes them development data).
- Raw values only until Stage 5: no normalization, no currency from `$`, no unit assumptions, no consignee=buyer, no shipper=supplier, no order number as PO number.
- Do not use the model's earlier approvals as the owner's approval: proposals stay proposals until the owner says so.

## State of the pipeline
| Stage | Status |
|---|---|
| 1 Intake | built, 16 tests |
| 2 Reading | built, run by hand only, no tests, OI-25 unfixed |
| 3 Understanding | built: type by rules; OI-22 fix (item tables from column headings + geometry, party headings); Phase 3 party roles (proposal); 98 tests |
| 4 Extraction 0.1 | built for invoice, purchase order, packing slip, shipping order, credit note, GRN; raw values with references; 44 tests; scored vs generator labels only |
| 5 Interpretation, 6 Evidence, 7 Output | NOT started (rules in `normalization_rules.json` unused by code) |
| OCR handoff v0.1 | my side done (renderer, validator, adapter, merger, package builder; 190 tests, synthetic only); package is `for_asmaa_elbelsha.zip` + `for_asmaa/` in the project root |
| ML (TF-IDF + LogReg) | separate experiment, not wired in |
| Manual testing | `evaluation/manual_review/inspect_document.py` (HTML/PNG overlay report + party-role table), `make_synthetic_pdfs.py`; Track B: `evaluation/real_pdf_eval/prepare_track_b.py`, `annotation_template.json`, `run_track_b.py`; 11 tests |

Config version is 0.4.0 (11 files; `party_role_rules.json` and `extraction_rules.json` are proposals). 26 open items: 25 open, 1 closed (OI-12).

## Key results (generator labels, NOT real documents)
- Classification on 1,300 cached documents: 1,297 right, 3 unresolved, 0 wrong.
- Extraction development (train): header values 3,161 right / 1 wrong; item rows 1,270/1,270 found, 1,215 fully right, 55 ambiguous.
- Held-out with frozen rules: 2,545 right / 36 wrong; rows 972/972 found. One fix after seeing it (a party name wrapped before its legal form) gave 2,578 / 3, so that case is no longer independent. Frozen-rules files are kept as `*_frozen_rules.*` in `evaluation/results/`.

## Known defects and open points (recorded, not fixed)
- F-1: party heading and address in one block puts the address inside the name (synthetic file).
- F-2: legal form `SPRL` missing from `issuer_evidence.legal_forms` (real: `train__credit_note__12`).
- F-3: column heading wrapped over two blocks ("Weight / (kg)") gives an unknown column and an ambiguous row (real: `validation__shipping_order__0`).
- OI-22 still open for (b) title region on page 2+, (d) split titles, (e) mixed-meaning supporting label ids. Parts (a), (c), (f) fixed; closure PROPOSED, not decided.
- OI-19 party-role conventions (guide 05 section 6.2) are a proposal; OI-26 Extraction limits; OI-25 Reading rotation; OI-24 OCR limits; OI-23 Track B set missing.

## Where things are
- Evaluation caches (OS temp folder): `%TEMP%\ragab_nlp_eval_cache` (1,300 Reading results), `%TEMP%\ragab_nlp_truth_cache` (generator answer keys, evaluation only), `%TEMP%\ragab_nlp_intake` (downloaded PDFs). They may be cleared by a reboot; `inspect_document.py --from-dataset` and `extraction_truth.py` refetch (network, HTTP 429 possible).
- Outputs of manual runs: `manual_review_output\` in the project root (outside `ragab_nlp/`).
- Documentation copy for GitHub: `Ai docs\` and `Ai docs.zip` in the project root (docs only, no code, config or PDFs).
- Private, never package or share: `evaluation/ocr_samples/private/`, `evaluation/ocr_samples/sample_set_report.md`.
- Scratch scripts used for validation live outside the repo (session scratchpad) and may be gone: the config validator (360 checks passed on 2026-11-23) is not in the repository.

## Next steps (owner decisions first)
1. Owner approves or corrects: party-role conventions, `extraction_rules.json`, closing OI-22 (a), (c), (f).
2. Collect and have reviewed a small set of real text-based PDFs for Track B (`MANUAL_TESTING_GUIDE.md` section 5), then run `run_track_b.py`.
3. Decide on F-1 to F-3 and OI-22 (b), (d), (e) (changing rules turns affected documents into development data).
4. Then Stage 5 Interpretation (needs: currency approach, accepted weight units OI-07, ambiguous-date rule).
