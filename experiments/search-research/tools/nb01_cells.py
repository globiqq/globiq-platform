FILENAME = "01_search_data_analysis.ipynb"
CELLS = []
def md(t): CELLS.append(("md", t))
def code(t): CELLS.append(("code", t))

md(r"""
# Notebook 01 — Search Data Analysis
**Wave 1 · Globiq Search & Intelligent Retrieval research** · offline research only (no production service, no API contract)

## Research question
> Which fields and entity grains of the synthetic marketplace release provide **reliable searchable representations**?

## Why this notebook comes first
Every later retrieval result (lexical, semantic, hybrid) is only as meaningful as the *text* we index and the
*structured filters* we keep out of that text. Before judging any algorithm we must know exactly what the data contains,
what it does **not** contain, and where it repeats itself.

## Hypotheses (stated before looking at results)
| # | Hypothesis | How it is tested |
|---|---|---|
| H1 | The release is internally consistent: every canonical join resolves with no orphans and no row multiplication. | §4 join audit |
| H2 | Listing titles are much less informative than product reference descriptions (many listings share generic titles). | §8–§9 uniqueness / template repetition |
| H3 | Adding the reference description (representation B) raises distinctiveness a lot; adding specification/tag text (C) adds little and mostly repeats templates. | §9 representation comparison |
| H4 | All searchable text is English; there is no Arabic text to match lexically. | §7 language scan |
| H5 | Catalog visibility (active + out-of-stock) differs from commercial eligibility (active with stock), and the projections must keep both. | §6 |

## Scope and guard-rails
* Reads the immutable release **read-only**; a before/after SHA-256 audit of the whole data repository is recorded in §12.
* Builds three **separate** projections (product / listing / company); never merged into one table.
* Numeric filters (price, stock, MOQ, …) stay **structured**; nothing is invented for absent fields (material, category, specification text beyond what exists).
* All records are **synthetic**; conclusions describe this fixture, not real-world marketplaces.
""")

code(r"""
import os, sys, json, subprocess, time
from pathlib import Path
sys.path.insert(0, os.path.abspath("../src"))
os.environ["PYTHONDONTWRITEBYTECODE"] = "1"

import numpy as np, pandas as pd
import matplotlib.pyplot as plt
from IPython.display import display, Markdown

from globiq_search import config as cfgmod, release, loader, projections as proj, textnorm, plotstyle
from globiq_search.envinfo import environment_record

plotstyle.apply()
pd.set_option("display.width", 200); pd.set_option("display.max_colwidth", 110); pd.set_option("display.max_columns", 40)
FIG = cfgmod.REPORTS / "figures"; FIG.mkdir(parents=True, exist_ok=True)

C = cfgmod.load_config()
np.random.seed(C["seed"])
DATA_ROOT = cfgmod.resolve_data_root(C)
ENV = environment_record()
cfgmod.write_json(cfgmod.artifact_dir("release") / "environment_nb01.json", ENV)
print("research workspace :", cfgmod.WORKSPACE_ROOT)
print("data repository    :", DATA_ROOT, "(read-only)")
print("python             :", ENV["python"].split()[0], "|", ENV["platform"], "|", ENV["logical_cpus"], "logical CPUs")
print({k: v for k, v in ENV["packages"].items()})
print("seed               :", C["seed"], "| models downloaded:", ENV["models_downloaded"], "| network used:", ENV["network_used"])
""")

md(r"""
## 1. Input validation — which data are we actually using?
We first discover the **actual** local clone and its Git revision (never assume it matches the documentation), then record a
SHA-256 baseline of *every* file in the data repository so §12 can prove nothing was modified.
""")
code(r"""
GIT = release.git_info(DATA_ROOT)
BEFORE = release.repo_file_hashes(DATA_ROOT)
print(json.dumps(GIT, indent=2))
print(f"\nbaseline hashes recorded for {len(BEFORE)} data-repository files")
""")

md(r"""
### 1.1 The data repository's own validator
The research plan names `python -m src.synthetic.marketplace_release validate`. We run it **exactly as documented** (from the data
repository root, with bytecode writing disabled so it cannot create files) and record the *actual* outcome — pass or fail.
""")
code(r"""
t0 = time.time()
proc = subprocess.run([sys.executable, "-m", "src.synthetic.marketplace_release", "validate"], cwd=DATA_ROOT, capture_output=True,
                      text=True, encoding="utf-8", errors="replace", env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
OFFICIAL = {"command": "python -m src.synthetic.marketplace_release validate", "cwd": str(DATA_ROOT), "returncode": proc.returncode,
            "stdout_tail": proc.stdout[-600:], "stderr_tail": proc.stderr[-600:], "seconds": round(time.time() - t0, 2)}
print(json.dumps(OFFICIAL, indent=2))
""")
md(r"""
**Interpretation.** If the official command fails here, that is a *finding about this checkout*, not about the release: the data
repository's validator compares **raw bytes** with hashes produced from LF-terminated files, and it also re-verifies upstream
Trade Intelligence inputs that live in git-ignored `data/processed/`, which are not part of this clone. The next section therefore
performs an **independent consumer-side verification** that checks the same release-level evidence (pointer, immutable manifest,
every artifact's SHA-256 and size, the JSON Schemas, and counts) and reports raw-byte and LF-normalised hashes separately.
""")

