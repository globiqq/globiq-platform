FILENAME = "03_lexical_search_benchmark.ipynb"
CELLS = []
def md(t): CELLS.append(("md", t))
def code(t): CELLS.append(("code", t))

md(r"""
# Notebook 03 — Lexical Search Benchmark
**Wave 1 · depends on Notebooks 01–02** · non-neural baselines only (no embeddings, no LLMs, no model downloads)

> ⚠️ **Evaluation status: DEVELOPMENT / PROVISIONAL.** The qrels are *generated and not yet approved by the owner*. Every metric below is a **development-split, provisional** measurement.
> The held-out test split is **not scored** in this notebook: the code path is guarded and refuses to run without an owner-signed `approval.json` whose fingerprint matches the dataset (demonstrated in §11).

## Research question
> How strong is a simple non-neural retrieval baseline on this marketplace corpus — and where exactly does it fail?

## Hypotheses (stated before running)
| # | Hypothesis |
|---|---|
| H1 | Adding the reference description (B) improves every lexical method over name-only (A); the templated specification text (C) gives no gain over B (and C_lite ≈ B). |
| H2 | BM25 ≥ word TF-IDF ≥ overlap count on keyword-style queries; differences are small on this tiny corpus. |
| H3 | Character n-gram TF-IDF is the only model that recovers typos; word-level models fail them. |
| H4 | Arabic queries score ≈ 0 for **every** lexical variant (the catalog has no Arabic text); Arabic normalization cannot help. |
| H5 | Exact code/name matching solves identifier queries perfectly but nothing else; a "dropped leading zero" code is an unavoidable exact miss. |
| H6 | Without explicit filters, constrained queries return constraint violations; with filters, violations are zero by construction. |
| H7 | Listing grain cannot be distinguished by text within a product (Notebook 01) so listing results are many near-equal-score ties broken by canonical ID. |

## Protocol (what is allowed to influence what)
1. Parameters, field boosts, tokenization and normalization are chosen **on development queries only**; the selection rule is fixed in advance: *highest dev nDCG@10; ties → smaller label (deterministic)*.
2. Because the same dev queries are used for selection and reporting, a **leave-families-out cross-validation** over the dev split estimates the optimism of that selection (§6.4).
3. Identical candidate scope for every method: product = all 279; listing = catalog-visible only (inactive never indexed); company = all 500. Explicit *supported* constraints (market, unit, max price, min stock, max MOQ, status scope, role, business type) are applied as a pre-ranking mask; **unsupported** constraints are listed separately, never silently applied.
4. This is **not** complete commercial filtering (that is Notebook 07): increments, maximum order, unit conversion and FX are out of scope.
5. Deterministic ordering: score descending, then canonical entity ID ascending.
""")

code(r"""
import os, sys, json, time, hashlib, platform, itertools
from collections import Counter, defaultdict
sys.path.insert(0, os.path.abspath("../src"))
os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
import numpy as np, pandas as pd
import matplotlib.pyplot as plt
from IPython.display import display, Markdown

from globiq_search import config as cfgmod, release, loader, projections as proj, textnorm, plotstyle, evalset as E, metrics as M
from globiq_search.benchmark import (Retriever, RunConfig, run_split, evaluate_run, summarize, eligible, no_match_report, METRIC_KEYS, qrels_index,
                                     score_held_out, tune_on_dev, run_to_records)
from globiq_search.lexical import time_queries
from globiq_search.envinfo import environment_record
plotstyle.apply()
pd.set_option("display.width", 220); pd.set_option("display.max_colwidth", 90); pd.set_option("display.max_columns", 40); pd.set_option("display.max_rows", 150)
FIG = cfgmod.REPORTS / "figures"; FIG.mkdir(parents=True, exist_ok=True)
C = cfgmod.load_config(); SEED = C["seed"]; np.random.seed(SEED)
DATA_ROOT = cfgmod.resolve_data_root(C); EVAL_DIR = cfgmod.artifact_dir("evaluation"); OUT = cfgmod.artifact_dir("lexical")
BEFORE = release.repo_file_hashes(DATA_ROOT)
ENV = environment_record(); cfgmod.write_json(OUT / "environment_nb03.json", ENV)
print("python", ENV["python"].split()[0], "|", ENV["platform"], "|", ENV["processor"], "|", ENV["logical_cpus"], "logical CPUs")
print({k: v for k, v in ENV["packages"].items() if k in ("numpy", "pandas", "scipy", "scikit-learn", "matplotlib")}, "| models downloaded:", ENV["models_downloaded"])
""")

md(r"## 1. Input validation — release, projections, evaluation set, approval state")
code(r"""
REPORT = release.verify_release(DATA_ROOT, C)
MAN = json.loads((EVAL_DIR / "evaluation_manifest.json").read_text(encoding="utf-8"))
assert REPORT["all_passed"] and REPORT["research_release_fingerprint"] == MAN["release_fingerprint"], "release changed since Notebook 02"
T = loader.load_release_tables(DATA_ROOT, C)
PRO = proj.build_all_projections(T, C["documented_release_id"])
QUERIES_DEV = cfgmod.read_jsonl(EVAL_DIR / "queries_dev.jsonl"); QRELS_DEV = cfgmod.read_jsonl(EVAL_DIR / "qrels_dev.jsonl")
QUERIES_TEST_TEXT_ONLY = cfgmod.read_jsonl(EVAL_DIR / "queries_test.jsonl")        # query TEXT only (for the guard demo); test qrels are never opened here
assert all(q["split"] == "dev" for q in QUERIES_DEV) and all(r["split"] == "dev" for r in QRELS_DEV)
# integrity: every evaluation file must hash to the manifest written by Notebook 02 (test qrels are hashed as bytes, never parsed)
for fname, digest in MAN["files"].items():
    assert hashlib.sha256((EVAL_DIR / fname).read_bytes()).hexdigest() == digest, f"{fname} changed since Notebook 02"
FP = MAN["dataset_fingerprint"]
APPROVAL = E.approval_state(EVAL_DIR, FP)
print("release:", REPORT["release_id"][:24], "... verified | dataset fingerprint:", FP[:30], "...")
print(f"dev queries: {len(QUERIES_DEV)} | dev judgment rows: {len(QRELS_DEV)} | test queries (text only, NOT scored): {len(QUERIES_TEST_TEXT_ONLY)}")
print("owner approval:", APPROVAL)
MODE = "FINAL-ELIGIBLE" if APPROVAL["approved"] else "DEVELOPMENT / PROVISIONAL ONLY (held-out run pending owner approval)"
display(Markdown(f"### Run mode: **{MODE}**"))
Q = pd.DataFrame(QUERIES_DEV)
print(Q.groupby("query_type").size().to_dict())
""")

