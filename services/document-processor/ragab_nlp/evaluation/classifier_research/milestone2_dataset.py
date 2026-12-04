"""Milestone 2 - dataset inventory, leakage audit and split manifests for the classifier research.

Produces (all reproducible from the temp caches filled by build_corpus.py):
  * corpus_manifest.json : one row per development document (no text) + the company-grouped fold assignment and its fingerprint;
  * evaluation/results/classifier_research/dataset_report.json / .md : inventory (B1) and leakage audit (B2).

Independence is NOT inferred from identifiers alone: in this generator a company is bound to one layout/theme/language, and the documents
of a company are produced from the same template, so the company is the unit of splitting; cross-company text similarity is measured
separately and reported.

Run (from the project root):  python ragab_nlp/evaluation/classifier_research/milestone2_dataset.py
"""
import sys

sys.dont_write_bytecode = True

import collections
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common as C  # noqa: E402
import framework as F  # noqa: E402
from sklearn.metrics.pairwise import cosine_similarity  # noqa: E402


def md_table(header, rows):
    out = ["| " + " | ".join(header) + " |", "|" + "|".join("---" for _ in header) + "|"]
    return "\n".join(out + ["| " + " | ".join("" if c is None else str(c) for c in r) + " |" for r in rows])


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    C.RESULTS.mkdir(parents=True, exist_ok=True)
    docs, info = F.build_pool()
    folds = F.company_folds(docs, 5)
    fp = F.folds_fingerprint(docs, folds)

    # ---------------- B1 inventory
    inv = {}
    for t in C.TYPES:
        ds = [d for d in docs if d["type"] == t]
        if not ds:
            inv[t] = {"documents": 0}
            continue
        statuses = collections.Counter(p.get("status") for d in ds for p in d["reading"]["pages"])
        inv[t] = {"documents": len(ds), "by_split": dict(collections.Counter(d["split"] for d in ds)),
                  "companies": len({d["company"] for d in ds}), "templates(layout|theme|variant)": len({d["template"] for d in ds}),
                  "layouts": dict(collections.Counter(d["layout"] for d in ds)), "sources": dict(collections.Counter(d["source"] for d in ds)),
                  "languages": dict(collections.Counter(d["locale"] for d in ds)),
                  "pages": dict(collections.Counter(d["pages"] for d in ds)), "median_chars": int(np.median([len(d["text"]) for d in ds])),
                  "pages_text_readable_share": round(statuses.get("text_readable", 0) / sum(statuses.values()), 3),
                  "documents_with_boxes": sum(1 for d in ds if any(b.get("bbox") for p in d["reading"]["pages"] for b in p.get("blocks", [])))}
    # exact duplicates (raw and digit-masked) inside the pool
    raw = collections.defaultdict(list); masked = collections.defaultdict(list)
    for d in docs:
        raw[C.sha(d["text"])].append(d["key"]); masked[C.sha(DA_norm(d["text"]))].append(d["key"])
    dup_raw = sum(len(v) - 1 for v in raw.values() if len(v) > 1)
    dup_masked_groups = [v for v in masked.values() if len(v) > 1]
    cross_class_masked = [v for v in dup_masked_groups if len({k.split("__")[1] for k in v}) > 1]

    # ---------------- B2 leakage: companies, folds, cross-company near-duplicates
    by_split = {s: {d["company"] for d in docs if d["split"] == s} for s in ("train", "validation")}
    shared_tv = sorted(by_split["train"] & by_split["validation"])
    test_docs, _ = C.load_cached_docs(("test",))
    hist = C.historical_test_ids()
    test_hist = [d for d in test_docs if d["document_id"] in hist]
    test_companies = {d["company"] for d in test_hist}
    dev_companies = {d["company"] for d in docs}
    fold_companies = {k: {d["company"] for d, f in zip(docs, folds) if f == k} for k in sorted(set(folds))}
    leaked = [c for c in dev_companies if sum(c in v for v in fold_companies.values()) > 1]
    vec = F.word_vec((1, 1), 2).fit([d["text"] for d in docs])
    X = vec.transform([d["text"] for d in docs])
    sim = cosine_similarity(X)
    comp = np.array([d["company"] for d in docs]); typ = np.array([d["type"] for d in docs])
    np.fill_diagonal(sim, 0)
    same_class_cross = np.where((comp[:, None] != comp[None, :]) & (typ[:, None] == typ[None, :]), sim, 0).max(1)
    other_class = np.where(typ[:, None] != typ[None, :], sim, 0).max(1)
    near = {"cross_company_same_class_nearest_cosine": {"median": round(float(np.median(same_class_cross)), 3), "share_ge_0.95": round(float((same_class_cross >= 0.95).mean()), 3),
                                                       "share_ge_0.98": round(float((same_class_cross >= 0.98).mean()), 3)},
            "other_class_nearest_cosine": {"median": round(float(np.median(other_class)), 3), "share_ge_0.95": round(float((other_class >= 0.95).mean()), 3)}}
    tx = vec.transform([d["text"] for d in test_hist])
    st = cosine_similarity(tx, X).max(1)
    test_vs_dev = {"historical_test_documents": len(test_hist), "test_companies": sorted(test_companies),
                   "companies_shared_with_development_pool": sorted(test_companies & dev_companies),
                   "identical_text_in_development_pool": int(sum(C.sha(d["text"]) in raw for d in test_hist)),
                   "nearest_dev_cosine": {"median": round(float(np.median(st)), 3), "max": round(float(st.max()), 3), "share_ge_0.95": round(float((st >= 0.95).mean()), 3)}}

    report = {"dataset_version": info["dataset_version"], "fold_fingerprint": fp, "pool": info,
              "inventory_per_class": inv,
              "duplicates": {"documents_identical_to_another_document": dup_raw, "digit_masked_duplicate_groups": len(dup_masked_groups),
                             "digit_masked_groups_spanning_two_classes": len(cross_class_masked)},
              "leakage_audit": {"companies_in_both_train_and_validation": shared_tv, "companies_in_more_than_one_cv_fold": leaked,
                                "fold_sizes": {str(k): int((folds == k).sum()) for k in sorted(set(folds))},
                                "fold_companies": {str(k): len(v) for k, v in fold_companies.items()},
                                "text_similarity": near, "historical_test_vs_development": test_vs_dev},
              "provenance": {"origin": "AyoubChLin/Company-document-dataset-v2 (Hugging Face), PDFs fetched through the project's Intake and read by Reading",
                             "synthetic_vs_real": "ALL synthetic (template-generated); no real document", "labels": "generator labels (the config name); not human-reviewed",
                             "template_independence": "company is the template unit (one layout/theme/language per company); two generator source families (adventureworks, northwind) detectable from `variant`",
                             "language": "English and French only"}}
    manifest = {"dataset_version": info["dataset_version"], "fold_fingerprint": fp, "folds": 5, "seed": F.SEED,
                "documents": [{"key": d["key"], "type": d["type"], "split": d["split"], "company": d["company"], "template": d["template"], "source": d["source"],
                               "locale": d["locale"], "pages": d["pages"], "chars": len(d["text"]), "fold": int(f)} for d, f in zip(docs, folds)]}
    C.MANIFEST.write_text(json.dumps(manifest, indent=1, ensure_ascii=False), encoding="utf-8")
    (C.RESULTS / "dataset_report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

    L = ["# Dataset report: development corpus for the classifier research", "",
         "**SYNTHETIC DATASET.** Template-generated documents with generator labels (not human-reviewed). No real document is included.", "",
         f"Dataset version `{info['dataset_version']}`; fold fingerprint `{fp}` (5 company-grouped folds, seed {F.SEED}). Documents: {info['documents']}, companies: {info['companies']}.", "",
         "## Inventory (B1)", "", md_table(["class", "docs", "train/val", "companies", "templates", "languages", "sources", "pages", "median chars", "text-readable pages"],
                                           [[t, v.get("documents"), v.get("by_split"), v.get("companies"), v.get("templates(layout|theme|variant)"), v.get("languages"), v.get("sources"),
                                             v.get("pages"), v.get("median_chars"), v.get("pages_text_readable_share")] for t, v in inv.items()]), "",
         f"Classes below 20 documents: {info['classes_below_minimum'] or 'none'}.", "",
         "## Leakage audit (B2)", "", "```", json.dumps({"duplicates": report["duplicates"], **report["leakage_audit"]}, indent=1, ensure_ascii=False), "```", "",
         "## Provenance and limits", "", *[f"- **{k}**: {v}" for k, v in report["provenance"].items()], "",
         "- The historical test documents come from companies that are not in the development pool (see `companies_shared_with_development_pool`); they are already seen and are NOT a fresh test set.",
         "- Near-duplicate checks use word TF-IDF cosine; same-template documents of one company are very similar by construction, which is why folds are grouped by company.", ""]
    (C.RESULTS / "dataset_report.md").write_text("\n".join(L), encoding="utf-8")
    print(json.dumps({"pool": info, "duplicates": report["duplicates"], "leakage": {k: v for k, v in report["leakage_audit"].items() if k != "fold_companies"}}, indent=1, ensure_ascii=False))


def DA_norm(text):
    return C.DA.normalised(text)


if __name__ == "__main__":
    main()