code(r"""
REPORT = release.verify_release(DATA_ROOT, C)
checks = pd.DataFrame(REPORT["checks"])
display(checks.assign(passed=checks["passed"].map({True: "PASS", False: "FAIL"})))
print("ALL CHECKS PASSED:", REPORT["all_passed"], "| failed:", REPORT["failed_checks"])
arts = pd.DataFrame(REPORT["artifacts"])[["artifact", "lf_hash_matches", "raw_hash_matches", "size_matches_lf", "expected_size", "size_lf"]]
display(arts)
""")
md(r"""
`raw_hash_matches = False` for every file while `lf_hash_matches = True` is the signature of Windows `core.autocrlf=true`: the bytes on disk
carry CRLF, but after folding CRLF→LF every artifact reproduces the **manifest's SHA-256 and size exactly**. The release content is
therefore the documented immutable release; only the line-ending representation of this checkout differs. JSON parsing is unaffected.
""")
code(r"""
FINGERPRINT = {
    "release_id": REPORT["release_id"], "documented_release_id": C["documented_release_id"],
    "release_id_matches_documentation": REPORT["release_id"] == C["documented_release_id"],
    "pointer_sha256_lf": REPORT["pointer_sha256_lf"], "deterministic_content_fingerprint": REPORT["deterministic_content_fingerprint"],
    "research_release_fingerprint": REPORT["research_release_fingerprint"], "data_repo_git_head": GIT["head"],
    "data_repo_untracked_or_modified": GIT["status_porcelain"], "official_validator": OFFICIAL,
    "independent_verification_passed": REPORT["all_passed"], "line_ending_note": "CRLF working tree; hashes verified after CRLF->LF folding",
}
cfgmod.write_json(cfgmod.artifact_dir("release") / "release_fingerprint.json", {**FINGERPRINT, "verification": REPORT})
display(pd.Series({k: v for k, v in FINGERPRINT.items() if k != "official_validator"}, name="release fingerprint"))
""")

md(r"""
## 2. Load the release and confirm counts
Expected counts come from the documented release (`research_config.json`); we **verify** rather than trust them.
""")
code(r"""
T = loader.load_release_tables(DATA_ROOT, C)
exp = C["expected_counts"]
counts = pd.DataFrame({"table": list(T), "rows": [len(df) for df in T.values()]})
counts["expected"] = counts["table"].map(exp); counts["match"] = np.where(counts["expected"].isna(), "n/a", np.where(counts["rows"] == counts["expected"], "OK", "MISMATCH"))
display(counts)
st = T["listings"]["status"].value_counts()
print("listing status:", st.to_dict(), "| expected:", C["expected_listing_status"], "| match:", st.to_dict() == C["expected_listing_status"])
""")

md(r"""
## 3. Entity grains
Search happens at three **grains**, each with its own identity and text, and they must never be merged into one row set:

| Grain | Row = | Canonical ID | Human code | Searchable text comes from |
|---|---|---|---|---|
| **product** | one catalog product (279) | `products.external_id` | `source_product_code` (6-digit string) | display name + trade-reference description + commercial specification |
| **listing** | one supplier offer of a product (932) | `listings.external_id` | `display_code` (`LST-…`) | listing title + inherited product description + listing description/tags |
| **company** | one organization (500) | `companies.external_id` | `display_code` (`CMP-…`) | name + portfolio product descriptions + role/business attributes |

Company↔product association uses `company_products.source_product_code` (the documented source code), exactly as the plan prescribes.
""")

md(r"## 4. Join audit — orphans, agreement, accidental row multiplication  *(tests H1)*")
code(r"""
AUDIT = proj.join_audit(T)
display(AUDIT)
assert (AUDIT["orphans"] == 0).all() and (AUDIT["row_multiplication"] == 0).all()
print("Every canonical join resolves; no orphan keys; no join multiplies rows; all semantic agreement checks have 0 violations.")
""")
md(r"""
**Result.** H1 holds. The `AGREEMENT` rows go beyond key existence: the listing's source code, supplier, role and market agree with the
product, the eligible association and the supplier's company record. The gate "no unexplained join errors" is met.
""")