md(r"""
## 2. Methods under test
All rankers are **fielded**: score = Σ over fields of `weight × field score`; a representation is simply a choice of fields (A = `name`; B = `name`+`description`; C = + `spec`; C_lite = + `spec_lite`), and a field boost is the weight.

| Method | Score | Notes |
|---|---|---|
| **exact** | tiered exact lookup: 6-digit code (3) › display code `LST-`/`CMP-` (2.5) › normalised name/heading equality (2) › 4-digit heading prefix (1) | codes stay strings; a code with a dropped leading zero is **not** repaired |
| **overlap** (simple baseline) | number of distinct query tokens present | no idf, no length normalisation |
| **word TF-IDF** | cosine of sublinear-tf, l2-normalised word vectors | idf = sklearn smooth idf |
| **BM25** | Σ idf·tf·(k1+1)/(tf+k1(1−b+b·dl/avgdl)), idf = ln(1+(N−df+½)/(df+½)) | k1, b tuned on dev |
| **char n-gram TF-IDF** | same as word TF-IDF over `char_wb` n-grams | typo-tolerant |
| **exact_then_X** | exact hits first, then X for the remainder (deduplicated) | how identifier lookup is typically combined with text search |

Normalisation variants: **N0** lowercase + alphanumeric split (destroys `n.e.s.`); **N1** + `n.e.s.`→`nes` token + Arabic orthographic folding; **N2** = N1 + light plural stemming; **N3** = N2 + a small English stop-list; optional **spell** = query-token correction against the *indexed* vocabulary (edit distance ≤1 for 4–6 letters, ≤2 for ≥7; never touches codes/digits/Arabic).
Units (`kg`, `m2`) and numbers are never altered.
""")

md(r"""
### 2.1 Sanity check against a hand-computed example
Before trusting any number, the implementation is checked on a tiny corpus where BM25 can be computed by hand (the same check is part of the automated test-suite).
""")
code(r"""
toy = pd.DataFrame({"entity_id": ["p1", "p2", "p3"], "entity_code": ["1", "2", "3"], "name": ["frozen tuna", "olive oil", "tuna salad"], "description": ["", "", ""], "spec": ["", "", ""], "spec_lite": ["", "", ""]})
from globiq_search.lexical import BM25, IndexSpec
ix = BM25(toy, IndexSpec("A", norm=textnorm.N1), k1=1.2, b=0.75)
df_, N, avgdl = 2, 3, 2.0
idf = np.log(1 + (N - df_ + .5) / (df_ + .5)); hand = idf * 1 * 2.2 / (1 + 1.2 * (1 - .75 + .75 * 2 / avgdl))
print("hand-computed BM25('tuna') =", round(float(hand), 6), "| implementation =", [round(s, 6) for _, s in ix.search("tuna", k=None)])
""")

md(r"## 3. Retriever, indexes and a first look at what a search returns")
code(r"""
RET = Retriever(PRO, textnorm.NORMALIZATIONS)
print({g: len(df) for g, df in RET.corpora.items()}, "(listing corpus = catalog-visible only: inactive listings are never indexed)")
assert not RET.corpora["listing"]["status"].eq("inactive").any()
def name_of(grain, ident):
    r = RET.corpora[grain].set_index("entity_id").loc[ident]
    if grain == "product": return f"{r.entity_code} {r.heading[:46]}"
    if grain == "listing": return f"{r.entity_code} {r['name'][:34]} [{r.market_name}|{r.status}|{r.price_per_unit}/{r.unit}]"
    return f"{r.entity_code} {r['name']} ({r.role}, {r.market_name})"
def show(qtext, grain="product", cfg=None, k=5, constraints=None):
    cfg = cfg or RunConfig("bm25", "B")
    res = RET.search({"text": qtext, "target_grain": grain, "constraints": constraints or {}}, cfg, k=k)
    print(f"[{cfg.method}/{cfg.representation}] {qtext!r} ({grain})"); [print(f"   {i+1}. {s:7.3f}  {name_of(grain, e)}") for i, (e, s) in enumerate(res)]
    if not res: print("   (no results)")
show("frozen tuna"); show("392330", cfg=RunConfig("exact")); show("lithium-ion battery cells"); show("froen tuna"); show("froen tuna", cfg=RunConfig("char_tfidf", "B"))
""")

md(r"""
## 4. Experiment 1 — methods × representations (default parameters, filters on)
Each cell is the **macro-average over eligible dev queries** (expected behaviour `results` and ≥ 1 relevant item in scope). Queries with `no_match` / `clarification` expectations and queries without relevant items are *reported separately* (§8), never averaged in as zeros.
""")
code(r"""
def run_cfg(cfg, queries=QUERIES_DEV, qrels=QRELS_DEV, threshold=2):
    run = run_split(RET, queries, cfg); pq = evaluate_run(run, queries, qrels, RET, cfg, threshold=threshold); return run, pq
rows, PQ = [], {}
METHODS = ["exact", "overlap", "word_tfidf", "bm25", "char_tfidf", "exact_then_bm25"]
for m in METHODS:
    for rep in (["B"] if m == "exact" else ["A", "B", "C", "C_lite"]):
        cfg = RunConfig(m, rep); run, pq = run_cfg(cfg); PQ[cfg.label()] = pq
        s = summarize(pq).iloc[0]; rows.append({"method": m, "rep": rep, **{k: s[k] for k in METRIC_KEYS}, "n_eligible": int(s["n"])})
EXP1 = pd.DataFrame(rows); display(EXP1.round(3))
""")
code(r"""
piv = EXP1[EXP1.method != "exact"].pivot(index="method", columns="rep", values="ndcg@10").loc[["overlap", "word_tfidf", "bm25", "char_tfidf", "exact_then_bm25"], ["A", "B", "C", "C_lite"]]
fig, ax = plt.subplots(figsize=(8.5, 3.6)); w = 0.2; x = np.arange(len(piv))
for j, rep in enumerate(piv.columns):
    ax.bar(x + (j - 1.5) * w, piv[rep], width=w * 0.92, color=plotstyle.color_for(rep), label=f"rep {rep}", edgecolor=plotstyle.SURFACE, linewidth=1.5)
ax.set_xticks(x); ax.set_xticklabels(piv.index); ax.set_ylabel("nDCG@10 (dev, provisional)"); ax.set_title("Representation effect by method (default parameters)"); ax.legend(ncol=4); ax.grid(axis="x", visible=False)
plotstyle.save(fig, FIG / "nb03_exp1_reps.png"); plt.show()
display(piv.round(3))
""")
md(r"""
**Reading Experiment 1.** The pivot isolates the representation effect per method. Because nDCG@10 mixes all query types, the next experiments split the result by type, grain and language
before any conclusion about H1–H5 is drawn (§7). Nothing here selects a final model.
""")

