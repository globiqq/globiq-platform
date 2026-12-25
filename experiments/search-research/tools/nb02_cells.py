FILENAME = "02_search_evaluation_dataset.ipynb"
CELLS = []
def md(t): CELLS.append(("md", t))
def code(t): CELLS.append(("code", t))

md(r"""
# Notebook 02 — Search Evaluation Dataset
**Wave 1 · depends on Notebook 01** · every judgment in this notebook is **PROVISIONAL** until the owner approves it.

## Research question
> How will we judge retrieval quality **independently of the algorithm** being judged?

## Hypotheses
| # | Hypothesis | Test |
|---|---|---|
| H1 | With only 279 products, relevance can be judged **exhaustively** (every product reviewed for every query) rather than pooled from system output, so no algorithm influences the truth. | §3–§5 |
| H2 | A family-level dev/test split can reach ≈70/30 overall and per query type with **zero** topical leakage. | §7 |
| H3 | Queries designed to expose weaknesses (typos, Arabic, ambiguity, no-match, constraints) can be written from the real catalog without inventing products. | §4–§6 |
| H4 | Structured constraints (market, price, stock, MOQ, status) can be labelled deterministically from canonical data and kept consistent with the judgments. | §5, §8 |

## Non-negotiable principles (from the research plan)
* **No algorithm rank, score or allocated offer is ever used as relevance truth.**
* **Unjudged ≠ irrelevant.** Each query declares its judgment scope; absent rows are treated as irrelevant *only* under the declared exhaustive scope.
* **Dev and held-out test are separated by query family** (paraphrases/typos/translations of the same topic never straddle the split).
* The test labels are **not frozen and not approved**. They are drafts for the owner's manual review (§10).
* Synthetic evaluation does **not** establish real-world retrieval quality.
""")

code(r"""
import os, sys, json, hashlib
from collections import Counter
sys.path.insert(0, os.path.abspath("../src"))
os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
import numpy as np, pandas as pd
import matplotlib.pyplot as plt
from IPython.display import display, Markdown

from globiq_search import config as cfgmod, release, loader, projections as proj, textnorm, plotstyle, evalset as E, query_bank as qb, metrics as M
plotstyle.apply()
pd.set_option("display.width", 200); pd.set_option("display.max_colwidth", 100); pd.set_option("display.max_columns", 30); pd.set_option("display.max_rows", 120)
FIG = cfgmod.REPORTS / "figures"; FIG.mkdir(parents=True, exist_ok=True)
C = cfgmod.load_config(); np.random.seed(C["seed"])
DATA_ROOT = cfgmod.resolve_data_root(C)
EVAL_DIR = cfgmod.artifact_dir("evaluation")
BEFORE = release.repo_file_hashes(DATA_ROOT)
print("seed:", C["seed"], "| data root:", DATA_ROOT)
""")

md(r"""
## 1. Input validation (dependency on Notebook 01)
We re-verify the release fingerprint and check that the projection artifacts written by Notebook 01 belong to the **same** release.
""")
code(r"""
REPORT = release.verify_release(DATA_ROOT, C)
NB01 = json.loads((cfgmod.artifact_dir("release") / "release_fingerprint.json").read_text(encoding="utf-8"))
PM = json.loads((cfgmod.artifact_dir("projections") / "projection_manifest.json").read_text(encoding="utf-8"))
assert REPORT["all_passed"], REPORT["failed_checks"]
assert REPORT["research_release_fingerprint"] == NB01["research_release_fingerprint"] == PM["research_release_fingerprint"], "release changed since Notebook 01"
for g, m in PM["projections"].items():
    p = cfgmod.artifact_dir("projections") / m["file"]
    assert hashlib.sha256(p.read_bytes()).hexdigest() == m["sha256"], f"projection {g} changed"
print("release verified:", REPORT["release_id"]); print("release fingerprint:", REPORT["research_release_fingerprint"])
print("projection artifacts verified against Notebook 01 manifest:", {g: m["rows"] for g, m in PM["projections"].items()})
T = loader.load_release_tables(DATA_ROOT, C)
PRO = proj.build_all_projections(T, C["documented_release_id"])
""")