md(r"## 5. Field profile — nulls, duplicates, uniqueness")
code(r"""
def profile(df, name):
    rows = []
    for col in df.columns:
        s = df[col]
        hashable = s.map(lambda v: json.dumps(v, sort_keys=True) if isinstance(v, (dict, list)) else v)
        rows.append({"table": name, "field": col, "nulls": int(s.isna().sum()), "null_%": round(100 * s.isna().mean(), 1),
                     "distinct": int(hashable.nunique(dropna=True)), "unique_key": bool(hashable.is_unique)})
    return pd.DataFrame(rows)
PROF = pd.concat([profile(T[n], n) for n in ("products", "listings", "companies")])
display(PROF[PROF["nulls"] > 0])
print("Fields with ANY nulls (everything else is fully populated):", PROF[PROF['nulls'] > 0]['field'].tolist())
dups = {n: int(T[n]["external_id"].duplicated().sum()) for n in ("products", "listings", "companies")}
print("duplicate canonical IDs:", dups, "| duplicate display codes:",
      {"listings": int(T['listings']['display_code'].duplicated().sum()), "companies": int(T['companies']['display_code'].duplicated().sum())})
""")
code(r"""
display(PROF[PROF.table == "listings"].set_index("field")[["null_%", "distinct", "unique_key"]].T)
""")

md(r"""
## 6. Catalog visibility vs. commercial eligibility *(tests H5)*
The documented policy: **inactive** listings are excluded from the catalog; **out-of-stock** listings *remain visible*.
Being visible is **not** the same as being purchasable. These flags are kept distinct in the listing projection
(`catalog_visible`, `commercially_active`). Offline fixtures do not establish production authorization.
""")
code(r"""
P, L, CO = proj.build_all_projections(T, C["documented_release_id"]).values()
L = L.copy(); L["stock_positive"] = L["stock"].map(lambda s: float(s) > 0)
cross = pd.crosstab(L["status"], [L["catalog_visible"].rename("catalog_visible"), L["stock_positive"].rename("stock>0")])
display(cross)
summary = pd.DataFrame({"count": [len(L), L.catalog_visible.sum(), L.commercially_active.sum(), (~L.catalog_visible).sum(), ((~L.catalog_visible) & L.stock_positive).sum()]},
                       index=["all listings", "catalog visible", "commercially active (status active AND stock>0)", "excluded from catalog (inactive)", "inactive WITH positive stock"])
display(summary)
fig, ax = plt.subplots(figsize=(6.4, 2.6))
order = ["active", "out_of_stock", "inactive"]; vals = L["status"].value_counts().reindex(order)
bars = ax.barh(order[::-1], vals.values[::-1], color=[plotstyle.SERIES[i] for i in (7, 3, 0)][::-1], height=0.55)
ax.set_title("Listings by status (inactive = outside the catalog)"); ax.set_xlabel("listings"); plotstyle.label_bars(ax, "{:.0f}", horizontal=True)
ax.grid(axis="y", visible=False); plotstyle.save(fig, FIG / "nb01_status.png"); plt.show()
""")
md(r"""
**Result.** 888 listings (792 active + 96 out-of-stock) are catalog-visible; the 44 inactive ones are outside the catalog, **including 22 that still hold
positive stock** — a status-driven, not stock-driven, exclusion. Out-of-stock listings are visible but never commercially active.
""")

