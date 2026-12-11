# excel_reconciliation — deterministic Excel trade reconciliation (local MVP)

Two `.xlsx` workbooks → safe intake → proposals (worksheet, identity, column roles) → the user's confirmed mapping → rule-based reconciliation (exact decimals, B − A) → findings with exact, re-verified cell evidence → `reconciliation.json`, `report.md`, `findings.csv`. No LLM, no model, no network; formulas and macros are never executed. Synthetic data only.

```powershell
Set-Location "<repo>\services\document-processor"
D:\anaconda\python.exe -m excel_reconciliation demo --out-dir D:\gq_tmp_xl\demo       # synthetic golden path with the bundled tester confirmations
D:\anaconda\python.exe -m excel_reconciliation inspect --file excel_reconciliation\fixtures\synthetic\SYN-A_po_outstanding_details.xlsx
D:\anaconda\python.exe -m excel_reconciliation reconcile --a A.xlsx --b B.xlsx --mapping mapping.json --out-dir out
D:\anaconda\python.exe -m excel_reconciliation generate-synthetic                     # rewrites fixtures/synthetic (deterministic)
D:\anaconda\python.exe -m unittest discover -s excel_reconciliation/tests -t .
```

`fixtures/synthetic/` holds two generated workbooks (313 and 310 data rows), the generator's manifest of injected cases (a test oracle the engine never reads) and `golden_mapping.json` (the tester's confirmations for the golden path). Full documentation: [`docs/05-contracts/excel-trade-reconciliation/`](../../../docs/05-contracts/excel-trade-reconciliation/README.md).