md(r"""
## 2. Evaluation design
### 2.1 Graded relevance rubric (0–3)
| Grade | Name | Operational definition |
|---|---|---|
| **3** | highly relevant | The entity *is* what the query asks for (exact product / exact listing of it, correct under every explicit constraint). |
| **2** | relevant | Clearly within the request (e.g. another product of the same requested family, or one of several plausible readings of an ambiguous query). |
| **1** | marginal | Related neighbour or substitute a reasonable buyer might glance at, but not what was asked. |
| **0** | irrelevant | Not relevant, **or** topically relevant but violating a **mandatory** constraint, **or** an inactive listing outside the catalog. Explicit *hard negatives* (near-neighbours deliberately written out) are always grade 0. |

Binary metrics treat grade ≥ 2 as relevant (sensitivity to ≥ 1 is reported in Notebook 03). Grain-specific rules:
* **product** — the concept map below.  * **listing** — derived: the product's grade, forced to 0 if the listing is inactive or violates an explicit constraint.
* **company** — derived: best grade among portfolio products (join by source code), forced to 0 if role/market constraints fail.
""")
code(r"""
for g in (0, 1, 2, 3): pass
display(pd.DataFrame({"grade": [3, 2, 1, 0], "name": [E.GRADE_NAMES[g] for g in (3, 2, 1, 0)]}))
# Worked metric examples on a tiny hand-made ranking: shows exactly how each metric is computed
grades = {"A": 3, "B": 2, "C": 1}
ranked = ["B", "Z", "A", "C"]
print("ranking:", ranked, "| grades:", grades)
print("P@2 =", M.precision_at_k(ranked, grades, 2), "(only B is grade>=2 in the top 2)   P@4 =", M.precision_at_k(ranked, grades, 4))
print("R@2 =", M.recall_at_k(ranked, grades, 2, n_relevant=2), "(2 relevant exist: A, B)   RR =", M.reciprocal_rank(ranked, grades))
print("nDCG@4 =", round(M.ndcg_at_k(ranked, grades, 4), 4), "(gain 2^g-1, discount log2(rank+1))")
""")
md(r"""
### 2.2 Metric definitions and edge cases (applied in Notebook 03)
| Metric | Definition here | Edge-case rule |
|---|---|---|
| Precision@K | relevant in top-K ÷ **K** | divides by K even if fewer results are returned (returning nothing is not rewarded) |
| Recall@K | relevant in top-K ÷ number of relevant **in the candidate scope** | undefined when a query has no relevant entity → excluded and counted separately |
| MRR (cutoff 10) | 1 ÷ rank of first relevant | 0 if none in top 10 |
| nDCG@K | gain 2^grade−1, log2 discount, ideal built from in-scope judged items | undefined without relevant items |
| No-match behaviour | queries whose expected behaviour is `no_match` are **not** averaged into P/R/nDCG; reported as *false-positive rate* (returned anything) and top-score diagnostics | |
| Ambiguous queries | expected behaviour `clarification`; broad judgments exist only for diagnosis; reported as a separate slice | |
| Constraint violations | share of top-10 results violating an explicit supported constraint | reported per run, filters on/off |
| Unjudged | share of top-K never judged (`unjudged@K`) | 0 by construction for exhaustive queries; conservative non-relevant otherwise |
| Latency | p50/p95 over warm repeated runs; cold pass reported separately | recorded hardware in Notebook 03 |
""")