md(r"## 7. Languages, units, prices and quantity fields")
code(r"""
print("listing languages:", T["listings"]["language"].value_counts().to_dict(), "| company profile languages:", T["companies"]["profile_language"].value_counts().to_dict())
has_ar = {n: int(sum(textnorm.has_arabic(str(v)) for v in T[n].astype(str).values.ravel())) for n in ("products", "listings", "companies", "markets")}
print("cells containing Arabic script:", has_ar)
print("market-name encoding defects (UTF-8 read as Latin-1):", loader.mojibake_suspects(T["markets"]["name"]))
""")
code(r"""
u = L.groupby("unit").agg(listings=("entity_id", "size"))
u["products"] = L.groupby("unit")["product_id"].nunique()
u["basis_unit==unit"] = (L["price_basis_unit"] == L["unit"]).groupby(L["unit"]).all()
u["median_price_per_unit_USD"] = L.groupby("unit")["price_per_unit"].apply(lambda s: float(np.median(s.astype(float))))
display(u)
print("currency:", L["price_currency"].unique(), "| basis-quantity string forms:", L["price_basis_quantity"].value_counts().to_dict())
print("quantity_increment forms:", L["quantity_increment"].value_counts().to_dict(), "| maximum_order_quantity null:", int(L.maximum_order_quantity.isna().sum()), "/", len(L))
print("MOQ > stock (visible, active):", int(((L.moq.astype(float) > L.stock.astype(float)) & (L.status == 'active')).sum()))
""")
code(r"""
fig, axes = plt.subplots(1, 2, figsize=(10, 3.2))
for unit, color in zip(["KG", "PCS", "L", "M2", "M"], plotstyle.SERIES):
    v = L.loc[L.unit == unit, "price_per_unit"].astype(float)
    axes[0].scatter(np.full(len(v), unit), v, s=14, color=color, alpha=0.7, linewidths=0)
axes[0].set_yscale("log"); axes[0].set_title("Price per basis unit (USD, log scale)"); axes[0].set_ylabel("USD per unit")
axes[1].hist(np.log10(L.stock.astype(float).clip(lower=0.5)), bins=24, color=plotstyle.SERIES[0], edgecolor=plotstyle.SURFACE)
axes[1].set_title("Stock per listing (log10; 0 plotted at -0.3)"); axes[1].set_xlabel("log10(stock)")
plotstyle.save(fig, FIG / "nb01_price_stock.png"); plt.show()
""")
md(r"""
**Findings (units / prices).** Prices are USD only; the price basis unit always equals the listing unit; basis quantities are stored in **three string
forms** (`1`, `1.000`, `1.000000`) so they must be parsed with `Decimal`, never compared as text. `maximum_order_quantity` is null for all 932 listings
(nulls preserved, not filled). Prices span roughly two orders of magnitude *across* units, so a price filter is only meaningful within one unit — a reason to keep
price **structured** rather than embed it in text.

**H4 holds:** no Arabic script appears anywhere in the release; every listing and company profile is English. Arabic queries therefore cannot succeed by lexical matching.
A small source defect is also recorded: market name `TÃ¼rkiye` is mojibake for `Türkiye`.
""")

md(r"## 8. Product codes, identifiers and category structure")
code(r"""
codes = P["entity_code"]
print("type:", codes.map(type).unique(), "| lengths:", codes.str.len().value_counts().to_dict(), "| with leading zero:", int(codes.str.startswith('0').sum()))
as_int = codes.astype(int).astype(str)
print("codes that would CHANGE if mistakenly parsed as integers:", int((as_int != codes).sum()), "of", len(codes))
chapter = codes.str[:2]
fig, ax = plt.subplots(figsize=(10, 2.8))
cc = chapter.value_counts().sort_index(); ax.bar(cc.index, cc.values, color=plotstyle.SERIES[0], width=0.7)
ax.set_title("Products per HS chapter (first two code digits)"); ax.set_ylabel("products"); ax.tick_params(axis="x", labelrotation=90, labelsize=7)
plotstyle.save(fig, FIG / "nb01_chapters.png"); plt.show()
print("chapters represented:", chapter.nunique(), "| largest:", cc.sort_values(ascending=False).head(5).to_dict())
""")
md(r"""
**Finding.** Parsing codes as integers would corrupt a large share (every code with a leading zero: food and agriculture chapters 01–24). Codes must stay **strings**
and are indexed through a separate exact-match path, not embedded in free text. The 4-digit prefix (HS heading) is a natural hierarchy for code lookup.
""")

md(r"""
## 9. Text quality and representation comparison *(tests H2, H3)*
### 9.1 Where does the text come from, and how repetitive is it?
""")
code(r"""
def distinct_report(series, label):
    vc = series.value_counts()
    return {"field": label, "rows": len(series), "distinct": int(vc.size), "distinct_ratio": round(vc.size / len(series), 3),
            "most_common_count": int(vc.iloc[0]), "rows_in_repeated_values_%": round(100 * vc[vc > 1].sum() / len(series), 1)}
rep = pd.DataFrame([
    distinct_report(T["products"]["commercial_specification"].map(lambda s: s["display_name"]), "product display_name (raw)"),
    distinct_report(P["name"], "product name (boilerplate stripped)"),
    distinct_report(P["description"], "product reference_description"),
    distinct_report(T["listings"]["title"], "listing title (raw)"),
    distinct_report(L["name"], "listing name (boilerplate stripped)"),
    distinct_report(T["listings"]["description"], "listing description (raw)"),
    distinct_report(L["listing_description"], "listing description (stripped)"),
    distinct_report(CO["name"], "company name"),
    distinct_report(T["companies"]["description"], "company description (raw)"),
])
display(rep)
print("most repeated raw listing descriptions:"); display(T["listings"]["description"].value_counts().head(5).to_frame())
print("most repeated listing names:"); display(L["name"].value_counts().head(6).to_frame())
""")
code(r"""
gen = (P["name_raw"].str.startswith("Synthetic trade sample for")).sum()
print(f"{gen}/{len(P)} products carry the generic template 'Synthetic trade sample for <chapter heading>' as display name;",
      f"{len(P)-gen} have an individually written name.")
share = (L.groupby("name")["entity_id"].transform("size") > 1).mean()
print(f"{100*share:.1f}% of listings share their (cleaned) title with at least one other listing.")
""")

