# Wave 1 report — Search & Intelligent Retrieval research (Notebooks 01–03)

Status: **complete, awaiting owner review.** Notebooks 04–08 not started. Nothing staged, committed, pushed or uploaded.
All relevance judgments are **provisional (generated, not owner-approved)**. The held-out test split was **not scored**.

## 1. Inputs and fingerprints (actual)
| Item | Value |
|---|---|
| Data repository | `Data_Project_graduation` @ `5e35abf4fab021c9e69042e77abea6404ba43798` (branch `main`); only change in the working tree is the untracked `Globiq_Search_Research_Plan.md` (not created by this work) |
| Release | `sm06b-c2416a5cf4dae52c21fa01a1645ac5be2e91647a31c7d3f3b1ce6a9b919f21bc` = documented release |
| Pointer / manifest SHA-256 (LF-normalised) | `6f131cc6295943e70bf81a920f06fa4a7955bf1ea24c5646c82389bf93f35c86` (matches documentation) |
| Research release fingerprint | `artifacts/release/release_fingerprint.json` → `research_release_fingerprint` |
| Evaluation dataset fingerprint | `sha256:831647439977f2fe545b43d…` (full value in `artifacts/evaluation/evaluation_manifest.json`) |
| Counts verified | 279 products · 500 companies · 932 listings (792 active / 96 out-of-stock / 44 inactive) · 92 markets · 500 roles · 1,672 associations · 558 RFQs · 835 offers |
| Source unchanged | SHA-256 of all 233 data-repository files identical before/after every notebook and before/after the whole session |

**Important validation finding.** The official command `python -m src.synthetic.marketplace_release validate` **fails on this checkout** (`SM06_EXECUTION_ERROR: Company-stage input check failed: planning artifact hash or size mismatch`). Cause: `core.autocrlf=true` makes working-tree bytes CRLF while the recorded hashes are LF-based, and upstream Trade Intelligence inputs in git-ignored `data/processed/` are absent. I did not modify the repository to "fix" this. Instead `globiq_search.release.verify_release` independently verified: pointer == immutable manifest; every one of the 11 artifact SHA-256 values and sizes (after CRLF→LF folding); all 10 JSON Schemas; every expected count. **All 37 checks pass.** This is a consumer-side equivalent, *not* the official command — please confirm that is acceptable.

## 2. File inventory (`search-research/`, 6.8 MB)
| Path | Contents |
|---|---|
| `README.md`, `requirements-research.txt`, `pytest.ini`, `config/research_config.json` | workspace docs, pinned deps, configuration |
| `src/globiq_search/` (13 modules) | `release` (verification/fingerprint/hash-diff), `loader`, `projections` (product/listing/company, A/B/C/C_lite, join audit), `textnorm` (boilerplate, Arabic, tokenization, codes, spell-correction), `constraints` (Decimal filters), `lexical` (exact, overlap, TF-IDF, BM25, char n-gram, exact-first), `metrics`, `query_bank` (concept maps + query specs), `evalset` (drafting, split, validation, fingerprint, approval gate), `benchmark`, `envinfo`, `plotstyle`, `config` |
| `tests/` (9 files, **90 tests**) | see §4 |
| `tools/` | `build_notebooks.py`, `nb01_cells.py`, `nb02_cells.py`, `nb03_cells.py` (notebook sources) |
| `notebooks/` | `01_search_data_analysis.ipynb`, `02_search_evaluation_dataset.ipynb`, `03_lexical_search_benchmark.ipynb` — executed, outputs saved |
| `artifacts/release/` | `release_fingerprint.json` (incl. official-validator outcome + all checks), `environment_nb01.json` |
| `artifacts/projections/` | `{product,listing,company}_projection.jsonl`, `projection_manifest.json`, `field_mapping.json`, `representation_comparison.csv` |
| `artifacts/evaluation/` | `queries_dev/test.jsonl`, `qrels_dev/test.jsonl`, `rubric.md`, `coverage_report.json`, `review_sheet_queries.csv`, `review_sheet_qrels.csv`, `pooling_audit_for_review.csv`, `evaluation_manifest.json`, `approval.template.json` (**no `approval.json`**) |
| `artifacts/lexical/` | dev metrics (CSV/JSON, by type/normalization/final config), `tuning_grid_results_dev.csv` (312 configs), `dev_per_query_metrics.csv`, `dev_ranked_results_top10.jsonl`, `error_analysis_dev.csv`, `dev_paired_bootstrap.csv`, `timing_report.json`, `frozen_lexical_config.json`, `environment_nb03.json` |
| `reports/` | `01_data_quality_report.json`, `test_results.txt`, `figures/` (15 PNG), this report |

