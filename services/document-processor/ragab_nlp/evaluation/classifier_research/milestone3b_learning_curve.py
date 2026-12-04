"""Milestone 3b - sample efficiency: accuracy and probability quality as a function of the number of TRAINING COMPANIES per class.

Company-grouped CV saturates on this dataset (every full-text candidate reaches ~100%), so it cannot rank candidates. Real collections will be
small, so the question that separates candidates is: how few templates (companies) per class are enough to recognise a class on an UNSEEN
company? For each of the 5 company folds, `n` training companies per class are sampled (3 random repeats) from the companies outside the fold
and the model is judged on the held-out fold. n=1 means a single template per class.

Run (from the project root):
    python ragab_nlp/evaluation/classifier_research/milestone3b_learning_curve.py --learners pipeline:M0_word_lr_C1,pipeline:M1b_word_lr_C100
"""
import sys

sys.dont_write_bytecode = True

import argparse
import json
from pathlib import Path

import numpy as np
from joblib import Parallel, delayed

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common as C  # noqa: E402
import framework as F  # noqa: E402
import learners as L  # noqa: E402

NS = (1, 2, 3, 5, 8)


def make_learner(spec, docs):
    kind, *rest = spec.split(":")
    if kind == "pipeline":
        return L.PipelineLearner(rest[0], docs)
    import milestone4_embeddings as M4
    X, _ = M4.get_embeddings(rest[0], docs)
    return L.EmbedLearner(rest[0], float(rest[1]), docs, X, float(rest[2]) if kind == "hybrid" else None)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--learners", required=True)
    ap.add_argument("--repeats", type=int, default=3)
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    docs, info = F.build_pool(variants=False)
    folds = F.company_folds(docs, 5)
    y = np.array([d["type"] for d in docs]); comp = np.array([d["company"] for d in docs])
    yi = np.array([C.TYPES.index(t) for t in y])
    out = {}
    for spec in args.learners.split(","):
        learner = make_learner(spec, docs)

        def job(k, n, r):
            rng = np.random.default_rng(1000 * k + 10 * n + r)
            test = np.where(folds == k)[0]
            train = []
            for c in C.TYPES:
                cands = sorted(set(comp[(folds != k) & (y == c)]))
                if not cands:
                    continue
                pick = set(rng.choice(cands, min(n, len(cands)), replace=False))
                train += [i for i in np.where((folds != k) & (y == c))[0] if comp[i] in pick]
            P = learner.predict_idx(np.array(train), test)
            ok = P.argmax(1) == yi[test]
            ll = float(-np.mean(np.log(np.clip(P[np.arange(len(test)), yi[test]], 1e-12, 1))))
            return n, float(ok.mean()), ll, float(P.max(1).mean()), len(train)

        res = Parallel(n_jobs=5)(delayed(job)(k, n, r) for k in range(5) for n in NS for r in range(args.repeats))
        curve = {}
        for n in NS:
            rows = [x for x in res if x[0] == n]
            curve[n] = {"argmax_accuracy": [round(float(np.mean([x[1] for x in rows])), 4), round(float(np.std([x[1] for x in rows])), 4)],
                        "log_loss": round(float(np.mean([x[2] for x in rows])), 4), "mean_top1_confidence": round(float(np.mean([x[3] for x in rows])), 4),
                        "mean_training_documents": round(float(np.mean([x[4] for x in rows])), 0)}
        out[learner.name] = curve
        print(learner.name, json.dumps({n: (v["argmax_accuracy"][0], v["log_loss"]) for n, v in curve.items()}), flush=True)
    F.register("m3b__" + "+".join(out), {"dataset_version": info["dataset_version"], "protocol": "n training companies per class, 5 company folds x repeats", "curves": out})
    (C.RESULTS / "m3b_learning_curve.json").write_text(json.dumps(out, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