md(r"""
## 3. How relevance is established without algorithm bias
1. The author read **all 279 catalog products** (code, full reference description, unit, form) before writing any query.
2. Each *concept* (e.g. "frozen tuna") is mapped **by hand** to product codes with grades 0–3 (`src/globiq_search/query_bank.py`, the single reviewable source of truth). Hard negatives (nearest wrong products) are listed explicitly.
3. Listing/company judgments are *computed from the product map plus explicit constraints* with Decimal arithmetic; no retrieval system is involved.
4. A **lexical pooling audit** (§5.3) scans full descriptions for products that share a concept's head noun yet were not graded, to surface possible omissions for the owner. It never creates labels.

Because the corpus is tiny the judgment scope for every query is declared `exhaustive_catalog_review_provisional`: all unlisted entities are irrelevant. This claim is **only as good as the author's review** and is flagged for the owner (§10).
""")
code(r"""
codes = PRO["product"].set_index("entity_code")
def show_concept(cid):
    fam, label, grades, hard = qb.CONCEPTS[cid]
    rows = [(c, g, codes.loc[c, "heading"][:50], codes.loc[c, "description"][:90]) for c, g in sorted(grades.items(), key=lambda kv: (-kv[1], kv[0]))]
    rows += [(c, 0, codes.loc[c, "heading"][:50], "(hard negative) " + codes.loc[c, "description"][:70]) for c in hard]
    print(f"concept {cid!r} family={fam!r} label={label!r}"); display(pd.DataFrame(rows, columns=["code", "grade", "heading", "description"]))
for cid in ("tuna_frozen", "olive_oil", "leather_handbags", "amb_tubes"): show_concept(cid)
""")

md(r"""
## 4. Drafting ≈150 queries
Ten query types × three target grains × English / Arabic / mixed. The draft is generated deterministically from `query_bank.py` plus the real catalog
(structured values such as the market, the maximum price, the MOQ or the stock threshold are resolved from the *actual listings* — e.g. "frozen tuna from **Solomon Isds** under **4.00** USD per KG").
""")
code(r"""
QUERIES, QRELS = E.draft_dataset(PRO, T["markets"], seed=C["seed"], test_fraction=C["split"]["test_fraction"])
Q = pd.DataFrame(QUERIES); R = pd.DataFrame(QRELS)
print(f"{len(Q)} queries | {len(R)} judgment rows | all provisional: {set(R.judgment_status)}")
display(pd.crosstab(Q["query_type"], Q["target_grain"], margins=True))
display(pd.crosstab(Q["query_type"], Q["language"], margins=True))
""")
code(r"""
fig, axes = plt.subplots(1, 3, figsize=(11, 3.4))
t = Q["query_type"].value_counts()
axes[0].barh(t.index[::-1], t.values[::-1], color=plotstyle.SERIES[0], height=0.6); axes[0].set_title("Queries by type"); axes[0].grid(axis="y", visible=False); plotstyle.label_bars(axes[0], "{:.0f}", horizontal=True)
g = Q["target_grain"].value_counts(); axes[1].bar(g.index, g.values, color=[plotstyle.color_for(x) for x in g.index], width=0.55); axes[1].set_title("Queries by target grain"); plotstyle.label_bars(axes[1], "{:.0f}"); axes[1].grid(axis="x", visible=False)
l = Q["language"].value_counts(); axes[2].bar(l.index, l.values, color=[plotstyle.color_for(x) for x in l.index], width=0.55); axes[2].set_title("Queries by language"); plotstyle.label_bars(axes[2], "{:.0f}"); axes[2].grid(axis="x", visible=False)
plotstyle.save(fig, FIG / "nb02_composition.png"); plt.show()
""")
code(r"""
display(Q.groupby("query_type").head(2)[["query_id", "text", "language", "target_grain", "query_type", "intent", "constraints", "expected_behavior", "family", "split"]].sort_values("query_id"))
""")
code(r"""
print("Queries with structured constraints (resolved from real listings/companies):")
display(Q[Q["constraints"].map(bool)][["query_id", "text", "target_grain", "constraints", "expected_behavior", "n_relevant_judged"]])
print("Queries declaring constraints the dataset CANNOT express (reported, never applied):")
display(Q[Q["unsupported_constraints"].map(bool)][["query_id", "text", "unsupported_constraints"]])
""")