md(r"""
## 5. Experiment 2 — controlled normalization (case, punctuation, Arabic variants, typos)
BM25 and character n-grams on representation B, varying only the normalization. The **Arabic** slice shows whether orthographic folding can matter when the corpus has no Arabic text.
""")
code(r"""
rows = []
for m in ("bm25", "char_tfidf"):
    for norm, spell in [("N0_raw", False), ("N1_basic", False), ("N2_stem", False), ("N3_stem_stop", False), ("N1_basic", True), ("N2_stem", True)]:
        cfg = RunConfig(m, "B", norm=norm, spell=spell); run, pq = run_cfg(cfg); e = eligible(pq)
        by = e.groupby("query_type")["ndcg@10"].mean()
        rows.append({"method": m, "normalization": norm + ("+spell" if spell else ""), "ndcg@10_all": e["ndcg@10"].mean(), "typo": by.get("typo"), "keyword": by.get("keyword"), "paraphrase": by.get("paraphrase"),
                     "exact_code": by.get("exact_code"), "arabic": by.get("arabic"), "n": len(e)})
EXP2 = pd.DataFrame(rows); display(EXP2.round(3))
""")
code(r"""
# Arabic orthographic variants: two handbag queries differing only in ta-marbuta; plus the folding itself
ar_pairs = [q for q in QUERIES_DEV if q["language"] == "ar" and q["target_grain"] == "product"][:3]
print("Arabic folding examples:", {s: textnorm.normalize_arabic(s) for s in ["إسمنت", "مكتبى", "ٱلمنيوم"]})
print("Arabic tokens in the INDEXED vocabulary (any grain, rep C):", sum(textnorm.has_arabic(t) for g in PRO.values() for text in g["text_C"] for t in textnorm.tokenize(text)))
for q in ar_pairs: print(q["query_id"], q["text"], "->", len(RET.search(q, RunConfig("bm25", "C"))), "results")
""")
md(r"""
**Reading Experiment 2.** Compare the `typo` and `arabic` columns across normalizations. Stemming/stop-words move the English slices only slightly; spelling correction changes the typo slice for the word-level
model; the Arabic slice stays at 0 for every variant because there are **zero Arabic tokens in the index** — folding Arabic variants has nothing to match.
""")

md(r"""
## 6. Experiment 3 — tuning on **development queries only**
### 6.1 Search spaces (fixed before looking at results)
* **BM25:** `k1 ∈ {0.9, 1.2, 1.8}` × `b ∈ {0.3, 0.75, 1.0}` × name-boost `∈ {1, 2, 3}` × rep `∈ {B, C_lite}` × norm `∈ {N1, N2}` × spell `∈ {off, on}`
* **word TF-IDF:** ngram `∈ {(1,1),(1,2)}` × name-boost × rep `∈ {B, C_lite}` × norm `∈ {N1, N2}` × spell
* **char TF-IDF:** n-gram range `∈ {(2,4),(3,5),(3,6),(4,6)}` × name-boost × rep `∈ {B, C_lite}`
* **overlap** (simple baseline): name-boost × rep × norm — tuned the same way, so the comparison is fair.
""")
code(r"""
def grid(method):
    out = []
    boosts = [1, 2, 3]
    for rep in ("B", "C_lite"):
        for nb in boosts:
            w = (("name", float(nb)),)
            if method == "bm25":
                for k1, b, norm, spell in itertools.product((0.9, 1.2, 1.8), (0.3, 0.75, 1.0), ("N1_basic", "N2_stem"), (False, True)):
                    out.append(RunConfig("bm25", rep, norm, spell, w, (("k1", k1), ("b", b))))
            elif method == "word_tfidf":
                for ng, norm, spell in itertools.product(((1, 1), (1, 2)), ("N1_basic", "N2_stem"), (False, True)):
                    out.append(RunConfig("word_tfidf", rep, norm, spell, w, (("ngram_range", ng),)))
            elif method == "char_tfidf":
                for ng in ((2, 4), (3, 5), (3, 6), (4, 6)):
                    out.append(RunConfig("char_tfidf", rep, "N1_basic", False, w, (("ngram_range", ng),)))
            elif method == "overlap":
                for norm, spell in itertools.product(("N1_basic", "N2_stem"), (False, True)):
                    out.append(RunConfig("overlap", rep, norm, spell, w, ()))
    return out
GRIDS = {m: grid(m) for m in ("overlap", "word_tfidf", "bm25", "char_tfidf")}
print({m: len(g) for m, g in GRIDS.items()}, "configurations in total:", sum(map(len, GRIDS.values())))
""")
code(r"""
t0 = time.time()
GRID_PQ = {}                   # config key -> per-query frame (dev only)
tune_rows = []
for m, configs in GRIDS.items():
    for cfg in configs:
        run = run_split(RET, QUERIES_DEV, cfg); pq = evaluate_run(run, QUERIES_DEV, QRELS_DEV, RET, cfg); GRID_PQ[cfg.key()] = pq
        s = summarize(pq).iloc[0]
        tune_rows.append({"method": m, "key": cfg.key(), "config": cfg.label(), **{k: s[k] for k in METRIC_KEYS}})
TUNE = pd.DataFrame(tune_rows)
print(f"{len(TUNE)} configurations evaluated on dev in {time.time()-t0:.0f}s")
TUNE.to_csv(OUT / "tuning_grid_results_dev.csv", index=False)
""")
md(r"### 6.2 Selection (rule fixed in advance: highest dev nDCG@10, ties → smallest label)")
code(r"""
BEST = {}
for m in GRIDS:
    sub = TUNE[TUNE.method == m].sort_values(["ndcg@10", "config"], ascending=[False, True])
    BEST[m] = next(c for c in GRIDS[m] if c.key() == sub.iloc[0]["key"])
default_ndcg = {m: EXP1[(EXP1.method == m) & (EXP1.rep == "B")]["ndcg@10"].iloc[0] for m in GRIDS}
sel = pd.DataFrame([{"method": m, "default(B) nDCG@10": default_ndcg[m], "tuned nDCG@10": TUNE.set_index("key").loc[BEST[m].key(), "ndcg@10"], "worst in grid": TUNE[TUNE.method == m]["ndcg@10"].min(),
                     "configs within 0.005 of best": int((TUNE[TUNE.method == m]["ndcg@10"] >= TUNE[TUNE.method == m]["ndcg@10"].max() - 0.005).sum()), "grid size": len(GRIDS[m]), "selected": BEST[m].label()} for m in GRIDS])
display(sel.round(4).set_index("method"))
""")
code(r"""
fig, ax = plt.subplots(figsize=(7.6, 3.3))
for i, m in enumerate(["overlap", "word_tfidf", "bm25", "char_tfidf"]):
    v = TUNE[TUNE.method == m]["ndcg@10"].values
    ax.scatter(np.full(len(v), i) + np.random.RandomState(SEED).uniform(-0.18, 0.18, len(v)), v, s=14, color=plotstyle.color_for(m), alpha=0.65, linewidths=0)
    ax.hlines(v.max(), i - 0.3, i + 0.3, color=plotstyle.INK, linewidth=1.6)
ax.set_xticks(range(4)); ax.set_xticklabels(["overlap", "word_tfidf", "bm25", "char_tfidf"]); ax.set_ylabel("dev nDCG@10"); ax.set_title("Every tuned configuration (dot) and the best (bar)"); ax.grid(axis="x", visible=False)
plotstyle.save(fig, FIG / "nb03_tuning_spread.png"); plt.show()
""")
md(r"""
### 6.3 Parameter sensitivity for BM25 (marginal means over the grid)
""")
code(r"""
bm = TUNE[TUNE.method == "bm25"].copy()
bm["k1"] = bm.config.str.extract(r"k1=([0-9.]+)")[0].astype(float); bm["b"] = bm.config.str.extract(r"b=([0-9.]+)")[0].astype(float)
bm["rep"] = bm.config.str.extract(r"rep=(\w+)")[0]; bm["name_boost"] = bm.config.str.extract(r"name=([0-9.]+)")[0].astype(float); bm["norm"] = bm.config.str.extract(r"\|(N\d_\w+)\|")[0]; bm["spell"] = bm.config.str.extract(r"spell=(\d)")[0]
for col in ("k1", "b", "rep", "name_boost", "norm", "spell"): display(bm.groupby(col)["ndcg@10"].agg(["mean", "min", "max"]).round(4).T)
""")
md(r"""
### 6.4 How optimistic is selecting on the same dev queries? — leave-families-out cross-validation
Dev queries are split into 5 folds **by family**; for each fold the best configuration is chosen using only the *other* folds and scored on the held-out fold. The mean held-out score estimates what tuning really buys.
""")
code(r"""
def cv_optimism(method, n_folds=5):
    configs = GRIDS[method]; keys = [c.key() for c in configs]
    mats = {k: GRID_PQ[k].set_index("query_id") for k in keys}
    elig_ids = list(eligible(GRID_PQ[keys[0]])["query_id"])
    fam = GRID_PQ[keys[0]].set_index("query_id")["family"]
    fams = sorted(set(fam.loc[elig_ids])); rng = np.random.RandomState(SEED); rng.shuffle(fams)
    folds = [set(fams[i::n_folds]) for i in range(n_folds)]
    M_ = pd.DataFrame({k: mats[k].loc[elig_ids, "ndcg@10"] for k in keys})              # queries x configs
    held, naive = [], M_.mean().max()
    for f in folds:
        test_ids = [q for q in elig_ids if fam.loc[q] in f]; train_ids = [q for q in elig_ids if fam.loc[q] not in f]
        best = M_.loc[train_ids].mean().sort_index().idxmax()
        held.extend(M_.loc[test_ids, best].tolist())
    default_key = next(c.key() for c in configs if c.representation == "B" and dict(c.weights).get("name") == 1.0 and c.norm == "N1_basic" and not c.spell
                       and (method != "bm25" or dict(c.params) == {"k1": 1.2, "b": 0.75}) and (method != "word_tfidf" or dict(c.params)["ngram_range"] == (1, 1)) and (method != "char_tfidf" or dict(c.params)["ngram_range"] == (3, 5)))
    return {"method": method, "dev_best (optimistic)": naive, "cv held-out mean": float(np.mean(held)), "default config": float(M_[default_key].mean()), "optimism": naive - float(np.mean(held)), "n_eligible": len(elig_ids)}
CV = pd.DataFrame([cv_optimism(m) for m in GRIDS]).set_index("method"); display(CV.round(4))
""")
md(r"""
**Reading §6.4.** `optimism` = how much the naive best-on-dev score overstates what tuning would deliver on unseen families. Where the cross-validated score is not clearly above the default configuration, tuning bought nothing reliable.
""")