## 3. Reproduction (PowerShell, from `search-research/`)
```powershell
python -m pip install -r requirements-research.txt
$env:PYTHONDONTWRITEBYTECODE = "1"
python -m pytest                                  # 90 tests
python tools/build_notebooks.py 01 --run          # ~15 s, fresh kernel, saves outputs
python tools/build_notebooks.py 02 --run          # ~20 s
python tools/build_notebooks.py 03 --run          # ~8 min (312-config dev grid)
# optional other checkout: $env:GLOBIQ_DATA_ROOT = "D:\path\to\Data_Project_graduation"
```
Environment used: Python 3.14.6, Windows 11 (10.0.22631), Intel64 Family 6 Model 167, 12 logical CPUs; numpy 2.4.6, pandas 3.0.3, scipy 1.18.0, scikit-learn 1.9.0, matplotlib 3.11.0. No models downloaded, no network used.

## 4. Actual execution and test results
| Notebook | Result |
|---|---|
| 01 | 0 errors; all cells executed; all joins 0 orphans / 0 row multiplication; source-unchanged assertion passed |
| 02 | 0 errors; 159 queries (110 dev / 49 test, 30.8 % test), 908 judgments (611 dev / 297 test); 18 validation checks pass; regeneration byte-identical |
| 03 | 0 errors; 30/30 code cells executed; rerun on fresh indices gives identical rankings; held-out scoring attempt **blocked as designed** |

**pytest:** `90 passed in ~16 s` (`reports/test_results.txt`). Covered: unique IDs; join cardinality; schema/projection columns; null preservation; status handling (888 visible / 792 active); reproducibility; source unchanged; tamper detection on release artifacts; exact code (leading zeros, dotted, heading prefix, dropped-zero miss); deterministic ties (also under shuffled input); empty query; no-match; duplicate IDs; inactive exclusion for every method; hand-computed BM25 / P / R / MRR / nDCG; Decimal constraint boundaries; family-split leakage and dangling-reference detection; approval gate (absent / wrong fingerprint / unnamed approver / corrupt file); held-out scoring and tuning-on-test refusal; artifact hashes. Tests were run only on the final code state; Notebook 03's text-only edits after its last execution (three corrected sentences in a markdown cell) did not change any code or output.

## 5. Findings (all on synthetic data; dev split; provisional labels)
**Data (Notebook 01).** Release is internally consistent. Listing text is a pure function of its product: 888 visible listings carry only 279 distinct texts, so text cannot order listings within a product. Reference description is the load-bearing text (product distinct-text ratio A 0.746 → B 1.000); the templated specification text (C) raises nearest-neighbour similarity (0.486 → 0.565). 233/279 product names are the generic `Synthetic trade sample for …`. No Arabic text exists anywhere. Visibility ≠ eligibility (888 vs 792; 22 inactive listings hold stock). Prices/stock/MOQ are strings needing `Decimal`; `maximum_order_quantity` is always null; 22 codes would be corrupted if parsed as integers.

**Evaluation set (Notebook 02).** 159 queries, 10 types, EN/AR/mixed, product/listing/company, exhaustive provisional judgments from a hand-authored concept map, zero family leakage, 3 expected behaviours (133 results / 16 no-match / 10 clarification), 5 queries declaring constraints the data cannot express.

**Lexical baseline (Notebook 03; dev nDCG@10, 91 eligible queries, 39 families).**
| Method (tuned on dev) | nDCG@10 | Recall@10 | MRR |
|---|---|---|---|
| exact only | 0.166 | 0.176 | 0.176 |
| overlap (simple baseline) | 0.650 | 0.678 | 0.687 |
| word TF-IDF | 0.647 | 0.684 | 0.679 |
| BM25 | 0.672 | 0.686 | 0.711 |
| char n-gram TF-IDF | 0.674 | 0.723 | 0.703 |
| exact-first + char n-gram | **0.720** | 0.767 | 0.745 |