md(r"""
### 9.2 Representations A / B / C (+ C_lite)
Definitions (fields are kept separately in the projection so later notebooks can boost them):

* **A** = `name` only
* **B** = `name` + reference description (listing grain *inherits* the product description through the canonical product key; company grain uses the portfolio product descriptions)
* **C** = B + specification/tag text (physical form, unit, tags, templated saleable-unit sentence; for companies role/business/industry/country)
* **C_lite** = C without the templated saleable-unit sentence — isolates the effect of boilerplate

For each grain we measure **coverage** (non-empty), **uniqueness** (distinct texts), **token diversity** (vocabulary, tokens/document), **template repetition**
(share of documents whose text is an exact duplicate of another) and **indistinguishability** (mean maximum TF-IDF cosine similarity to *any other* document — high = documents are hard to tell apart).
""")
code(r"""
from sklearn.feature_extraction.text import TfidfVectorizer
PRO = {"product": P, "listing": L[L.catalog_visible].reset_index(drop=True), "company": CO}
rows = []
for grain, df in PRO.items():
    for r in proj.REPRESENTATIONS:
        texts = df[f"text_{r}"]
        toks = texts.map(lambda t: textnorm.tokenize(t, textnorm.N1))
        vocab = set(t for ts in toks for t in ts)
        vec = TfidfVectorizer(tokenizer=lambda s: s.split(), token_pattern=None, lowercase=False, sublinear_tf=True)
        X = vec.fit_transform(texts.map(lambda t: textnorm.normalize_text(t, textnorm.N1)))
        S = (X @ X.T).toarray(); np.fill_diagonal(S, 0)
        vc = texts.value_counts()
        rows.append({"grain": grain, "rep": r, "coverage_%": round(100 * (texts.str.len() > 0).mean(), 1),
                     "distinct_texts": int(vc.size), "distinct_ratio": round(vc.size / len(df), 3),
                     "duplicate_doc_%": round(100 * vc[vc > 1].sum() / len(df), 1), "vocab": len(vocab),
                     "tokens_per_doc": round(toks.map(len).mean(), 1), "type_token_ratio": round(len(vocab) / max(1, sum(map(len, toks))), 3),
                     "mean_max_cosine_to_other": round(S.max(axis=1).mean(), 3)})
REPCMP = pd.DataFrame(rows)
display(REPCMP)
""")
code(r"""
fig, axes = plt.subplots(1, 3, figsize=(11, 3.1), sharey=False)
for ax, grain in zip(axes, PRO):
    d = REPCMP[REPCMP.grain == grain].set_index("rep")
    ax.bar(d.index, d["distinct_ratio"], color=[plotstyle.color_for(r) for r in d.index], width=0.6)
    ax.set_title(f"{grain}: distinct text ratio"); ax.set_ylim(0, 1.08); plotstyle.label_bars(ax, "{:.2f}"); ax.grid(axis="x", visible=False)
plotstyle.save(fig, FIG / "nb01_distinct_ratio.png"); plt.show()
fig, axes = plt.subplots(1, 3, figsize=(11, 3.1))
for ax, grain in zip(axes, PRO):
    d = REPCMP[REPCMP.grain == grain].set_index("rep")
    ax.bar(d.index, d["mean_max_cosine_to_other"], color=[plotstyle.color_for(r) for r in d.index], width=0.6)
    ax.set_title(f"{grain}: mean nearest-neighbour cosine"); ax.set_ylim(0, 1.08); plotstyle.label_bars(ax, "{:.2f}"); ax.grid(axis="x", visible=False)
plotstyle.save(fig, FIG / "nb01_indistinguishability.png"); plt.show()
""")
md(r"""
**Reading the charts.** *Distinct ratio* (higher is better) shows how many documents have a unique text; *nearest-neighbour cosine* (lower is better for telling documents apart)
shows how close each document is to its most similar neighbour. Note the listing grain is evaluated on the 888 catalog-visible listings. Observations are summarised in §13.

### 9.3 Representative examples
""")
code(r"""
ex_codes = ["330300", "392330", "851830", "020230", "570500"]
for code_ in ex_codes:
    r = P[P.entity_code == code_].iloc[0]
    print(f"--- product {code_} ---")
    for rep_ in ("A", "B", "C"):
        print(f"[{rep_}] {r['text_' + rep_][:330]}")
lst = L[L.catalog_visible].sort_values("entity_id").iloc[[0, 120, 400]]
for _, r in lst.iterrows():
    print(f"--- listing {r.entity_code} (product {r.product_code}, {r.status}) ---")
    for rep_ in ("A", "B", "C"):
        print(f"[{rep_}] {r['text_' + rep_][:300]}")
""")
code(r"""
# Zipf-style view of the vocabulary and which tokens are "template" tokens (appear in a large fraction of documents)
from collections import Counter
fig, axes = plt.subplots(1, 2, figsize=(10, 3.2))
for grain, df in PRO.items():
    dfc = Counter(t for text in df["text_C"] for t in set(textnorm.tokenize(text, textnorm.N1)))
    freq = np.array(sorted(dfc.values(), reverse=True))
    axes[0].plot(range(1, len(freq) + 1), freq, color=plotstyle.color_for(grain), label=grain, linewidth=1.6)
axes[0].set_xscale("log"); axes[0].set_yscale("log"); axes[0].set_xlabel("token rank"); axes[0].set_ylabel("document frequency"); axes[0].set_title("Document-frequency distribution (representation C)"); axes[0].legend()
dfc = Counter(t for text in PRO["listing"]["text_C"] for t in set(textnorm.tokenize(text, textnorm.N1)))
top = pd.Series(dfc).sort_values(ascending=False).head(12)
axes[1].barh(top.index[::-1], (100 * top / len(PRO["listing"])).values[::-1], color=plotstyle.SERIES[0], height=0.6)
axes[1].set_title("Listing grain: most common tokens (% of docs)"); axes[1].set_xlabel("% of documents")
plotstyle.save(fig, FIG / "nb01_vocab.png"); plt.show()
TEMPLATE_TOKENS = {g: [t for t, n in Counter(t for text in df["text_C"] for t in set(textnorm.tokenize(text, textnorm.N1))).items() if n / len(df) >= 0.25] for g, df in PRO.items()}
print("tokens present in >=25% of documents (template-like, little discriminative value):"); print({g: sorted(v) for g, v in TEMPLATE_TOKENS.items()})
""")