md(r"""
## 7. Experiment 4 — the tuned baselines side by side, with per-slice results
The *simple-baseline comparison* (§7.3) and every slice below use the **tuned** configurations of §6.2 plus `exact` and `exact_then_<best base method>`.
""")
code(r"""
BASE_BEST = max(("bm25", "word_tfidf", "char_tfidf"), key=lambda m: TUNE.set_index("key").loc[BEST[m].key(), "ndcg@10"])
FINAL = {"exact": RunConfig("exact", "B"), "overlap": BEST["overlap"], "word_tfidf": BEST["word_tfidf"], "bm25": BEST["bm25"], "char_tfidf": BEST["char_tfidf"]}
FINAL[f"exact_then_{BASE_BEST}"] = RunConfig("exact_then_" + BASE_BEST, BEST[BASE_BEST].representation, BEST[BASE_BEST].norm, BEST[BASE_BEST].spell, BEST[BASE_BEST].weights, BEST[BASE_BEST].params)
RUNS, FPQ = {}, {}
for name, cfg in FINAL.items():
    RUNS[name], FPQ[name] = run_cfg(cfg)
print("best base method on dev:", BASE_BEST)
overall = pd.DataFrame({n: summarize(pq).iloc[0][METRIC_KEYS] for n, pq in FPQ.items()}).T; overall["n"] = int(summarize(FPQ["bm25"]).iloc[0]["n"]); display(overall.round(3))
""")
code(r"""
TYPES = ["exact_code", "exact_name", "keyword", "paraphrase", "typo", "arabic", "structured", "complex"]
def slice_table(col, order=None, metric="ndcg@10"):
    t = pd.DataFrame({n: eligible(pq).groupby(col)[metric].mean() for n, pq in FPQ.items()})
    t["n"] = eligible(FPQ["bm25"]).groupby(col).size()
    return t.reindex(order) if order else t
ST = slice_table("query_type", TYPES); display(ST.round(3))
display(slice_table("language").round(3)); display(slice_table("grain").round(3))
""")
code(r"""
names = [n for n in FPQ]; mat = ST[names].values.astype(float)
fig, ax = plt.subplots(figsize=(8.6, 4.2)); im = ax.imshow(mat, cmap=plt.matplotlib.colors.LinearSegmentedColormap.from_list("b", plotstyle.SEQ_BLUE[:6]), vmin=0, vmax=1, aspect="auto")
ax.set_xticks(range(len(names))); ax.set_xticklabels(names, rotation=20, ha="right"); ax.set_yticks(range(len(ST))); ax.set_yticklabels([f"{i} (n={int(n)})" for i, n in zip(ST.index, ST["n"])])
for i in range(mat.shape[0]):
    for j in range(mat.shape[1]): ax.text(j, i, "–" if np.isnan(mat[i, j]) else f"{mat[i, j]:.2f}", ha="center", va="center", fontsize=8, color="white" if mat[i, j] > 0.55 else plotstyle.INK)
ax.set_title("nDCG@10 by query type and method (dev, provisional)"); ax.grid(False); fig.colorbar(im, ax=ax, fraction=0.03); plotstyle.save(fig, FIG / "nb03_slices.png"); plt.show()
""")
md(r"### 7.1 Sensitivity to the relevance threshold (grade ≥ 1 vs ≥ 2) and cutoff")
code(r"""
rows = []
for n, cfg in FINAL.items():
    for thr in (1, 2, 3):
        _, pq = run_cfg(cfg, threshold=thr); s = summarize(pq).iloc[0]; rows.append({"method": n, "relevant_if_grade>=": thr, **{k: s[k] for k in ("p@5", "p@10", "r@10", "mrr", "ndcg@10")}, "n": int(s["n"])})
display(pd.DataFrame(rows).pivot(index="method", columns="relevant_if_grade>=", values=["p@10", "r@10", "mrr"]).round(3))
""")
md(r"### 7.2 Paired uncertainty — family-cluster bootstrap (resample **families**, not queries, because queries within a family are not independent)")
code(r"""
def paired(a, b, metric="ndcg@10", reps=4000):
    pa, pb = eligible(FPQ[a]).set_index("query_id"), eligible(FPQ[b]).set_index("query_id"); ids = pa.index.intersection(pb.index)
    d = (pa.loc[ids, metric] - pb.loc[ids, metric]); fam = pa.loc[ids, "family"]
    groups = {f: d[fam == f].values for f in fam.unique()}; fl = list(groups); rng = np.random.RandomState(SEED); means = []
    for _ in range(reps):
        pick = rng.choice(len(fl), len(fl)); vals = np.concatenate([groups[fl[i]] for i in pick]); means.append(vals.mean())
    lo, hi = np.percentile(means, [2.5, 97.5]); return {"A": a, "B": b, "mean_diff(A-B)": d.mean(), "ci95_lo": lo, "ci95_hi": hi, "n_queries": len(ids), "n_families": len(fl), "CI excludes 0": bool(lo > 0 or hi < 0)}
pairs = [("bm25", "overlap"), ("word_tfidf", "overlap"), ("bm25", "word_tfidf"), ("char_tfidf", "bm25"), (f"exact_then_{BASE_BEST}", BASE_BEST)]
PAIRED = pd.DataFrame([paired(a, b) for a, b in pairs]); display(PAIRED.round(4))
""")
md(r"""
**Interpretation rule.** A method is called *better* only when the 95 % family-cluster interval for the paired nDCG@10 difference **excludes 0**; otherwise the difference is reported as *not distinguishable on this dev set*. Dev has few families per type, so wide intervals are expected.
""")
md(r"""
### 7.3 The representation question (H1) with the *tuned* machinery
""")
code(r"""
rows = []
for m in ("bm25", "word_tfidf", "char_tfidf"):
    for rep in ("A", "B", "C", "C_lite"):
        b = BEST[m]; cfg = RunConfig(m, rep, b.norm, b.spell, b.weights, b.params); _, pq = run_cfg(cfg); s = summarize(pq).iloc[0]
        rows.append({"method": m, "rep": rep, "ndcg@10": s["ndcg@10"], "r@10": s["r@10"], "mrr": s["mrr"]})
REP_TUNED = pd.DataFrame(rows); display(REP_TUNED.pivot(index="method", columns="rep", values="ndcg@10")[["A", "B", "C", "C_lite"]].round(3))
for g in ("product", "listing", "company"):
    cfg = FINAL["bm25"]; qs = [q for q in QUERIES_DEV if q["target_grain"] == g]
    out = {}
    for rep in ("A", "B", "C", "C_lite"):
        c2 = RunConfig("bm25", rep, cfg.norm, cfg.spell, cfg.weights, cfg.params); pq = evaluate_run(run_split(RET, qs, c2), qs, QRELS_DEV, RET, c2); out[rep] = summarize(pq).iloc[0]["ndcg@10"]
    print(f"BM25 nDCG@10 by representation at {g} grain (n={int(summarize(pq).iloc[0]['n'])}):", {k: round(v, 3) for k, v in out.items()})
""")

