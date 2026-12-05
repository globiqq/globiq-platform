# Known limitations — Document Comparison 0.1

Status: Implemented — Pending Owner Manual Verification. This is a **controlled synthetic-document MVP**, not a document-matching system, not production-ready and not accepted by the owner. Labels: **[FACT]** observed in code/runs, **[ASSUMPTION]**, **[OPEN]** owner decision, **[PROPOSAL]** not implemented.

## A. What the evidence can and cannot support
1. **[FACT] All data is synthetic.** The fixtures and the dataset documents (AdventureWorks/Northwind-style synthetic rows) say nothing about real documents, real OCR output or real-world accuracy. No rate (match, refusal, defect) is claimed anywhere.
2. **[FACT] 41 cases and 145 tests are a small, designed sample.** "MET" means the engine returned the result the case was *designed* to return; one expectation (IP03) was revised after the first run, with the reason recorded in the fixture guide.
3. **[FACT] Evidence is block-level only** (Stage 06): a finding points at the text block that holds a value, not at the word. `location_verified` says "this block exists in this PDF", not "the value is correct".
4. **[FACT] The relationship is declared, never established.** A fixture assumption makes a comparison runnable; a dataset candidate stays unverified. Nothing can say two real documents belong together; the dataset has no link column (audit).

## B. Input limits that come from the seven stages (not fixed here; Stage 07 and the others were not changed)
5. **[FACT] Stage 07 `processed` does not mean the table or the values are right.** The audit found shipping orders with unaligned rows reported as `processed` without an attention flag. The engine adds conservative checks (untrusted rows are never joined; a difference on them is never a MISMATCH; they block "matched"), but it can only react to what Output records. A table error that Output records as a clean `resolved` row is invisible to the engine.
6. **[FACT] The shipping-order issuer is not carried by Stage 07** (resolved in Stage 03, dropped before Output). `IS-02` therefore always reports `MISSING_VALUE`, and the one party difference that distinguishes the audit's S05 pair cannot be seen from Output. **[PROPOSAL, not implemented]** carry Stage 03 parties into Output.
7. **[FACT] The GRN has no buyer/receiver field in Output** (`GP-03` always `MISSING_VALUE`).
8. **[FACT] Units are rarely printed** (dataset GRNs/POs print none). The default policy compares the numbers and flags `UNITS_NOT_STATED`; whether that is acceptable, or the comparison should be refused (the audit's recommendation), is **[OPEN]** (owner decision 6). `--strict-units` implements the refusal.
9. **[FACT] Currency is mostly a bare symbol** (`£`, `$`): Interpretation never turns a symbol into a code, so money checks carry `CURRENCY_SYMBOL_ONLY` and an amount in two different symbols is `NOT_COMPARABLE`.
10. **[FACT] Extraction depends on the PDF's text-block structure.** While building the fixtures, a party block drawn as one block made the supplier name swallow its address lines; the engine flagged it (`NAME_PARTIAL_OVERLAP`) instead of matching. Not changed. Three of the five dataset invoices in the audit and several first-draft fixtures scored below the classifier's 0.26 threshold, which shows how thin the margin is for invoices; refusals are preserved, never rescued.
11. **[FACT] Day/month-ambiguous dates stay `AMBIGUOUS`** (supporting checks); the engine never re-decides Interpretation's order.

## C. Scope the engine does not cover
12. **No aggregation:** one invoice with two packing slips is two separate comparisons; shipments are never summed; there is no verdict for "all shipments together". **[OPEN]**.
13. **No arithmetic across lines** (quantity × price, subtotal, tax, freight): Stage 05 deferred it (OI-28); line totals (`col_amount`) are not compared.
14. **No tolerance, rounding or date window**, by design; any difference in the 3rd decimal is a difference.
15. **No business rules were approved:** partial receipt, over-receipt, partial shipment, partial credit, early receipt, "late" receipt (not evaluated), price adjustment credits — all are `REQUIRES_REVIEW` defaults. Which of them is acceptable, and by whom, is not decided.
16. **Material vs supporting, the required checks, the category ordering and the "any REQUIRES_REVIEW blocks matched" rule are engineering defaults** (see `ARCHITECTURE.md` §4), unapproved.
17. **Only the five configured pairs.** Purchase order ↔ commercial invoice, Invoice ↔ Packing **List**, B/L, L/C and the other documented comparisons are refused, not approximated. `packing_slip` is not `PACKING_LIST`.
18. **Text-layer PDFs only** (the stages' own limit); scanned pages need OCR, which does not exist in this pipeline.
19. **The comparison result is not an approval, not a compliance certification and carries no legal, banking or customs meaning.** Human review (who sees it, who may correct, re-checking after a correction — rule C3) is **not implemented**.

## D. Implementation notes the owner should know
20. **Running the existing test suite regenerates `evaluation/results/output_demo/`** (24 files) because an existing Stage 07 test runs `run_output_demo.py`. That is existing behaviour, not changed here; it rewrites demo outputs from the same PDFs (no earlier copy was kept, so byte-identity with the previous files was not checked).
21. **The stage-hash test pins 56 files** at the moment this phase was completed. It proves no stage file changed afterwards; before that, the claim "no stage, configuration, model or threshold was edited" rests on file modification times (only `config/comparison_rules.json` changed under the stage and configuration folders today) and on my own record of the edits made. There is no version control in this folder.
22. **`README.md`, `config/manifest.json` and `HANDOFF_CONTEXT.md` were not edited** and still say "no comparison exists". Updating them (and the open-items register) is a documentation follow-up that needs the owner's go-ahead.
23. **The audit's two runner defects** (dash raw value expectation, `column: null` display crash) were **not** triggered by the new fixtures and were **not** fixed.
24. **Golden test outputs (1.6 MB) are committed under `tests/comparison/golden_outputs/`** so unit tests run in seconds; `test_e2e_pipeline.py` detects when they go stale.
25. **Temp:** the C: drive was nearly full; runs used `D:\gq_tmp_cmp` (safe to delete).

## E. Proposed but unimplemented Stage 07 (or earlier-stage) changes — each needs the owner's explicit approval and a new acceptance round
* carry Stage 03 issuer/parties into Output (shipping order issuer; GRN buyer);
* add an attention reason for unaligned/ambiguous table rows so Output no longer reports a clean `processed` over a broken table;
* a unit policy (print-or-refuse) and a `uom` extraction check;
* the audit's other proposals (a business document version; cell-level evidence boxes).