md(r"""
## 5. Coverage report
### 5.1 Judgments per query and grade distribution
""")
code(r"""
pos = R[R.grade >= 2].groupby("query_id").size().reindex(Q.query_id).fillna(0).astype(int)
Q["n_relevant_ge2"] = Q.query_id.map(pos)
cov = Q.groupby(["query_type"]).agg(queries=("query_id", "size"), median_relevant=("n_relevant_ge2", "median"), min_relevant=("n_relevant_ge2", "min"), max_relevant=("n_relevant_ge2", "max"),
                                     no_relevant=("n_relevant_ge2", lambda s: int((s == 0).sum())))
display(cov)
gd = R.groupby(["grain", "grade"]).size().unstack(fill_value=0); display(gd)
bs = R.groupby("basis").size().rename("rows").to_frame(); display(bs)
fig, ax = plt.subplots(figsize=(7, 3)); bottom = np.zeros(len(gd))
for gr, col in zip([3, 2, 1, 0], [plotstyle.SERIES[0], plotstyle.SERIES[2], plotstyle.SERIES[3], "#b9b8b2"]):
    ax.bar(gd.index, gd[gr], bottom=bottom, label=f"grade {gr}", color=col, width=0.55, edgecolor=plotstyle.SURFACE, linewidth=2); bottom += gd[gr].values
ax.set_title("Judgment rows by grain and grade"); ax.legend(ncol=4, loc="upper left"); ax.grid(axis="x", visible=False); plotstyle.save(fig, FIG / "nb02_grades.png"); plt.show()
""")
md(r"""
### 5.2 Expected behaviour is explicit
`results` (a relevant item exists), `no_match` (nothing in the catalog satisfies the request — including *constraint* no-match such as "tuna from Sweden", where the product exists but not from that market), and `clarification` (under-specified such as "oil").
""")
code(r"""
display(pd.crosstab(Q["query_type"], Q["expected_behavior"], margins=True))
nm = Q[Q.expected_behavior == "no_match"][["query_id", "text", "target_grain", "note"]]; display(nm)
""")
md(r"### 5.3 Lexical pooling audit — products that *share a head noun* with a concept but are not graded (for owner review, **not** labels)")
code(r"""
AUDIT = E.audit_concept_coverage(PRO["product"])
cnt = AUDIT.groupby("concept").size().sort_values(ascending=False)
print(f"{len(AUDIT)} (concept, product) pairs share the concept's head noun without being graded; {AUDIT.concept.nunique()} concepts affected.")
print("Mostly generic words ('articles', 'preparations', 'fruit') matching unrelated products - kept for transparency; the owner reviews the CSV.")
display(cnt.head(8).to_frame("ungraded_pairs"))
AUDIT.to_csv(EVAL_DIR / "pooling_audit_for_review.csv", index=False, encoding="utf-8-sig")
""")

md(r"""
### 5.4 Is the vocabulary of each query type reachable from the catalog? (algorithm-free sanity check)
Share of query tokens that exist anywhere in the corpus vocabulary (representation C of the product grain). This is **not** a retrieval score — it just shows which query types *cannot* be answered lexically.
""")
code(r"""
vocab = {t for text in PRO["product"]["text_C"] for t in textnorm.tokenize(text, textnorm.N1)} | {t for text in PRO["company"]["text_C"] for t in textnorm.tokenize(text, textnorm.N1)}
Q["tokens"] = Q["text"].map(lambda s: textnorm.tokenize(s, textnorm.N1))
Q["oov_share"] = Q["tokens"].map(lambda ts: np.mean([t not in vocab for t in ts]) if ts else 1.0)
oov = Q.groupby("query_type")["oov_share"].mean().sort_values(ascending=False)
display(oov.round(3).to_frame("mean share of query tokens absent from the corpus"))
fig, ax = plt.subplots(figsize=(6.5, 3)); ax.barh(oov.index[::-1], oov.values[::-1], color=plotstyle.SERIES[1], height=0.6); ax.set_xlim(0, 1.05)
ax.set_title("Out-of-vocabulary share of query tokens"); plotstyle.label_bars(ax, "{:.2f}", horizontal=True); ax.grid(axis="y", visible=False); plotstyle.save(fig, FIG / "nb02_oov.png"); plt.show()
""")