md(r"""
## 8. Experiment 5 — no-match, ambiguity, unsupported constraints
Lexical systems return *something* whenever one token overlaps. We report how often that happens and whether the **top score** carries any signal — **without choosing a threshold** (the plan forbids arbitrary quality thresholds before review).
""")
code(r"""
rows = []
for n, pq in FPQ.items(): r = no_match_report(pq); rows.append({"method": n, **r})
display(pd.DataFrame(rows).set_index("method").round(3))
def auc(pos, neg):
    pos, neg = np.asarray(pos, float), np.asarray(neg, float)
    if not len(pos) or not len(neg): return None
    return float(np.mean([(p > q) + 0.5 * (p == q) for p in pos for q in neg]))
pq = FPQ[BASE_BEST]
res_scores = pq[(pq.expected_behavior == "results")]["top_score"]; nm_scores = pq[pq.expected_behavior == "no_match"]["top_score"]
print(f"{BASE_BEST}: P(top score of a real-answer query > top score of a no-match query) [AUC] = {auc(res_scores, nm_scores)} | n results={len(res_scores)}, n no-match={len(nm_scores)}")
fig, ax = plt.subplots(figsize=(6.4, 3.2))
for i, (lab, v) in enumerate([("results", res_scores), ("no_match", nm_scores), ("clarification", pq[pq.expected_behavior == "clarification"]["top_score"])]):
    ax.scatter(np.full(len(v), i) + np.random.RandomState(SEED).uniform(-0.15, 0.15, len(v)), v, s=16, color=plotstyle.SERIES[i], alpha=0.75, linewidths=0)
ax.set_xticks(range(3)); ax.set_xticklabels(["results", "no_match", "clarification"]); ax.set_ylabel("top score (scale differs by method)"); ax.set_title(f"Top-1 score by expected behaviour ({BASE_BEST})"); ax.grid(axis="x", visible=False)
plotstyle.save(fig, FIG / "nb03_nomatch_scores.png"); plt.show()
print("no-match queries and what they returned:")
for q in [q for q in QUERIES_DEV if q["expected_behavior"] == "no_match"]:
    res = RUNS[BASE_BEST][q["query_id"]][:2]; print(f"  {q['query_id']} {q['text']!r:40} ->", [name_of(q['target_grain'], e) for e, _ in res] or "(nothing)")
""")
md(r"### 8.1 Explicit constraints: filters on vs off, and constraints the data cannot express")
code(r"""
cq = [q for q in QUERIES_DEV if any(k in q["constraints"] for k in ("market_code", "unit", "max_unit_price_usd", "min_stock", "max_moq", "status_scope", "role", "business_type"))]
rows = []
for filt in (True, False):
    cfg = FINAL["bm25"]; cfg2 = RunConfig(cfg.method, cfg.representation, cfg.norm, cfg.spell, cfg.weights, cfg.params, apply_filters=filt)
    pq = evaluate_run(run_split(RET, cq, cfg2), cq, QRELS_DEV, RET, cfg2); e = eligible(pq)
    rows.append({"filters": "ON" if filt else "OFF", "n_constrained_queries": len(cq), "n_eligible": len(e), "ndcg@10": e["ndcg@10"].mean(), "p@10": e["p@10"].mean(),
                 "violating results in top-10 (sum)": int(pq["violations@10"].sum()), "of evaluated results": int(pq["evaluated@10"].sum()),
                 "queries with >=1 violation": int((pq["violations@10"] > 0).sum())})
display(pd.DataFrame(rows).round(3))
print("Unsupported constraints in dev queries (reported, NOT applied):")
display(Q[Q.unsupported_constraints.map(bool)][["query_id", "text", "unsupported_constraints"]])
""")
md(r"**H6** is tested by the table above: with filters OFF, violations appear in the top-10; with filters ON they are zero by construction (the mask removes violating candidates before ranking). The unsupported constraints (certification, lead time, packaging, price sort order, supplier reliability) cannot be enforced from this data and are never silently relaxed or applied.")

