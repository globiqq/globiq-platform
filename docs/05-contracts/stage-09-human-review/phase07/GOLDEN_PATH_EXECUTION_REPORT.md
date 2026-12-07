# Stage 09 Phase 07 - Golden-path execution report

**What was proven:** select/upload two PDFs -> actual seven-stage processing of each -> Stage 08 comparison -> Review Workspace -> human-readable and JSON report. Synthetic documents only. Not a Backend integration, not an approval.

No step loads a pre-generated Stage 08 output. The two PDFs are processed by the existing stages inside the run (about 2.5 s per document on the author's machine); the comparison runs on the two Stage 07 files those runs just wrote.

## 1. The case

`IP03_invoice_packing_quantity_discrepancy`: Invoice (`inv_base.pdf`) versus Packing Slip (`ps_short9.pdf`), declared by the tester as one synthetic test transaction. Expected before running anything: Stage 08 outcome `potential_mismatch`, SKU `BK-R201`, invoice quantity 10, packing slip quantity 9.

| | First document | Second document |
|---|---|---|
| File | `inv_base.pdf` (bundled sample) | `ps_short9.pdf` (bundled sample) |
| SHA-256 | `a1082f697f19773dad9253c66536a21f47991005da7114dba7f69de6c392a78e` | `1c71641ddf495eac71288153b301022bd8408bde2d0a527eddb9347ef5b1614a` |
| Document id | `doc_a1082f697f19` | `doc_1c71641ddf49` |
| Output id | `out_8cb887d62cae4546` | `out_d0051a118ab20af8` |
| Type / classifier | `invoice`, uncalibrated score 0.2917 against the unchanged threshold 0.26 | `packing_slip`, 0.2843 against 0.26 |
| Seven stages (native words) | accepted, completed, understood, extracted, interpreted, evidenced, processed | the same |

Digests equal the digests in the fixture manifest; the source PDF is re-hashed by the worker after processing (`source_unchanged: true`).

## 2. Actual Stage 08 result (not forced)

- Comparison `cmp_65780a8e2e3cb209`, status `compared`, category **`potential_mismatch`**, findings: MATCH 8, **MISMATCH 1**.
- `IP-12:BK-R201`: **MISMATCH**, reason `QUANTITY_DIFFERS`. Invoice raw `10`, normalized `10` (evidence `ev_1f468e46e29c5849`, page 1, `location_verified`); packing slip raw `9`, normalized `9` (evidence `ev_a838096bb0d5d6b6`, page 1, `location_verified`). Explanation from the engine: "Invoiced 10 versus shipped 9 and the packing slip shows no shortfall against its own ordered quantity."
- `IP-12:HL-K330`: MATCH (20 versus 20, no unit printed on either document, flagged `UNITS_NOT_STATED`).
- Relationship: `synthetic_fixture_assumed`, "ASSUMED - NOT verified", `independently_verified: false`.
- Stage 09 advisory built (`stage09-advisory/1`), non-authoritative, Backend binding `UNRESOLVED`, packing slip family mapping `POLICY_BLOCKED`.
- Report content digest `c5c0df6cde7897bfb0ffe1d654e5270a47e404b6ef0801809887854a1abedc64`, identical in every repeat run (scenario S13) and across separate invocations.

## 3. Three ways it was exercised

| Path | How | Result |
|---|---|---|
| Automated, in process | `local_agent/tests/acceptance.py` scenario S02 (16 assertions) | PASS |
| Automated, over HTTP | `test_workflow_e2e.py::HttpGoldenPathTests`: **upload** both PDFs as raw bytes, `POST /runs`, poll, read, download `report.json`, `report.md`, PDFs, evidence report | PASS |
| Real browser UI | headless Chrome driven through the DevTools Protocol against the Vite dev server and the live agent: opened the start page, chose the scenario, ticked the declaration, pressed Run, waited, read the Review Workspace | PASS: navigated to `/dashboard/documents/review?local=run_...`, the finished run showed both identities, seven stages, `Potential mismatch`, the `IP-12` finding and evidence; no console errors; no horizontal overflow at 390 px |

The browser run is the author's, in Chrome only, on one machine. It does not replace the Founder's manual run (`FRONTEND_MANUAL_ACCEPTANCE_GUIDE.md`).

## 4. Artifacts

Evidence copies are in [`evidence/S02/`](evidence/S02/report.md) ([`report.json`](evidence/S02/report.json) is the machine report). They contain no local path. The step-by-step assertions are in [`E2E_TEST_MATRIX.md`](E2E_TEST_MATRIX.md#s02---golden-path-invoice-quantity-10-versus-packing-slip-quantity-9-ip03).

## 5. What this does not show

Anything about real documents, real OCR, the Backend, authorization, custody, PostgreSQL or Human Review decisions. A matching or mismatching result here says nothing about a real shipment.