md(r"""
## 6. Hard negatives and near-neighbours
Explicit grade-0 rows document *why* a tempting neighbour is wrong (e.g. frozen beef for "frozen tuna", plastic handbags for "leather handbags"). They also exercise the metrics: a system that ranks them high is penalised.
""")
code(r"""
hn = R[R.basis == "hard_negative"]
print(f"{len(hn)} hard-negative rows across {hn.query_id.nunique()} queries")
display(hn[hn.grain == "product"].head(8)[["query_id", "entity_code", "grade", "rationale"]])
cv = R[R.basis == "constraint_violation"]
print(f"{len(cv)} listing/company rows are topically relevant but forced to grade 0 by a mandatory constraint")
display(cv.head(5)[["query_id", "entity_code", "grade", "rationale"]])
""")

md(r"""
## 7. Dev / held-out split — by query family
A *family* groups every query about the same topic (code lookup, keyword, paraphrase, typo, Arabic translation, listing and company variants of "frozen tuna" are one family).
Families are assigned **as a unit** to dev (≈70 %) or test (≈30 %) by a seeded greedy + hill-climbing search that balances the overall and the per-type test share.
""")
code(r"""
split_tab = pd.crosstab(Q["query_type"], Q["split"], margins=True); split_tab["test_%"] = (100 * split_tab["test"] / split_tab["All"]).round(1); display(split_tab)
fam = Q.groupby("family")["split"].nunique()
print("families:", Q.family.nunique(), "| families appearing in BOTH splits:", int((fam > 1).sum()), "| concepts in both:", int((Q.groupby('concept')['split'].nunique() > 1).sum()))
print("overall test share: %.1f%%" % (100 * (Q.split == "test").mean()), "(target %.0f%%)" % (100 * C["split"]["test_fraction"]))
fig, ax = plt.subplots(figsize=(7.2, 3.2)); st = pd.crosstab(Q["query_type"], Q["split"]); st = st.loc[st.sum(axis=1).sort_values().index]
ax.barh(st.index, st["dev"], color=plotstyle.color_for("dev"), height=0.6, edgecolor=plotstyle.SURFACE, linewidth=2, label="dev")
ax.barh(st.index, st["test"], left=st["dev"], color=plotstyle.color_for("test"), height=0.6, edgecolor=plotstyle.SURFACE, linewidth=2, label="test (held-out)")
ax.set_title("Query types by split"); ax.legend(); ax.grid(axis="y", visible=False); plotstyle.save(fig, FIG / "nb02_split.png"); plt.show()
fl = Q.groupby(["split", "family"]).size().rename("queries").reset_index(); display(fl.groupby("split")["family"].apply(lambda s: ", ".join(sorted(s))).to_frame("families"))
""")

md(r"## 8. Automated validation of the draft")
code(r"""
CHECKS = pd.DataFrame(E.validate_dataset(QUERIES, QRELS, PRO))
display(CHECKS.assign(passed=CHECKS.passed.map({True: "PASS", False: "FAIL"})))
assert CHECKS.passed.all(), CHECKS[~CHECKS.passed]
""")