md(r"""
## 9. Experiment 6 — indexing time and latency (recorded hardware)
Index build time = median of 5 fresh builds; **cold** = first pass over the dev queries immediately after a build; **warm** = 4 further passes (p50/p95 per query). Single-process, CPU only, queries issued sequentially.
""")
code(r"""
def build_seconds(cfg, grain, reps=5):
    ts = []
    for _ in range(reps):
        r = Retriever({g: PRO[g] for g in PRO}, textnorm.NORMALIZATIONS); t0 = time.perf_counter(); r.index(grain, cfg); ts.append(time.perf_counter() - t0)
    return float(np.median(ts))
timing = []
for name, cfg in FINAL.items():
    for grain in ("product", "listing", "company"):
        qs = [q for q in QUERIES_DEV if q["target_grain"] == grain]
        if not qs: continue
        r = Retriever({g: PRO[g] for g in PRO}, textnorm.NORMALIZATIONS); r.index(grain, cfg)
        t = time_queries(lambda q, r=r: r.search(q, cfg, k=10), qs, repeats=5)
        timing.append({"method": name, "grain": grain, "docs": len(r.corpora[grain]), "build_s_median": build_seconds(cfg, grain), "queries": t["n_queries"], "cold_pass_mean_ms": t["cold_first_pass_mean_ms"], "warm_p50_ms": t["warm_p50_ms"], "warm_p95_ms": t["warm_p95_ms"]})
TIMING = pd.DataFrame(timing); display(TIMING.round(3))
cfgmod.write_json(OUT / "timing_report.json", {"hardware": {k: ENV[k] for k in ("python", "platform", "machine", "processor", "logical_cpus")}, "protocol": "median of 5 fresh builds; cold = first pass; warm = 4 repeat passes; sequential; CPU only; scope filters included", "rows": TIMING.round(5).to_dict("records")})
fig, ax = plt.subplots(figsize=(8, 3.2)); piv = TIMING.pivot(index="method", columns="grain", values="warm_p95_ms").reindex(list(FINAL)); x = np.arange(len(piv))
for j, g in enumerate(piv.columns): ax.bar(x + (j - 1) * 0.26, piv[g], 0.24, color=plotstyle.color_for(g), label=g, edgecolor=plotstyle.SURFACE, linewidth=1.5)
ax.set_xticks(x); ax.set_xticklabels(piv.index, rotation=15); ax.set_ylabel("warm p95 latency (ms)"); ax.set_title("Query latency (warm p95) by method and grain"); ax.legend(); ax.grid(axis="x", visible=False)
plotstyle.save(fig, FIG / "nb03_latency.png"); plt.show()
""")
md(r"""
**Reading the timing table.** Absolute numbers are for this laptop-class CPU, a pure-Python/NumPy implementation and a corpus of only 279–888 documents; they do **not** predict behaviour at production scale (that is Notebook 08). Two caveats: (1) the tuned `overlap`/`word`/`bm25` configurations switch on *query spelling correction*, a pure-Python edit-distance scan of the vocabulary, which dominates their latency and explains why they are slower than the character n-gram model (spell-correction is off there); (2) cold ≈ warm here because all vectors are precomputed at build time, so "cold" is not a model-loading cost (no models are used in this wave). Latency also includes building the candidate mask.
""")

md(r"""
## 10. Failure analysis
Each failed dev query (expected `results`, nDCG@10 < 0.5; or `no_match`/`clarification` that returned results) of the **exact-first composite on the best base method** is assigned *one* primary cause by transparent rules, then examples are inspected.
""")
code(r"""
PRIMARY = f"exact_then_{BASE_BEST}"; pq = FPQ[PRIMARY].copy(); qmap = {q["query_id"]: q for q in QUERIES_DEV}; qrel = qrels_index(QRELS_DEV)
vocab = {t for g in PRO.values() for text in g["text_C"] for t in textnorm.tokenize(text, textnorm.N1)}
def cause(row):
    q = qmap[row.query_id]; run = RUNS[PRIMARY][row.query_id]; grades = qrel.get(row.query_id, {}); top1 = grades.get(run[0][0], 0) if run else None
    toks = textnorm.tokenize(q["text"], textnorm.N1); oov = np.mean([t not in vocab for t in toks]) if toks else 1
    if row.expected_behavior == "no_match": return "no-match false positive" if row.returned_any else None
    if row.expected_behavior == "clarification": return "ambiguous query answered without clarification" if row.returned_any else None
    if row["ndcg@10"] >= 0.5 or not row.has_relevant: return None
    if q["language"] in ("ar", "mixed") and oov >= 0.99: return "Arabic vocabulary gap (no Arabic in corpus)"
    if q["query_type"] == "exact_code": return "exact-code miss (code damaged / unmatched)"
    if q["query_type"] == "typo": return "typo not recovered"
    if q["query_type"] == "paraphrase": return "paraphrase: no shared vocabulary"
    if row.has_unsupported: return "unsupported constraint present"
    dp = row["distinct_products@10"]
    if row.grain == "listing" and dp == dp and dp is not None and dp <= 2: return "listing duplicates: same product fills top-10"
    if top1 == 0: return "irrelevant top result (generic / ambiguous words)"
    return "relevant item ranked low / partial coverage"
pq["cause"] = pq.apply(cause, axis=1); fails = pq[pq.cause.notna()].copy()
display(fails.groupby("cause").agg(queries=("query_id", "size"), types=("query_type", lambda s: ", ".join(sorted(set(s))))).sort_values("queries", ascending=False))
print(f"{len(fails)} failing/flagged of {len(pq)} dev queries ({len(eligible(pq))} eligible)")
""")
code(r"""
def describe(qid, k=3):
    q = qmap[qid]; run = RUNS[PRIMARY][qid][:k]; g = q["target_grain"]; grades = qrel.get(qid, {})
    rel = sorted([(gr, e) for e, gr in grades.items() if gr >= 2], reverse=True)[:2]
    got = "; ".join(f"{name_of(g, e)} [grade {grades.get(e, 0)}]" for e, _ in run) or "(nothing)"
    exp = "; ".join(f"{name_of(g, e)}" for _, e in rel if e in set(RET.corpora[g]['entity_id'])) or "(none)"
    return {"query": f"{qid} {q['text']}", "type": q["query_type"], "returned (top 3)": got, "expected (examples)": exp}
EX = fails.sort_values(["cause", "query_id"]).groupby("cause").head(2)
display(pd.DataFrame([{**describe(r.query_id), "cause": r.cause} for r in EX.itertuples()]).set_index("cause"))
fails[["query_id", "query_type", "language", "grain", "expected_behavior", "ndcg@10", "cause"]].merge(Q[["query_id", "text"]], on="query_id").to_csv(OUT / "error_analysis_dev.csv", index=False, encoding="utf-8-sig")
""")
md(r"""
### 10.1 Targeted probes for the failure classes named in the plan
""")
code(r"""
print("1) exact-code misses:"); show("20230", cfg=RunConfig("exact")); show("020230", cfg=RunConfig("exact")); show("0203.29", cfg=RunConfig("exact"))
print("\n2) typos (word-level vs character n-grams):"); show("chokolate bars", cfg=BEST["bm25"], k=3); show("chokolate bars", cfg=BEST["char_tfidf"], k=3)
print("\n3) generic titles at listing grain: the same product's listings tie on text; order = canonical id:"); show("frozen tuna", grain="listing", cfg=BEST["bm25"], k=7)
print("\n4) Arabic:"); show("زيت الزيتون", cfg=BEST["bm25"]); show("زيت الزيتون", cfg=BEST["char_tfidf"])
print("\n5) unsupported filter shown honestly (halal is not a field):"); show("halal certified frozen chicken supplier", grain="listing", cfg=BEST["bm25"], k=3)
""")