Reliably distinguishable only: BM25 > word TF-IDF (+0.025, CI [0.007, 0.048]) and exact-first > char alone (+0.046, [0.014, 0.088]). Arabic: exactly 0 for every variant (0 Arabic tokens indexed). Lexical systems answer 67–83 % of no-match queries with something (score gives weak signal, AUC ≈ 0.59). Filters on vs off (19 constrained queries): top-10 violations 0 vs 132/180; nDCG@10 0.874 vs 0.447. Biggest gains came from the reference description, light stemming + vocabulary spelling correction, and exact identifier lookup — not the ranking formula. Cross-validated tuning optimism ≤ 0.021.

## 6. Limitations
Provisional qrels (no approval); dev split only; possible lexical bias because concept maps were authored from the same descriptions the systems index; small slices (7–21 queries) and few families → wide intervals; synthetic template corpus; latency measured on a tiny corpus with pure-Python code (spell-correction dominates the slower configurations; no scale inference); candidate filtering is a research subset (no increments / max-order / unit conversion / FX); product grain dominates (67 of 91 eligible queries); no score threshold proposed; one supplier market per product, 92 markets (e.g. Germany absent).

## 7. Manual review checklist (what I need you to check)
1. **Query wording and labels** — `artifacts/evaluation/review_sheet_queries.csv` (159 rows): realistic text? language/type/intent right? constraint extraction right? `expected_behavior` right (esp. the 16 no-match, 10 clarification, and constraint no-matches "tuna from Sweden", "olive oil from Japan", AND-query "coffee and tea" → no-match)?
2. **Concept maps** — `src/globiq_search/query_bank.py` (`CONCEPTS`): grade 3/2/1 products and hard negatives. Pay special attention to judgment calls: `leather_handbags` (plastic/textile handbags = marginal), `cotton_tshirts` (non-cotton = marginal), `tennis_shoes`, `mineral_water` (flavoured waters graded 2), `heading_6403`, `amb_*` umbrellas, "20230" (dropped zero) expected to resolve to beef.
3. **Exhaustive-scope assumption** — was any ungraded product actually relevant? Start with `pooling_audit_for_review.csv` (239 head-noun overlaps; mostly generic words).
4. **Derived judgments** — `review_sheet_qrels.csv` rows with `basis` = `constraint_violation`, `status_policy`, `portfolio_join`: are the zeros/grades fair (inactive listings = 0; out-of-stock stays relevant)?
5. **Arabic glosses/translations** (23 Arabic + 1 mixed query) — review correctness; note the catalog is English-only.
6. **Split** — families/queries assigned to `test`; confirm you accept them as held-out before freezing.
7. **Constraint semantics** — inclusive bounds; "buy 500 kg" ⇒ MOQ ≤ 500 ≤ stock (no increment / max-order check).
8. **Notebook narrative** — read §1.1 of Notebook 01, §3 and §11 of Notebook 02, §6.4/§10/§13 of Notebook 03; check that every conclusion is worded no more strongly than its table.
9. **Spot-check** 10 random rows of `dev_ranked_results_top10.jsonl` against `review_sheet_qrels.csv`.
10. **To approve**: copy `approval.template.json` → `approval.json`, set `approved=true`, `approved_by`; keep the fingerprint (any later edit voids it).

## 8. Decisions that need you
1. **Workspace location:** I created `MarketPlace_searchEngine/search-research/` (sibling of the data repo). Move/rename if you prefer another place.
2. **Release validation:** accept the independent verification, or fix the checkout (e.g. LF checkout via `core.autocrlf=false`; add the git-ignored upstream inputs) so the official command can run? I changed nothing in the data repo.
3. **Label approval** (§7) before any benchmark claim; and whether to authorise the held-out run afterwards.
4. **Arabic strategy for Wave 2:** the catalog has no Arabic text — add Arabic catalog fields/translations, rely on multilingual embeddings, or add query translation? Lexical tuning cannot fix this.
5. **Upstream data defects to report to the data owners:** `TÃ¼rkiye` mojibake; duplicated word `Synthetic Synthetic …`; 233 generic product names; listings of one product share identical text; basis-quantity string forms (`1`, `1.000`, `1.000000`); `maximum_order_quantity` always null; no Germany/US/France in markets.
6. **Normalization defaults** worth carrying into Wave 2 baselines: light stemming + vocabulary spelling correction (+0.10 nDCG@10 for word models) — adopt as baseline defaults?
7. **Listing ordering** within a product cannot come from text; confirm that deterministic ID tie-breaking plus structured fields (price/stock/MOQ) is the intended research stance until Notebook 06/07.
8. **Authorise Wave 2 (04–06)?** — not started; waiting for your decision.
