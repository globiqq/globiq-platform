# Globiq — Search & Intelligent Retrieval research workspace

Status: **Wave 1 only (Notebooks 01–03).** Notebooks 04–08 are not started. Offline research; no production search engine, no API.
All qrels are **provisional (generated, not owner-approved)**; the held-out test split is **not scored** and is technically blocked until the owner records approval.

This workspace is **separate** from the immutable data repository (`../Data_Project_graduation`), which is only ever *read*; notebooks hash every file of it before and after running and assert nothing changed. Nothing here is staged, committed or pushed.

## Layout
```text
search-research/
  README.md  requirements-research.txt  pytest.ini
  config/research_config.json      # data path (relative), documented release id, seed, K values
  src/globiq_search/               # reusable, tested helpers (release check, projections, text normalization, lexical rankers, metrics, evaluation set, benchmark)
  tests/                           # automated tests (pytest)
  tools/                           # notebook sources (nbNN_cells.py) + build_notebooks.py
  notebooks/                       # 01, 02, 03 (.ipynb, executed, outputs saved)
  artifacts/{release,projections,evaluation,lexical}/   # versioned outputs, fingerprints, metrics
  reports/                         # WAVE01_REPORT.md, quality report, figures/
```

## Reproduce (PowerShell, from this folder)
```powershell
python -m pip install -r requirements-research.txt          # pinned versions (Python 3.12+; executed on 3.14.6)
# optional: point to another checkout of the data repository
# $env:GLOBIQ_DATA_ROOT = "D:\path\to\Data_Project_graduation"
python -m pytest                                            # automated tests
python tools/build_notebooks.py 01 --run                    # executes in a fresh kernel and saves outputs
python tools/build_notebooks.py 02 --run
python tools/build_notebooks.py 03 --run                    # ~8 min (312-configuration grid on dev)
```
Notebooks must run in order (02 reads 01's artifacts, 03 reads 02's). Set `PYTHONDONTWRITEBYTECODE=1` to avoid `__pycache__` folders.

## Owner approval gate
`artifacts/evaluation/approval.template.json` is a template. After reviewing `review_sheet_queries.csv` / `review_sheet_qrels.csv`, copy it to `approval.json`, set `approved: true`, `approved_by`, and keep the `dataset_fingerprint`. Any later change to a query or judgment changes the fingerprint and voids the approval. Only then can `benchmark.score_held_out` run.

## Known environment note
The data repository's own `python -m src.synthetic.marketplace_release validate` fails on this Windows checkout (CRLF working tree + git-ignored upstream inputs absent). `globiq_search.release.verify_release` performs the equivalent consumer-side checks (pointer, manifest, per-artifact SHA-256/size after CRLF→LF folding, JSON Schemas, counts). Details: Notebook 01 §1 and `reports/WAVE01_REPORT.md`.
