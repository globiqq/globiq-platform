"""Milestone 4b - SetFit versus simpler baselines in the FEW-SHOT regime (the regime SetFit is designed for).

The development corpus is NOT data-starved (hundreds of documents per class), so SetFit is not a natural candidate here; this experiment asks
whether, with only k labelled documents per class taken from DIFFERENT companies, contrastive fine-tuning of the multilingual MiniLM encoder
beats (a) TF-IDF + Logistic Regression and (b) frozen embeddings + Logistic Regression trained on exactly the same documents.
Test set: the documents of company fold 0 (companies never used for the shots). Input of the encoder models: the first ~110 words
(the head of the document); the TF-IDF model sees the full text. CPU only.

Run (from the project root; downloads the MiniLM checkpoint if it is not cached):
    python ragab_nlp/evaluation/classifier_research/milestone5b_setfit.py --shots 8 --seeds 2
"""
import sys

sys.dont_write_bytecode = True

import argparse
import json
import time
import warnings
from pathlib import Path

import numpy as np

warnings.filterwarnings("ignore")
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common as C  # noqa: E402
import framework as F  # noqa: E402
import milestone4_embeddings as M4  # noqa: E402
from sklearn.linear_model import LogisticRegression  # noqa: E402
from sklearn.metrics import f1_score  # noqa: E402


def patch_datasets_for_python_314():
    """datasets' pickler wrapper calls dill's _batch_setitems(items) without the `obj` argument Python 3.14 passes. In-process shim only;
    no installed package is modified."""
    import dill
    import datasets.utils._dill as du

    def _batch_setitems(self, items, obj=None):
        try:
            items = sorted(items)
        except Exception:
            from datasets.fingerprint import Hasher
            items = sorted(items, key=lambda x: Hasher.hash(x[0]))
        dill.Pickler._batch_setitems(self, items, obj)
    du.Pickler._batch_setitems = _batch_setitems


def head(text, words=110):
    return " ".join(text.split()[:words])


def shots_indices(docs, folds, k, seed):
    rng = np.random.default_rng(seed)
    y = np.array([d["type"] for d in docs]); comp = np.array([d["company"] for d in docs])
    idx = []
    for c in C.TYPES:
        pool = np.where((folds != 0) & (y == c))[0]
        companies = rng.permutation(sorted(set(comp[pool])))
        for i in range(k):
            comp_i = companies[i % len(companies)]
            cand = [j for j in pool if comp[j] == comp_i and j not in idx]
            idx.append(int(rng.choice(cand)))
    return np.array(idx)


def metrics(P, y_test):
    yi = np.array([C.TYPES.index(t) for t in y_test])
    pred = P.argmax(1)
    return {"accuracy": round(float((pred == yi).mean()), 4), "macro_f1": round(float(f1_score(yi, pred, average="macro", zero_division=0)), 4),
            "log_loss": round(float(-np.mean(np.log(np.clip(P[np.arange(len(yi)), yi], 1e-12, 1)))), 4), "mean_top1_confidence": round(float(P.max(1).mean()), 4)}


def cols(classes, proba):
    out = np.zeros((proba.shape[0], len(C.TYPES)))
    for j, c in enumerate(classes):
        out[:, C.TYPES.index(c)] = proba[:, j]
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--shots", type=int, default=8)
    ap.add_argument("--seeds", type=int, default=2)
    ap.add_argument("--epochs", type=int, default=1)
    ap.add_argument("--iterations", type=int, default=10)
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    docs, info = F.build_pool(variants=False)
    folds = F.company_folds(docs, 5)
    y = np.array([d["type"] for d in docs])
    test = np.where(folds == 0)[0]
    Xe, meta = M4.get_embeddings("minilm", docs)
    out = {"shots_per_class": args.shots, "test_documents": int(len(test)), "test_companies": len({docs[i]["company"] for i in test}), "runs": []}
    for seed in range(args.seeds):
        tr = shots_indices(docs, folds, args.shots, seed)
        run = {"seed": seed, "training_documents": int(len(tr)), "training_companies": len({docs[i]["company"] for i in tr})}
        pipe = F.CANDIDATES["M1b_word_lr_C100"](); pipe.fit([docs[i]["fields"] for i in tr], y[tr])
        run["tfidf_word_lr_C100"] = metrics(cols(list(pipe.classes_), pipe.predict_proba([docs[i]["fields"] for i in test])), y[test])
        lr = LogisticRegression(C=100, max_iter=3000, class_weight="balanced").fit(Xe[tr], y[tr])
        run["frozen_minilm_lr_C100"] = metrics(cols(list(lr.classes_), lr.predict_proba(Xe[test])), y[test])
        try:
            patch_datasets_for_python_314()
            from datasets import Dataset
            from setfit import SetFitModel, Trainer, TrainingArguments
            t0 = time.time()
            model = SetFitModel.from_pretrained(M4.ENCODERS["minilm"]["id"])
            labels = [C.TYPES.index(t) for t in y[tr]]
            ds = Dataset.from_dict({"text": [head(docs[i]["fields"]["full"]) for i in tr], "label": labels})
            targs = TrainingArguments(batch_size=16, num_epochs=args.epochs, num_iterations=args.iterations, seed=seed, show_progress_bar=False,
                                      report_to="none")
            Trainer(model=model, args=targs, train_dataset=ds).train()
            train_s = time.time() - t0
            t0 = time.time()
            P = np.asarray(model.predict_proba([head(docs[i]["fields"]["full"]) for i in test]))
            infer_s = time.time() - t0
            run["setfit_minilm"] = {**metrics(P, y[test]), "train_seconds": round(train_s, 0), "inference_ms_per_document": round(infer_s / len(test) * 1000, 1),
                                    "peak_rss_mb": F.peak_rss_mb()}
        except Exception as exc:
            run["setfit_minilm"] = {"error": f"{type(exc).__name__}: {exc}"}
        out["runs"].append(run)
        print(json.dumps(run), flush=True)
    F.register("m4b__setfit_vs_baselines", {"dataset_version": info["dataset_version"], **out})
    (C.RESULTS / "m4b_setfit.json").write_text(json.dumps(out, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