md(r"## 10. Company grain")
code(r"""
print(CO["role"].value_counts().to_dict(), "| business types:", CO["business_type"].value_counts().to_dict())
print("portfolio size:", CO["portfolio_size"].value_counts().sort_index().to_dict())
print("companies with >=1 catalog-visible listing:", int((CO.visible_listing_count > 0).sum()), "(= suppliers:", int((CO.role == 'supplier').sum()), ")")
print("importer listings (should be 0):", int(CO.loc[CO.role == 'importer', 'visible_listing_count'].sum()))
display(CO[["entity_code", "name", "role", "market_name", "portfolio_size"]].head(5))
print("company description raw examples:", T["companies"]["description"].head(2).tolist(), "-> after boilerplate removal:", CO['spec'].head(1).tolist())
""")
md(r"""
Company text is almost entirely template: the descriptions carry only the country and role. **All discriminating product content for a company arrives through its portfolio** (joined by `source_product_code`),
so company-grain search is only as good as that join. Companies are documented as *either* supplier *or* importer, never both.

## 11. Field mapping — what is text, what stays structured, what is provenance
""")
code(r"""
FIELD_MAP = [
 # grain, source field(s), projection role, treatment
 ("product", "products.external_id", "identifier", "canonical entity_id"),
 ("product", "products.source_product_code", "identifier+exact-match key", "string, leading zeros preserved; NOT embedded in text"),
 ("product", "commercial_specification.display_name", "text: name", "boilerplate prefix stripped for text; raw kept as name_raw"),
 ("product", "products.reference_description", "text: description", "verbatim; heading = text before first colon"),
 ("product", "physical_form, unit, listing tags, saleable_unit_definition", "text: spec / spec_lite", "words only; saleable_unit_definition is templated (C only)"),
 ("product", "unit, allowed_uoms", "structured filter", "kept as columns"),
 ("product", "is_synthetic, release_id", "provenance", "carried on every row"),
 ("listing", "listings.external_id / display_code", "identifier / exact-match key", "canonical id; LST- code exact lookup"),
 ("listing", "listings.title", "text: name", "boilerplate stripped; raw kept"),
 ("listing", "product.reference_description (via product_external_id)", "text: description", "inherited by canonical join, documented"),
 ("listing", "listings.description, tags, physical_form", "text: spec", "templated; tags are 13 coarse groups"),
 ("listing", "status", "structured filter + visibility", "catalog_visible / commercially_active flags"),
 ("listing", "market_code, unit", "structured filter", "numeric market key; name only for display"),
 ("listing", "price (amount, currency, basis_quantity, basis_unit)", "structured filter", "strings kept; per-unit price via Decimal"),
 ("listing", "stock, moq, quantity_increment, maximum_order_quantity", "structured filter", "strings kept; nulls preserved"),
 ("listing", "supplier_external_id, product_external_id", "foreign keys", "never embedded in text"),
 ("company", "companies.external_id / display_code / name", "identifier / text: name", "CMP- code exact lookup"),
 ("company", "portfolio product reference descriptions (company_products)", "text: description", "joined via source_product_code"),
 ("company", "role, business_type, industry_group, market (country name)", "text: spec + structured filter", "role/market are also exact filters"),
 ("ALL", "material / category taxonomy / certifications / lead time / packaging", "ABSENT", "not in the release; NOT fabricated"),
]
FM = pd.DataFrame(FIELD_MAP, columns=["grain", "source", "role_in_search", "treatment"]); display(FM)
""")