md(r"""
## 11. Frozen configuration, outputs, and the held-out gate
The tuned configurations are **frozen now** (before any held-out result exists) and written with the dataset fingerprint. The held-out entry point is then *attempted* to show that it refuses to run.
""")
code(r"""
FROZEN = {"status": "frozen_before_held_out_evaluation", "dataset_fingerprint": FP, "release_fingerprint": REPORT["research_release_fingerprint"], "seed": SEED,
          "selection_rule": "highest dev nDCG@10; ties -> smallest config label", "tuned_on": "dev split only (provisional qrels)", "qrels_approved_by_owner": APPROVAL["approved"],
          "configs": {n: c.as_dict() for n, c in FINAL.items()}, "best_base_method": BASE_BEST, "primary_composite": PRIMARY,
          "cv_optimism": CV.round(5).to_dict("index"), "held_out_status": "PENDING owner approval of qrels (not scored)"}
cfgmod.write_json(OUT / "frozen_lexical_config.json", FROZEN)
EXP1.round(5).to_csv(OUT / "dev_metrics_experiment1.csv", index=False); overall.round(5).to_csv(OUT / "dev_metrics_final_configs.csv"); ST.round(5).to_csv(OUT / "dev_metrics_by_query_type.csv")
cfgmod.write_json(OUT / "dev_metrics_final_configs.json", {"mode": MODE, "n_eligible": int(overall["n"].iloc[0]), "metrics": overall.drop(columns="n").round(5).to_dict("index")})
pd.concat([pq_.assign(method=n) for n, pq_ in FPQ.items()]).drop(columns=["family"]).to_csv(OUT / "dev_per_query_metrics.csv", index=False, encoding="utf-8-sig")
recs = []
for n, cfg in FINAL.items(): recs += [{**r, "method": n} for r in run_to_records(RUNS[n], QUERIES_DEV, cfg, RET.corpora, top=10)]
cfgmod.write_jsonl(OUT / "dev_ranked_results_top10.jsonl", recs)
EXP2.round(5).to_csv(OUT / "dev_metrics_normalization.csv", index=False); PAIRED.round(5).to_csv(OUT / "dev_paired_bootstrap.csv", index=False)
print("written:", sorted(p.name for p in OUT.iterdir()))
""")
code(r"""
try:
    score_held_out(RET, [], [], FINAL["bm25"], EVAL_DIR, FP)
    print("!! held-out evaluation executed (approval present)")
except E.HeldOutNotApproved as err:
    print("HELD-OUT BLOCKED (expected):", err)
HELD_OUT = {"scored": False, "reason": "owner approval absent"}
""")
code(r"""
# reproducibility: rebuilt indexes and a repeated run must give identical rankings; source repository must be unchanged
again = run_split(Retriever(PRO, textnorm.NORMALIZATIONS), QUERIES_DEV, FINAL["bm25"])
print("deterministic rerun with fresh indices identical:", again == RUNS["bm25"])
sha = lambda run: hashlib.sha256(json.dumps(run, sort_keys=True).encode()).hexdigest()[:16]
print("run hash (bm25 tuned, dev):", sha(RUNS["bm25"]), "| exact_first:", sha(RUNS[PRIMARY]))
DIFF = release.diff_hashes(BEFORE, release.repo_file_hashes(DATA_ROOT)); print("data repository diff:", DIFF); assert not (DIFF["added"] or DIFF["removed"] or DIFF["modified"])
""")

