"""Excel Trade Reconciliation (Document Agent, spreadsheet path) - deterministic, LOCAL, synthetic-data-first.

A separate processing path next to the seven PDF NLP stages in ``ragab_nlp/``. It does not use or change any PDF stage.

    intake      safe .xlsx validation (package checks, limits, no macros, no DTDs, no formula execution) and read-only parsing
    identity    proposed document type and company identity, with the cells that support them (never from the file name)
    mapping     proposed column roles from header text, header dates and the workbook's own formulas; user-confirmable
    normalize   item codes, dates, decimal quantities and amounts, return expressions, empty / error / formula cells
    reconcile   item matching independent of row order, typed comparisons with exact decimals, typed explanations
    evidence    exact cell references bound to the workbook's SHA-256, independently re-checked; bounded grid windows
    report      reconciliation.json (deterministic), report.md, findings.csv

No LLM, no model, no embeddings, no network. Nothing here approves, settles or closes anything.
"""

ENGINE_NAME = "globiq.excel_reconciliation"
ENGINE_VERSION = "xl-recon/0.1.0"
RESULT_SCHEMA = "xl-reconciliation-result/0.1"
PROPOSAL_SCHEMA = "xl-inspection/0.1"
MAPPING_SCHEMA = "xl-mapping/0.1"
RULESET_VERSION = "xl-rules/0.1"