md(r"## 12. Write artifacts, quality report and prove the source is unchanged")
code(r"""
outdir = cfgmod.artifact_dir("projections")
manifest = {"release_id": REPORT["release_id"], "research_release_fingerprint": REPORT["research_release_fingerprint"], "projections": {}}
import hashlib
for grain, df in proj.build_all_projections(T, C["documented_release_id"]).items():
    rows = json.loads(df.to_json(orient="records", force_ascii=False))
    path = outdir / f"{grain}_projection.jsonl"; cfgmod.write_jsonl(path, rows)
    manifest["projections"][grain] = {"file": path.name, "rows": len(rows), "sha256": hashlib.sha256(path.read_bytes()).hexdigest(), "columns": list(df.columns)}
cfgmod.write_json(outdir / "projection_manifest.json", manifest)
cfgmod.write_json(outdir / "field_mapping.json", [dict(zip(["grain", "source", "role_in_search", "treatment"], r)) for r in FIELD_MAP])
REPCMP.to_csv(outdir / "representation_comparison.csv", index=False)
print({g: (v["rows"], v["sha256"][:12]) for g, v in manifest["projections"].items()})
# reproducibility: second build must be byte-identical
again = proj.build_all_projections(T, C["documented_release_id"])
rebuilt_ok = all(df.equals(proj.build_all_projections(T, C["documented_release_id"])[g]) for g, df in again.items())
print("projection rebuild identical:", rebuilt_ok)
""")
code(r"""
AFTER = release.repo_file_hashes(DATA_ROOT)
DIFF = release.diff_hashes(BEFORE, AFTER)
print("data repository file diff (baseline vs now):", DIFF)
assert not DIFF["added"] and not DIFF["removed"] and not DIFF["modified"], "SOURCE REPOSITORY CHANGED"
quality = {
  "release": {"id": REPORT["release_id"], "independent_verification_passed": REPORT["all_passed"], "official_validator_returncode": OFFICIAL["returncode"]},
  "counts": counts.set_index("table")["rows"].to_dict(),
  "joins": {"orphans_total": int(AUDIT["orphans"].sum()), "row_multiplication_total": int(AUDIT["row_multiplication"].astype(int).sum())},
  "status": L["status"].value_counts().to_dict(), "catalog_visible": int(L.catalog_visible.sum()), "commercially_active": int(L.commercially_active.sum()),
  "languages": {"listing": T["listings"]["language"].value_counts().to_dict(), "arabic_cells": has_ar},
  "nulls": PROF[PROF.nulls > 0][["table", "field", "nulls"]].to_dict("records"),
  "source_defects": {"market_name_mojibake": loader.mojibake_suspects(T["markets"]["name"]), "basis_quantity_string_forms": L["price_basis_quantity"].value_counts().to_dict(),
                      "generic_product_names": int(gen), "maximum_order_quantity_null": int(L.maximum_order_quantity.isna().sum())},
  "template_tokens": TEMPLATE_TOKENS, "source_unchanged": True, "data_repo_files_hashed": len(AFTER),
}
cfgmod.write_json(cfgmod.REPORTS / "01_data_quality_report.json", quality)
print(json.dumps({k: quality[k] for k in ("release", "joins", "catalog_visible", "commercially_active", "source_unchanged")}, indent=2))
""")