md(r"## 12. Summary of measured results (generated from this execution)")
code(r"""
o = overall; best_m = o["ndcg@10"].drop("exact").idxmax()
lines = [f"**Mode:** {MODE}. Dev queries scored: {int(o['n'].iloc[0])} eligible of {len(QUERIES_DEV)}.",
         "**Overall dev nDCG@10 (tuned):** " + ", ".join(f"{n} = {o.loc[n, 'ndcg@10']:.3f}" for n in o.index) + ".",
         f"**Best non-exact method on dev:** {best_m} (nDCG@10 {o.loc[best_m, 'ndcg@10']:.3f}; MRR {o.loc[best_m, 'mrr']:.3f}; Recall@10 {o.loc[best_m, 'r@10']:.3f}).",
         "**Cross-validated optimism of tuning:** " + ", ".join(f"{m} {CV.loc[m, 'optimism']:+.3f}" for m in CV.index) + ".",
         "**Paired differences (95 % family-cluster CI):** " + "; ".join(f"{r.A} − {r.B} = {r['mean_diff(A-B)']:+.3f} [{r.ci95_lo:+.3f}, {r.ci95_hi:+.3f}]" for _, r in PAIRED.iterrows()) + ".",
         "**Slices (nDCG@10, " + PRIMARY + "):** " + ", ".join(f"{t} = {ST.loc[t, PRIMARY]:.2f} (n={int(ST.loc[t, 'n'])})" for t in TYPES if t in ST.index and not np.isnan(ST.loc[t, PRIMARY])) + ".",
         "**No-match false-positive rate:** " + ", ".join(f"{n} {no_match_report(pq_)['no_match_false_positive_rate']:.2f}" for n, pq_ in FPQ.items()) + "."]
display(Markdown("\n\n".join("- " + l for l in lines)))
""")
md(r"""
## 13. Conclusions, limitations, and what is *not* claimed
(The conclusions below were written after inspecting the numbers above; each hypothesis is stated with the evidence used.)

""")
md(r"""
### Evidence for each hypothesis (dev split, provisional qrels, nDCG@10 unless stated)
* **H1 — representations (supported for A→B; C not reliably better than B).** Name-only is far worse than name + reference description for every method (default parameters: BM25 0.271 → 0.569, word TF-IDF 0.262 → 0.539, char n-gram 0.424 → 0.646; tuned BM25 by grain: product 0.415 → 0.622, listing 0.533 → 0.822, company 0.208 → 0.764). Adding the specification text (C) changes results by at most ±0.02 and C_lite is equal to B within noise, i.e. the templated specification words give no *reliable* benefit (differences were not tested for significance and are smaller than the tuning noise).
* **H2 — BM25 ≥ TF-IDF ≥ overlap (partly refuted).** BM25 beats word TF-IDF by +0.025 (95 % family-cluster CI [0.007, 0.048], the only pair whose interval excludes 0). BM25 vs the simple overlap baseline (+0.022, [−0.008, 0.058]) and TF-IDF vs overlap (−0.003) are **not distinguishable** on this dev set: on a 279-product corpus whose queries are mostly short, idf weighting and length normalisation add little beyond counting shared words.
* **H3 — typos (nuanced).** With the *same* normalization and no spelling correction, BM25's typo-slice nDCG@10 is 0.356 versus 0.848 for char n-grams (Experiment 2), so character n-grams do recover typos. But simple vocabulary spelling correction brings word-level BM25 to 0.82–0.92, matching/exceeding char n-grams in the tuned comparison (BM25 0.920 vs char 0.862, only 9 typo queries from few families — not a significant difference). Typo robustness is therefore achievable by either mechanism on this corpus.
* **H4 — Arabic (confirmed).** Every lexical variant scores exactly 0 on all 14 eligible Arabic queries; there are 0 Arabic tokens in the index, so Arabic orthographic normalization has nothing to match. Because Arabic queries are 14 of 91 eligible dev queries (≈15 %), they cap every macro-average; English-only nDCG@10 is ≈0.77–0.85 for the tuned methods (overlap 0.77, TF-IDF 0.77, BM25 0.80, char 0.80, exact-first 0.85). Arabic needs query translation or a multilingual semantic model (Wave 2), not better lexical tuning.
* **H5 — exact matching (confirmed with a caveat).** The exact matcher solves identifier lookups it can parse (6-digit, dotted, heading prefix, display code) but nothing else; `20230` (code typed without its leading zero) is a deliberate miss because codes are strings. Putting exact lookup *in front of* a text ranker improves the best text ranker by +0.046 nDCG@10 ([0.014, 0.088], excludes 0).
* **H6 — filters (confirmed).** On the 19 constrained dev queries, with filters off 132 of 180 evaluated top-10 results (17/17 eligible queries) violate an explicit constraint and nDCG@10 is 0.447; with filters on, violations are 0 and nDCG@10 is 0.874. (Zero violations is guaranteed by construction because the mask is applied before ranking; the informative number is how much quality filters recover.)
* **H7 — listing grain (confirmed).** All listings of one product have identical text, so their order is decided by deterministic ID tie-breaking (shown in §10.1); text cannot rank listings within a product.

### What the numbers say overall
* Tuned dev nDCG@10 is **≈0.65–0.67 for overlap, word TF-IDF, BM25 and char n-grams** (four methods within about 0.03 of one another, mostly indistinguishable) and **0.72 for the exact-first composite** built on the best base method (char n-grams by the pre-declared rule — its lead over tuned BM25, 0.674 vs 0.672, is not meaningful).
* The largest single gains came from **choices that are not the ranking function**: using the reference description (A→B, +0.22 to +0.30 depending on method), light stemming and vocabulary spelling correction (default BM25 0.569 → tuned 0.672), and exact identifier lookup (+0.046). Leave-families-out CV shows the optimism of dev selection is small (≤ 0.021 for any method), but the *tuned* configs of overlap/word/BM25 still beat their defaults by about 0.09–0.10 even in the cross-validated held-out estimate (char n-grams only +0.03), so those gains are mostly real *on this dev distribution*.
* **Failure modes (38 of 110 dev queries flagged for the exact-first composite):** 14 Arabic vocabulary gaps, 10 no-match false positives (lexical systems answer 67–83 % of no-match queries with *something* because a single shared word suffices; the top score separates real answers from no-match only weakly, AUC ≈ 0.59), 7 ambiguous queries answered without clarification, 4 paraphrases with no shared vocabulary (e.g. "diapers for infants" → none of the catalog's words), 1 damaged exact code, 1 generic-word top result, 1 unsupported-constraint query.

### Limitations — read before quoting any number
1. **Provisional qrels.** No owner approval exists, so none of these figures is a final benchmark claim. If the owner changes labels, every number must be regenerated.
2. **Development split only; held-out NOT scored.** Configurations are frozen in `frozen_lexical_config.json` and the guard blocks the test run (§11).
3. **Possible lexical bias.** Concept maps were authored from the same descriptions the lexical systems index; keyword-style queries therefore favour lexical methods. Paraphrase and Arabic slices are the counter-evidence, not a proof of fairness.
4. **Small slices.** 91 eligible queries from 39 families; several slices have 7–14 queries. Intervals are wide; most pairwise comparisons are inconclusive.
5. **Synthetic, template-generated corpus**: vocabulary 1,181–1,224 types; real catalogs are noisier and larger. Latency figures are for a tiny corpus and a pure-Python implementation.
6. **Candidate scope/filters are a research subset**, not complete commercial filtering (no increments, maximum order, unit conversion, FX — Notebook 07). Unsupported constraints are reported, never applied.
7. **Grain asymmetry:** 67 of 91 eligible queries are product grain; listing (14) and company (10) results are indicative only.
8. **No threshold** for "no result" was selected (the plan forbids arbitrary thresholds before review).

### Conclusion (honest, bounded)
A simple non-neural stack — reference-description text, light stemming, vocabulary spelling correction, exact identifier lookup and structured filters — reaches roughly **0.7 nDCG@10 on provisional dev judgments**, and is sufficient for identifier lookups, plain English keywords, exact names and constrained listing search. It **cannot** serve Arabic, cannot bridge paraphrases without shared words, cannot refuse no-match queries, and cannot order listings of one product. Those four gaps — not further lexical tuning — are the evidence-based motivation for Wave 2 (semantic retrieval, query understanding) **if the owner approves the labels and authorises it**. No claim of superiority over any untested approach is made, and no quality threshold is proposed.

### Reproducibility
Seeded; the full run (including the 312-configuration grid) is deterministic — a rerun on fresh indices produced identical rankings (§11). Environment, hardware and fingerprints are recorded in `artifacts/`.
""")
