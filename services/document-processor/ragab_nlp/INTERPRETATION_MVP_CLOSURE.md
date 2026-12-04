# Stage 05 Interpretation — MVP Closure (draft, awaiting manual acceptance)

**Status: Implemented — Pending Manual MVP Acceptance.**
Date of implementation and automated verification: 2026-11-28. **Manual acceptance has NOT been given**; it can only follow the project owner's own run of the tests in [`INTERPRETATION_MANUAL_TESTING_GUIDE.md`](INTERPRETATION_MANUAL_TESTING_GUIDE.md). This file must not be read as an approval.

> **Owner-reported note (2026-11-29), status line above unchanged:** the project owner reported running the Stage 05 manual demonstration from the documented `run_interpretation_demo.py` commands: 47/47 scenarios, 529/529 checks, 41/41 isolated, 6/6 active-ML end-to-end, 684 passed, 0 failed. Stage 05 may be described as *manually demonstrated for the graduation MVP (owner-reported)*. No signed approval or results sheet was provided or invented, the rest of the manual guide (C-, P-, X-, N-tests) was not reported as run, and this is not production readiness.

## 1. What was delivered

A separate, deterministic, versioned Stage 05 (`ragab_nlp/interpretation/`, rules `interp-0.1.0`) that consumes Stage 04 Extraction output only and adds `interpretation_status`, interpreted value, rule id, rule version and the unchanged source reference to every value. Details: [`INTERPRETATION_IMPLEMENTATION.md`](INTERPRETATION_IMPLEMENTATION.md).

## 2. Owner decisions implemented (2026-11-28)

| Decision | Implemented as |
|---|---|
| Q1 ACCEPT: typed amounts, quantities, tax rates, dates, total weight → kg; the rest unchanged | scope lists in the rules file; INT-X1 pass-through |
| Q2 ACCEPT: conservative decimal-separator policy | INT-A1, INT-A2 (structure first, same-document evidence second, else ambiguous with alternatives) |
| Q3 ACCEPT: rule N7 for dates | INT-D1…D4 (same-separator, same-document evidence only; locale never used) |
| Q4 ACCEPT: no ISO code from a bare symbol | INT-C1…C4 |
| Q5 DEFER: no quantity × price, no subtotal/tax/freight checks | not implemented; recorded as DEF-1, DEF-2 and in the manifest (OI-28); a test asserts they are absent |
| Q6 ACCEPT: keep Extraction states; separate `interpretation_status`; keep raw value, source references, rule id and version; never silently modify or confirm | every record; INT-S1; automatic checks in every demo scenario and in the automated tests |

## 3. Evidence collected by the assistant (2026-11-28; not manual acceptance)

| Check | Result |
|---|---|
| Stage 05 automated tests | 179 passed (109 readers, 32 stage contract, 38 end-to-end with the active ML model incl. CLI) |
| Whole project | 684 passed (earlier 505 unchanged + 179); no existing test modified |
| Demo runner | 47/47 scenarios, 529 checks, PASS; includes six end-to-end runs PDF → Intake → Reading → Understanding (active ML `tfidf-logreg-378bf20cb5e6`, threshold 0.26) → Extraction → Interpretation |
| Every PowerShell command of the manual guide | executed in a fresh session; outputs as documented |
| ML configuration | unchanged; a missing model is an error (exit 2), never a rules fallback |

## 4. Not verified (the honest list)

- **Nothing was run by the project owner.** Manual acceptance is pending.
- All documents are **synthetic**; no real trade document was interpreted; no real-world accuracy is claimed or measured.
- The manual material shows invoice, purchase order and packing slip only. Credit note, shipping order and goods received note are covered by automated tests, not by a manual demo PDF.
- No OCR-derived (scanned page) document was interpreted; text-layer PDFs only.
- Rule choices (tables of currency names, weight units, month names; the two extra statuses `passed_through` and `not_processed`) are proposals that go beyond the owner's minimum list and need approval (OI-28).

## 5. Known limitations

1. Currency is never inferred from `€`, `$`, `£`: most amounts end with an empty currency code unless a code or name is printed with them. A document-level code is not propagated (DEF-5).
2. **Deferred by the owner (Q5):** quantity × unit price and subtotal + tax + freight consistency checks (DEF-1, DEF-2).
3. Weight: only kg and an explicitly worded metric tonne; bare `ton(s)` ambiguous; pounds, grams, ounces unsupported; net, gross and item weights not converted (DEF-3, OI-07).
4. Signed numbers, parenthesised negatives, ranges, periods, 2-digit years, several numbers in one value: unsupported (DEF-4).
5. Month names only in English and French; day/month order is never guessed from the language.
6. Extraction 0.1 gives **no source reference to ambiguous item cells**; Interpretation cannot supply one (relevant for Stage 06 Evidence). Evidence lists can contain duplicate entries, which are copied unchanged.
7. Ambiguity depends on the document: a `1,234` that is ambiguous alone is resolved when the same document has an unambiguous decimal-comma amount (rule Q2), by design.
8. The rules file was added without a `config_version` bump (OI-28); the owner decides whether the version policy requires one.

## 6. Stage 04 documentation discrepancies — recorded separately (Stage 04 is NOT reopened)

Found while preparing Stage 05; **nothing was changed**; recorded as OI-29 in the manifest. They concern documents, not the Stage 04 implementation or tests.

| # | Discrepancy | Where |
|---|---|---|
| 1 | There is no `EXTRACTION_MVP_CLOSURE.md`, although a Stage 04 closure document was requested | repository root of `ragab_nlp/` |
| 2 | `README.md` says the configuration set is version `0.4.0`; `config/manifest.json` and every config file say `0.4.1` | README section 2 and section 10 |
| 3 | The manifest has no history entry for the SPRL party-label fix (the label `sprl` in `config/party_role_rules.json`; three tests in `tests/understanding/test_party_roles.py`) | `config/manifest.json` |

Whether and when to correct them is the owner's decision.

## 7. Decisions needed from the owner

1. Run the manual guide and report PASS/FAIL per test (the only way to move from "Pending Manual MVP Acceptance").
2. Approve or change the proposals in OI-28 (two extra statuses; rule tables; whether the new config file requires a `config_version` bump).
3. Decide whether the three Stage 04 documentation discrepancies should be corrected.
4. Decide whether credit note, shipping order and GRN need manual demo PDFs before acceptance.

## 8. Next step

Wait for the owner's manual test results. **Stage 06 Evidence has not been started**, and nothing from Stage 06 or Stage 07 is implemented.