md(r"## 13. Findings, recommended candidate representations, limitations")
code(r"""
rc = REPCMP.pivot(index="grain", columns="rep", values=["distinct_ratio", "mean_max_cosine_to_other", "vocab"])
display(rc)
d = REPCMP.set_index(["grain", "rep"])
lines = []
for g in PRO:
    lines.append(f"- **{g}**: distinct-text ratio A={d.loc[(g,'A'),'distinct_ratio']:.3f} -> B={d.loc[(g,'B'),'distinct_ratio']:.3f} -> C={d.loc[(g,'C'),'distinct_ratio']:.3f} (C_lite={d.loc[(g,'C_lite'),'distinct_ratio']:.3f}); "
                 f"nearest-neighbour cosine A={d.loc[(g,'A'),'mean_max_cosine_to_other']:.3f}, B={d.loc[(g,'B'),'mean_max_cosine_to_other']:.3f}, C={d.loc[(g,'C'),'mean_max_cosine_to_other']:.3f}.")
display(Markdown("**Measured representation effects (from §9.2):**\n\n" + "\n".join(lines)))
""")
md(r"""
### Findings (each tied to the numbers above)
1. **Release integrity (H1 ✔).** The independently verified release matches the documented ID, pointer hash, every artifact's SHA-256/size (after CRLF→LF folding), all ten JSON Schemas and every expected count. All joins resolve with zero orphans and zero row multiplication; semantic agreement checks have zero violations.
2. **The official validator cannot run on this checkout (finding, not a data defect).** Raw-byte hashing meets CRLF files and git-ignored upstream inputs are absent. Recorded in §1.1 with its actual output.
3. **Listing text cannot separate listings of the same product (H2 ✔, stronger than expected).** Listing text is a pure function of the product (title template + inherited description + tags), so the 888 catalog-visible listings carry only **279 distinct texts at every representation** (distinct ratio 0.314 for B/C, 0.234 for A, which collapses to 208 distinct titles): *every* listing has at least one textually identical sibling and the nearest-neighbour cosine is exactly 1.0. Within-product ordering of listings therefore has to come from structured fields (market, price, stock, MOQ, status) or from deterministic tie-breaking — never from text.
4. **The reference description is the load-bearing text for products; specification text *hurts* (H3 partly refuted).** At product grain A leaves 42.7% of products with a duplicated text (208 distinct); B makes all 279 unique and has the lowest nearest-neighbour cosine (0.486). C *raises* that similarity to 0.565 (C_lite 0.521) because it appends templated tokens (`1`, `pcs`, `kg`, `saleable`, `item`, …). Company text is different: B/C add the portfolio descriptions (about 51–58 tokens per company) and the nearest-neighbour cosine is high (0.87) because portfolios share generic heading words (`articles`, `nes`, `other`), so company-grain text is dense but not very discriminative.
5. **No Arabic text exists (H4 ✔).** Lexical search cannot serve Arabic queries on this corpus; that needs query-side translation/semantic models (later waves) or a bilingual catalog.
6. **Visibility ≠ eligibility (H5 ✔).** 888 visible vs 792 commercially active; 22 inactive listings hold positive stock. Both flags are kept.
7. **Structured fields stay structured.** Price/stock/MOQ strings need `Decimal`; basis-quantity has three string forms; `maximum_order_quantity` is always null; product codes need string handling (leading zeros).
8. **Source defects to report upstream:** `TÃ¼rkiye` mojibake; duplicated word `Synthetic Synthetic …` in some names; 233/279 product names are generic templates.

### Recommended **candidate** representations (not a final ranking choice)
* **Product grain:** B (name + reference description) as primary candidate; A as a lower bound; C_lite to test whether specification words help; C (with the templated saleable-unit sentence) is expected to be the weakest candidate by the distinctiveness measure and should be run mainly as a control. Product code via a separate exact-match field.
* **Listing grain:** B with the *inherited* product description (listing-local text alone is nearly uninformative); keep status/market/price/stock/MOQ as structured filters, and expect text to rank *products*, with structure/ID tie-breaking ordering listings.
* **Company grain:** B from portfolio descriptions as the primary candidate, A (name) for name lookup; role and country are better as exact filters than as text.
* Notebook 03 measures these candidates against provisional judgments — the choice is **not** made here.

### Limitations
* Entirely synthetic and generated from templates: text diversity and vocabulary are far narrower than a real catalog; conclusions do not generalize to real-world quality.
* Product names come from HS chapter headings, so lexical similarity partly mirrors the HS hierarchy.
* Price/stock/MOQ distributions are synthetic. Historical trade counts were **not** used (no reputation/demand inference).
* Gate status: no unexplained join errors ✔; missing fields (material/category/certification/lead time/packaging) and limitations documented ✔.
""")