md(r"""
## 9. Write artifacts, review sheets and the dataset fingerprint
Files: `queries_dev.jsonl`, `queries_test.jsonl`, `qrels_dev.jsonl`, `qrels_test.jsonl`, `rubric.md`, `coverage_report.json`, review sheets (CSV, UTF-8 with BOM for Excel), `evaluation_manifest.json`.
""")
code(r"""
dev_q = [q for q in QUERIES if q["split"] == "dev"]; test_q = [q for q in QUERIES if q["split"] == "test"]
dev_r = [r for r in QRELS if r["split"] == "dev"]; test_r = [r for r in QRELS if r["split"] == "test"]
for name, rows in (("queries_dev", dev_q), ("queries_test", test_q), ("qrels_dev", dev_r), ("qrels_test", test_r)):
    cfgmod.write_jsonl(EVAL_DIR / f"{name}.jsonl", rows)
FP = E.dataset_fingerprint(QUERIES, QRELS, REPORT["research_release_fingerprint"])
APPROVAL = E.approval_state(EVAL_DIR, FP)
print("dataset fingerprint:", FP); print("owner approval state:", APPROVAL)
# approval TEMPLATE only: the owner (not this code) creates approval.json after review
cfgmod.write_json(EVAL_DIR / "approval.template.json", {"approved": False, "approved_by": "<owner name>", "approved_at": "<ISO date>",
    "dataset_fingerprint": FP, "scope": "qrels_dev + qrels_test + queries", "instructions": "Copy to approval.json, set approved=true and approved_by after reviewing the review sheets. Any later change to a query or judgment changes the fingerprint and voids the approval."})
rubric = "# Relevance rubric (provisional)\n\n| Grade | Name | Definition |\n|---|---|---|\n" + "\n".join(f"| {g} | {E.GRADE_NAMES[g]} | {d} |" for g, d in [
    (3, "The entity IS what the query asks for and satisfies every explicit constraint."), (2, "Clearly within the request (same family, or one plausible reading of an ambiguous query)."),
    (1, "Related neighbour / substitute; not what was asked."), (0, "Irrelevant; or topically relevant but violating a mandatory constraint; or inactive listing outside the catalog; explicit hard negatives are grade 0.")]) + "\n\nUnjudged is not irrelevant: every query declares `judgment_scope`; here all are `exhaustive_catalog_review_provisional` (author reviewed all 279 products). Status of every row: `provisional_generated`.\n"
(EVAL_DIR / "rubric.md").write_text(rubric, encoding="utf-8", newline="\n")
""")
code(r"""
ent_text = {g: PRO[g].set_index("entity_id") for g in PRO}
qrows = Q.assign(constraints=Q["constraints"].map(lambda c: json.dumps(c, ensure_ascii=False)), unsupported_constraints=Q["unsupported_constraints"].map("; ".join))
qrows["top_relevant_examples"] = Q.query_id.map(lambda qid: " | ".join(f"{r.entity_code}({r.grade})" for r in R[(R.query_id == qid) & (R.grade >= 2)].sort_values(["grade", "entity_code"], ascending=[False, True]).head(4).itertuples()))
sheet_q = qrows[["query_id", "split", "family", "query_type", "target_grain", "language", "text", "gloss", "constraints", "unsupported_constraints", "expected_behavior", "n_relevant_ge2", "top_relevant_examples", "note"]].copy()
sheet_q["OWNER_decision(approve/edit/reject)"] = ""; sheet_q["OWNER_notes"] = ""
sheet_q.to_csv(EVAL_DIR / "review_sheet_queries.csv", index=False, encoding="utf-8-sig")
def label_text(r):
    row = ent_text[r["grain"]].loc[r["entity_id"]]
    return (row["description"] if r["grain"] != "listing" else f'{row["name"]} [{row["market_name"]}, {row["status"]}, {row["unit"]}, {row["price_per_unit"]}/unit, stock {row["stock"]}, MOQ {row["moq"]}]')[:200]
sheet_r = R[["query_id", "split", "grain", "entity_code", "grade", "grade_name", "basis", "rationale"]].copy()
sheet_r["query_text"] = R.query_id.map(Q.set_index("query_id")["text"])
sheet_r["entity_text"] = [label_text(r) for r in QRELS]
sheet_r["OWNER_grade(0-3 or keep)"] = ""; sheet_r["OWNER_notes"] = ""
sheet_r.sort_values(["query_id", "grade", "entity_code"], ascending=[True, False, True]).to_csv(EVAL_DIR / "review_sheet_qrels.csv", index=False, encoding="utf-8-sig")
print("review sheets:", len(sheet_q), "query rows,", len(sheet_r), "judgment rows")
manifest = {"dataset_fingerprint": FP, "release_fingerprint": REPORT["research_release_fingerprint"], "release_id": REPORT["release_id"], "seed": C["seed"],
            "n_queries": len(QUERIES), "n_dev": len(dev_q), "n_test": len(test_q), "n_qrels": len(QRELS), "n_qrels_dev": len(dev_r), "n_qrels_test": len(test_r),
            "judgment_status": "provisional_generated", "owner_approved": APPROVAL["approved"], "test_set_frozen": False,
            "files": {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(EVAL_DIR.glob("*.jsonl"))}}
cfgmod.write_json(EVAL_DIR / "evaluation_manifest.json", manifest)
cov_report = {"queries_by_type": Q.query_type.value_counts().to_dict(), "queries_by_grain": Q.target_grain.value_counts().to_dict(), "queries_by_language": Q.language.value_counts().to_dict(),
              "split": Q.split.value_counts().to_dict(), "expected_behavior": Q.expected_behavior.value_counts().to_dict(), "queries_with_unsupported_constraints": int(Q.unsupported_constraints.map(bool).sum()),
              "judgment_rows_by_grain_grade": {g: {int(k): int(v) for k, v in row.items()} for g, row in gd.iterrows()}, "pooling_audit_pairs": int(len(AUDIT)), "validation": CHECKS.to_dict("records")}
cfgmod.write_json(EVAL_DIR / "coverage_report.json", cov_report)
print(json.dumps({k: manifest[k] for k in ("dataset_fingerprint", "n_queries", "n_dev", "n_test", "n_qrels", "owner_approved", "test_set_frozen")}, indent=2))
""")
code(r"""
AFTER = release.repo_file_hashes(DATA_ROOT); DIFF = release.diff_hashes(BEFORE, AFTER)
print("data repository diff:", DIFF); assert not (DIFF["added"] or DIFF["removed"] or DIFF["modified"])
re_q, re_r = E.draft_dataset(PRO, T["markets"], seed=C["seed"]); print("regeneration identical (reproducible):", re_q == QUERIES and re_r == QRELS)
""")

