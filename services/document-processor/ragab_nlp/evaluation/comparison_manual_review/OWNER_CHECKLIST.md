# Owner checklist — Document Comparison 0.1 (deliberately left UNTICKED)

This checklist is for **you**. Nothing here was ticked by the assistant, and no document records owner acceptance. Steps and commands: `docs/document_comparison/MANUAL_TESTING_GUIDE.md`. All documents are synthetic.

Date: ______  Checked by: ______

## A. Reproduce
- [ ] M1 the fixture PDFs rebuild byte-identically (`build_fixtures.py --check` → YES, 31 files)
- [ ] M2 the comparison tests pass on my machine (`pytest ragab_nlp\tests\comparison`)
- [ ] M3 the whole existing suite still passes (`pytest ragab_nlp\tests`) — note it rewrites `evaluation\results\output_demo\`
- [ ] M4 my own seven-stage run of the fixtures completed (`run_fixture_pipeline.py --out …`)
- [ ] M5 every case result matches the intended result (`run_comparison_cases.py …` → MET 40, UNJUDGED 1)

## B. Read the results (open the `.md` reports)
- [ ] G01 matched: the report says *matched within the checked scope*, shows the ASSUMED relationship label, and still lists GP-03 as not compared
- [ ] G04 partial receipt: `GP-13` is **REQUIRES_REVIEW** (468 of 550), not MISMATCH and not MATCH
- [ ] G03 / G07: a real difference is reported although the relationship is *assumed*
- [ ] IP04 / IP07a / IP07b: partial shipments are for a human; shipments are not summed
- [ ] IP05: different units are NOT_COMPARABLE, nothing converted
- [ ] G10 / IS03: a row with an empty cell blocks "matched" and no MISMATCH is claimed on it
- [ ] G11: the refused document stays refused (score below 0.26) and nothing is compared
- [ ] G12 / U02: unsupported combinations are refused, no pair was added
- [ ] G13: no declared relationship → refused although the documents agree
- [ ] DS05: the uncertain dataset pair does **not** come out matched; DS01–DS05 are all labelled EXPERIMENTAL / unverified
- [ ] In every report: "not an approval", relationship *not verified*, evidence ids and page/block shown

## C. Inspect evidence
- [ ] For one finding I opened the Stage 06 evidence report / annotated PDF of both documents and found the cited block on the page

## D. Decisions I must take (listed, none taken by the assistant)
- [ ] unit policy: default "compare numbers, flag `UNITS_NOT_STATED`" or refuse (audit decision 6; `--strict-units` exists)
- [ ] accept / change the defaults in `ARCHITECTURE.md` §4 and the partial-receipt / partial-shipment / partial-credit handling (all REQUIRES_REVIEW)
- [ ] category 3 dataset candidates: compare in experimental mode (current) or refuse
- [ ] how a runtime relationship is established (audit decisions 1 and 3)
- [ ] approve (or not) a separate proposal to extend Stage 07 (shipping-order issuer, GRN buyer, table-alignment attention, unit policy)
- [ ] update `README.md` / `config/manifest.json` / `HANDOFF_CONTEXT.md` (not done)
- [ ] whether to keep the golden outputs (1.6 MB) in `tests/comparison/golden_outputs/`

Owner notes: ______________________________________________
