"""Milestone 3 - classical ML candidates under leakage-safe protocols (development data only; the historical test set is not read).

Protocols (every prediction comes from a model that never saw the document's company):
  company : 5-fold company-grouped, stratified (primary protocol; the numbers used to compare candidates);
  source  : train on one generator family (adventureworks / northwind), test on the other (both directions);
  layout  : leave-one-layout-out (modern / letterhead / sidebar / classic);
  lang    : train on English companies only, test on French companies (language transfer).
Plus robustness variants on the company folds (title masked, blocks shuffled, header band removed, first 40% of blocks, first page only):
the model is trained on the ORIGINAL training documents and predicts the perturbed test documents.

Per candidate it records: argmax metrics, probability metrics, per-class results, per-language/source/layout results, a company bootstrap
interval, fit time, inference latency, serialized size and checksum, peak memory. Results go to evaluation/results/classifier_research/.

Run (from the project root):
    python ragab_nlp/evaluation/classifier_research/milestone3_classical.py
    python ragab_nlp/evaluation/classifier_research/milestone3_classical.py --candidates M0_word_lr_C1,M1a_word_lr_C10 --protocols company
"""
import sys

sys.dont_write_bytecode = True

import argparse
import json
import time
from pathlib import Path

import joblib
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common as C  # noqa: E402
import framework as F  # noqa: E402

OOF_DIR = C.RESULTS / "oof"


def protocol_assignments(docs):
    src = np.array([d["source"] for d in docs]); lay = np.array([d["layout"] for d in docs]); loc = np.array([d["locale"] for d in docs])
    out = {}
    out["company"] = (F.company_folds(docs, 5), None, np.ones(len(docs), bool))
    s_vals = sorted(set(src)); out["source"] = (np.array([s_vals.index(s) for s in src]), None, np.ones(len(docs), bool))
    l_vals = sorted(set(lay)); out["layout"] = (np.array([l_vals.index(s) for s in lay]), None, np.ones(len(docs), bool))
    lang_folds = np.where(loc == "fr", 0, -1)
    out["lang"] = (lang_folds, None, loc == "en")           # test fold 0 = French documents, trained on English only
    return out


def eligible_mask(docs, folds, train_mask, min_train=10):
    """A document can only be judged if its class has at least `min_train` TRAINING documents under the protocol; otherwise the class is
    unknown to the model by construction (e.g. a class that exists in one generator family only). The excluded counts are reported."""
    y = np.array([d["type"] for d in docs])
    ok = np.zeros(len(docs), bool)
    for k in sorted(k for k in set(folds) if k >= 0):
        tr = (folds != k) & train_mask
        for c in set(y[folds == k]):
            if (y[tr] == c).sum() >= min_train:
                ok[(folds == k) & (y == c)] = True
    return ok


def evaluate_scope(probs, docs, mask, eligible=None):
    m = mask if eligible is None else (mask & eligible)
    idx = np.where(m)[0]
    sub = [docs[i] for i in idx]
    res = F.summarize(probs[idx], sub)
    res["scope"] = {"documents_in_protocol_test_folds": int(mask.sum()), "documents_judged": int(m.sum()),
                    "excluded_class_absent_from_training": int(mask.sum() - m.sum()),
                    "excluded_classes": sorted({docs[i]["type"] for i in np.where(mask & ~m)[0]}) if eligible is not None else []}
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--candidates", default=",".join(F.CANDIDATES))
    ap.add_argument("--protocols", default="company,source,layout,lang")
    ap.add_argument("--no-variants", action="store_true")
    ap.add_argument("--tag", default="m3")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    C.RESULTS.mkdir(parents=True, exist_ok=True); OOF_DIR.mkdir(parents=True, exist_ok=True)

    docs, info = F.build_pool()
    assign = protocol_assignments(docs)
    y = np.array([d["type"] for d in docs])
    summary_rows = []
    for name in args.candidates.split(","):
        t0 = time.time()
        rec = {"candidate": name, "dataset_version": info["dataset_version"], "protocols": {}}
        for proto in args.protocols.split(","):
            folds, _, train_mask = assign[proto]
            variants = F.VARIANTS if (proto == "company" and not args.no_variants) else ()
            try:
                probs, fit_times, var = F.oof_probabilities(name, docs, folds, variants=variants, train_mask=train_mask)
            except Exception as exc:       # a candidate failing under one protocol must not hide the others
                rec["protocols"][proto] = {"error": f"{type(exc).__name__}: {exc}"}
                print(f"  {name} / {proto}: ERROR {exc}", flush=True)
                continue
            test_mask = (np.ones(len(docs), bool) if proto in ("company",) else (np.array([d["locale"] == "fr" for d in docs]) if proto == "lang" else np.ones(len(docs), bool)))
            res = evaluate_scope(probs, docs, test_mask, eligible_mask(docs, folds, train_mask))
            res["fit_seconds_per_fold_mean"] = round(float(np.mean(fit_times)), 2)
            res["folds_fingerprint"] = F.folds_fingerprint(docs, folds)
            if proto == "company":
                res["bootstrap"] = F.company_bootstrap(probs, docs)
                np.savez_compressed(OOF_DIR / f"{name}.npz", probs=probs, keys=np.array([d["key"] for d in docs]))
                res["robustness"] = {}
                for v, pv in var.items():
                    ok = (np.array(C.TYPES)[pv.argmax(1)] == y)
                    res["robustness"][v] = {"argmax_accuracy": round(float(ok.mean()), 4), "mean_top1_confidence": round(float(pv.max(1).mean()), 4),
                                            "change_vs_original": round(float(ok.mean() - (np.array(C.TYPES)[probs.argmax(1)] == y).mean()), 4),
                                            "invoice_recall": round(float(ok[y == "invoice"].mean()), 4)}
                    np.savez_compressed(OOF_DIR / f"{name}__{v}.npz", probs=pv, keys=np.array([d["key"] for d in docs]))
            rec["protocols"][proto] = res
        # final fit on the whole pool: latency, size, checksum, memory
        pipe = F.CANDIDATES[name]()
        t1 = time.time(); pipe.fit([d["fields"] for d in docs], y); final_fit = time.time() - t1
        sample = [d["fields"] for d in docs[::max(1, len(docs) // 60)]][:60]
        t1 = time.time()
        for x in sample:
            F.Model(pipe).proba([x])
        latency_ms = (time.time() - t1) / len(sample) * 1000
        tmp = C.RESULTS / "_tmp_model.joblib"
        joblib.dump(pipe, tmp)
        rec["final_model"] = {"fit_seconds_all_pool": round(final_fit, 1), "inference_ms_per_document": round(latency_ms, 2),
                              "artifact_bytes": tmp.stat().st_size, "artifact_sha256": C.sha(tmp.read_bytes().hex())[:16], "peak_rss_mb": F.peak_rss_mb()}
        tmp.unlink()
        rec["wall_seconds"] = round(time.time() - t0, 1)
        F.register(f"{args.tag}__{name}", rec)
        c = rec["protocols"].get("company", {})
        row = {"candidate": name, **{p: rec["protocols"].get(p, {}).get("argmax_accuracy") for p in ("company", "source", "layout", "lang")},
               "macro_f1": c.get("macro_f1"), "log_loss": c.get("log_loss"), "ece": c.get("ece_10_equal_width_bins"),
               "ms/doc": rec["final_model"]["inference_ms_per_document"]}
        summary_rows.append(row)
        print(json.dumps(row), f"[{rec['wall_seconds']}s]", flush=True)
    (C.RESULTS / f"{args.tag}_summary.json").write_text(json.dumps(summary_rows, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