md(r"""
## 10. What the owner must review before any final benchmark claim
1. **Each query** (`review_sheet_queries.csv`): is the wording realistic, the language/intent label right, the constraint correctly extracted, and the expected behaviour (`results` / `no_match` / `clarification`) correct?
2. **Concept maps** (`query_bank.py`, mirrored in `review_sheet_qrels.csv`): are the grade-3/2/1 products right, and are the hard negatives fair?
3. **The exhaustive-scope assumption**: were any ungraded products actually relevant? Start from `pooling_audit_for_review.csv`.
4. **Derived listing/company labels**: constraint-violation zeros (e.g. a tuna listing priced above the requested maximum) and inactive-listing exclusions.
5. **Arabic queries**: glosses/translations (the catalog is English-only, so these probe a known gap).
6. **The test split**: only after approval is it frozen; then record approval with `approval.json` (template provided). Any later change alters the fingerprint and voids the approval.

## 11. Findings and limitations
* **H1 (exhaustive judging):** feasible *because* the corpus is small; it removes system-output bias but depends entirely on the author's reading — the biggest unresolved risk, hence the owner review.
* **H2 (split):** achieved with zero family leakage and a per-type test share close to the target (§7) — exact numbers in the tables above.
* **H3/H4:** constraint values were resolved from real listings and are consistent with the judgments (validation §8).
* **Known gaps:** the release has **no Arabic text**, **no certification / lead-time / packaging fields**, and only **one supplier market per product** (so "same product from several countries" cannot be evaluated). Multi-intent and conversational queries are not covered. 159 queries is enough for per-type *trends* but too few for fine per-slice significance (several slices have < 10 queries).
* **Circularity guard:** concept maps were authored from descriptions before any system was run; but descriptions are the same text the lexical systems index, so lexical methods may be *favoured* on keyword queries — Notebook 03 interprets results with that caveat, and Arabic/paraphrase slices are the counterweight.
* Gate: provisional labels are clearly marked ✔; human approval of qrels **pending** — no final benchmark claims allowed yet.
""")
