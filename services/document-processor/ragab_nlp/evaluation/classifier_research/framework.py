"""Experiment framework: development pool, leakage-safe folds, candidate models, out-of-fold evaluation, registry.

DEVELOPMENT POOL = train + validation documents of the dataset (never the test split). The historical test documents are a separate,
already-seen hold-out used once at the end for the frozen candidate.

Folds are grouped by COMPANY (a company is bound to one template and one language in this generator, so a company is the template unit).
Every document is predicted by a model that never saw its company. Other protocols: leave-source-out (generator family), leave-layout-out,
and English-only -> French (language transfer).

No candidate sees the filename, dataset config, declared type, label or any rule-derived zone/label/type: inputs come from Reading text and
Reading boxes only (see common.band_texts / layout_features).
"""
import sys

sys.dont_write_bytecode = True

import hashlib
import json
import os
import platform
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import psutil
import sklearn
from joblib import Parallel, delayed
from sklearn.base import BaseEstimator, TransformerMixin, clone
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.pipeline import FeatureUnion, Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import LinearSVC

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common as C  # noqa: E402

M = C.M
FT = C.FT
SEED = 0
REGISTRY = C.RESULTS / "registry"


# ------------------------------------------------------------------------------------------------------ development pool
VARIANTS = ("masked_title", "shuffled_blocks", "no_header_band", "truncated_40pct", "first_page_only")


def make_fields(reading, index):
    masked = C.mask_titles(reading, index)
    return {**FT.document_fields(reading), "masked": M.reading_text(masked) or ""}, masked["_masked_blocks"]


def variant_reading(reading, name, index):
    if name == "masked_title":
        return C.mask_titles(reading, index)
    if name == "shuffled_blocks":
        return C.shuffle_blocks(reading)
    if name == "no_header_band":
        return C.drop_band(reading, ("top",))
    if name == "truncated_40pct":
        return C.truncate_blocks(reading, 0.4)
    if name == "first_page_only":
        return C.first_page_only(reading)
    raise ValueError(name)


def build_pool(min_docs_per_class=20, variants=True):
    """Development pool with the derived fields every candidate may use (and robustness variants). Returns (docs, info)."""
    import label_matcher  # understanding/ (used ONLY to mask titles in the masked representation)
    index, _ = label_matcher.load_vocabulary(C.ROOT / "config" / "label_vocabulary.json")
    docs, skipped = C.load_cached_docs(("train", "validation"))
    keep = []
    for d in docs:
        if not d["text"] or not d["company"]:
            continue
        r = d["reading"]
        d["fields"], d["n_masked_blocks"] = make_fields(r, index)
        if variants:
            d["variants"] = {v: make_fields(variant_reading(r, v, index), index)[0] for v in VARIANTS}
        keep.append(d)
    counts = {t: sum(1 for d in keep if d["type"] == t) for t in C.TYPES}
    info = {"documents": len(keep), "skipped_without_metadata": skipped, "per_class": counts,
            "classes_below_minimum": [t for t, n in counts.items() if n < min_docs_per_class],
            "companies": len({d["company"] for d in keep}), "sources": sorted({d["source"] for d in keep if d["source"]}),
            "locales": sorted({d["locale"] for d in keep if d["locale"]})}
    info["dataset_version"] = hashlib.sha256("\n".join(sorted(f"{d['key']}:{C.sha(d['text'])[:12]}" for d in keep)).encode()).hexdigest()[:16]
    return keep, info


def company_folds(docs, k=5, seed=SEED):
    """Fold index per document; all documents of a company are in one fold; stratified by class."""
    y = [d["type"] for d in docs]
    g = [d["company"] for d in docs]
    cv = StratifiedGroupKFold(n_splits=k, shuffle=True, random_state=seed)
    folds = np.full(len(docs), -1)
    for i, (_, te) in enumerate(cv.split(np.zeros(len(docs)), y, g)):
        folds[te] = i
    return folds


def folds_fingerprint(docs, folds):
    return hashlib.sha256("\n".join(f"{d['key']}:{f}" for d, f in zip(docs, folds)).encode()).hexdigest()[:16]


# ------------------------------------------------------------------------------------------------------ model building blocks
from features import FieldVec, LayoutVec, char_vec, word_vec  # noqa: E402  (production classes: a saved pipeline must not need research code)


def lr(c):
    return LogisticRegression(C=c, solver="lbfgs", max_iter=3000, class_weight="balanced", random_state=SEED)


def svm(c):
    return LinearSVC(C=c, class_weight="balanced", random_state=SEED, max_iter=20000)


def softmax(z, t=1.0):
    z = np.asarray(z, float) / t
    z = z - z.max(1, keepdims=True)
    e = np.exp(z)
    return e / e.sum(1, keepdims=True)


class Model:
    """A fitted pipeline plus a uniform way to get class scores as probabilities."""
    def __init__(self, pipe):
        self.pipe = pipe

    @property
    def classes_(self):
        return list(self.pipe.classes_)

    def scores(self, X):
        return self.pipe.decision_function(X) if not hasattr(self.pipe, "predict_proba") else None

    def proba(self, X):
        if hasattr(self.pipe, "predict_proba"):
            return self.pipe.predict_proba(X)
        return softmax(self.pipe.decision_function(X))     # LinearSVC: softmax of margins (NOT calibrated; temperature-scaled later)


def pipeline(fields, clf):
    """fields: list of (field, vectorizer[, weight]) ; special 'layout'."""
    parts = []
    for i, f in enumerate(fields):
        if f[0] == "layout":
            parts.append((f"layout{i}", LayoutVec(weight=f[1] if len(f) > 1 else 1.0)))
        else:
            parts.append((f"{f[0]}{i}", FieldVec(field=f[0], vec=f[1], weight=f[2] if len(f) > 2 else 1.0)))
    return Pipeline([("feat", FeatureUnion(parts)), ("clf", clf)])


CANDIDATES = {
    # Model 0: the deployed baseline, specification identical to ml/train (word 1-2gram, min_df 2, C=1, balanced)
    "M0_word_lr_C1":        lambda: pipeline([("full", word_vec())], lr(1.0)),
    # Model 1: improved classical ML
    "M1a_word_lr_C10":      lambda: pipeline([("full", word_vec())], lr(10.0)),
    "M1b_word_lr_C100":     lambda: pipeline([("full", word_vec())], lr(100.0)),
    "M1c_word_uni_lr_C10":  lambda: pipeline([("full", word_vec((1, 1)))], lr(10.0)),
    "M1d_char_lr_C10":      lambda: pipeline([("full", char_vec())], lr(10.0)),
    "M1e_wordchar_lr_C10":  lambda: pipeline([("full", word_vec()), ("full", char_vec())], lr(10.0)),
    "M1f_word_svm_C0.5":    lambda: pipeline([("full", word_vec())], svm(0.5)),
    "M1g_wordchar_svm_C0.5": lambda: pipeline([("full", word_vec()), ("full", char_vec())], svm(0.5)),
    "M1h_bands_word_lr_C10": lambda: pipeline([(b, word_vec((1, 2), 2)) for b in ("top", "upper", "body", "bottom", "later")], lr(10.0)),
    "M1i_bands_plus_full_lr_C10": lambda: pipeline([("full", word_vec())] + [(b, word_vec((1, 2), 2), 0.7) for b in ("top", "upper", "body", "bottom")], lr(10.0)),
    "M1j_bands_layout_lr_C10": lambda: pipeline([("full", word_vec())] + [(b, word_vec((1, 2), 2), 0.7) for b in ("top", "upper", "body", "bottom")]
                                                + [("layout", 0.3)], lr(10.0)),
    # ablations on the text source
    "A1_title_masked_word_lr_C10": lambda: pipeline([("masked", word_vec())], lr(10.0)),
    "A2_top_band_only_lr_C10":    lambda: pipeline([("top", word_vec((1, 2), 1))], lr(10.0)),
    "A3_body_only_lr_C10":        lambda: pipeline([("body", word_vec())], lr(10.0)),
}


# ------------------------------------------------------------------------------------------------------ out-of-fold evaluation
def _fit_predict(name, X_tr, y_tr, X_te, builder=None, variant_X=None):
    t0 = time.time()
    pipe = (builder or CANDIDATES[name])()
    pipe.fit(X_tr, y_tr)
    fit_s = time.time() - t0
    model = Model(pipe)
    extra = {v: model.proba(xs) for v, xs in (variant_X or {}).items()}
    return model.classes_, model.proba(X_te), fit_s, extra


def oof_probabilities(name, docs, folds, builder=None, variants=(), n_jobs=5, train_mask=None):
    """Out-of-fold class probabilities (n_docs x n_classes, columns = C.TYPES order) under a fold assignment.
    `variants`: perturbation names; the model is trained on the ORIGINAL training documents and predicts the perturbed test documents.
    `train_mask`: optional boolean array; only documents with True may be used for training (protocols such as English-only training)."""
    X = [d["fields"] for d in docs]
    y = np.array([d["type"] for d in docs])
    ks = sorted(k for k in set(folds) if k >= 0)      # fold -1 = never a test fold under this protocol
    train_ok = np.ones(len(docs), bool) if train_mask is None else np.asarray(train_mask)

    def job(k):
        tr = np.where((folds != k) & train_ok)[0]
        te = np.where(folds == k)[0]
        vx = {v: [docs[i]["variants"][v] for i in te] for v in variants}
        return _fit_predict(name, [X[i] for i in tr], y[tr], [X[i] for i in te], builder, vx)

    results = Parallel(n_jobs=min(n_jobs, len(ks)))(delayed(job)(k) for k in ks)
    out = np.zeros((len(docs), len(C.TYPES)))
    var_out = {v: np.zeros((len(docs), len(C.TYPES))) for v in variants}
    fit_times = []
    for k, (classes, p, fit_s, extra) in zip(ks, results):
        idx = np.where(folds == k)[0]
        for j, c in enumerate(classes):
            out[idx, C.TYPES.index(c)] = p[:, j]
            for v in variants:
                var_out[v][idx, C.TYPES.index(c)] = extra[v][:, j]
        fit_times.append(fit_s)
    return out, fit_times, var_out


def summarize(probs, docs, label="oof"):
    """Threshold-free summary of out-of-fold probabilities."""
    from sklearn.metrics import precision_recall_fscore_support
    classes = C.TYPES
    y = np.array([d["type"] for d in docs]); yi = np.array([classes.index(t) for t in y])
    pred = np.array(classes)[probs.argmax(1)]
    present = [c for c in classes if (y == c).any()]
    p, r, f, s = precision_recall_fscore_support(y, pred, labels=present, zero_division=0)
    pm = C.probability_metrics(probs, yi, classes)
    pm.pop("reliability_table")
    correct = pred == y
    by = lambda key: {v: {"n": int(sum(1 for d in docs if d[key] == v)),
                          "argmax_accuracy": round(float(np.mean([correct[i] for i, d in enumerate(docs) if d[key] == v])), 4)}
                      for v in sorted({d[key] for d in docs if d[key]})}
    comp = {c: float(np.mean([correct[i] for i, d in enumerate(docs) if d["company"] == c])) for c in sorted({d["company"] for d in docs})}
    return {"documents": len(docs), "argmax_accuracy": round(float(correct.mean()), 4), "macro_f1": round(float(f.mean()), 4),
            "macro_precision": round(float(p.mean()), 4), "macro_recall": round(float(r.mean()), 4),
            "per_class": {c: {"precision": round(float(p[i]), 4), "recall": round(float(r[i]), 4), "f1": round(float(f[i]), 4), "support": int(s[i])}
                          for i, c in enumerate(present)},
            "worst_company_accuracy": {"company": min(comp, key=comp.get), "accuracy": round(min(comp.values()), 4)},
            "companies_below_95pct": sum(1 for v in comp.values() if v < 0.95), "companies": len(comp),
            "by_locale": by("locale"), "by_source": by("source"), "by_layout": by("layout"), **pm,
            "risk_coverage_by_max_probability": C.risk_coverage(probs.max(1), correct),
            "risk_coverage_by_margin": C.risk_coverage(C.margin(probs), correct)}


def company_bootstrap(probs, docs, n=300, seed=SEED):
    """95% interval of argmax accuracy and macro-F1 by resampling COMPANIES (documents of a company are not independent)."""
    from sklearn.metrics import f1_score
    rng = np.random.default_rng(seed)
    comps = sorted({d["company"] for d in docs})
    idx_by = {c: np.array([i for i, d in enumerate(docs) if d["company"] == c]) for c in comps}
    y = np.array([d["type"] for d in docs]); pred = np.array(C.TYPES)[probs.argmax(1)]
    acc, f1 = [], []
    for _ in range(n):
        pick = np.concatenate([idx_by[c] for c in rng.choice(comps, len(comps))])
        acc.append(float((pred[pick] == y[pick]).mean()))
        f1.append(float(f1_score(y[pick], pred[pick], average="macro", zero_division=0)))
    q = lambda a: [round(float(np.percentile(a, 2.5)), 4), round(float(np.percentile(a, 97.5)), 4)]
    return {"argmax_accuracy_95ci": q(acc), "macro_f1_95ci": q(f1), "resamples": n, "unit": "company"}


# ------------------------------------------------------------------------------------------------------ registry
def code_version():
    h = hashlib.sha256()
    for p in (HERE / "framework.py", HERE / "common.py", C.ROOT / "understanding" / "classification" / "ml" / "ml_classifier.py"):
        h.update(p.read_bytes())
    return h.hexdigest()[:16]


def environment():
    return {"python": platform.python_version(), "scikit_learn": sklearn.__version__, "numpy": np.__version__, "cpu_count": os.cpu_count(),
            "ram_gb": round(psutil.virtual_memory().total / 2 ** 30, 1), "gpu": "none (torch CPU build)", "platform": platform.platform()}


def register(exp_id, record):
    REGISTRY.mkdir(parents=True, exist_ok=True)
    record = {"experiment": exp_id, "created": datetime.now(timezone.utc).isoformat(timespec="seconds"), "code_version": code_version(),
              "environment": environment(), "random_seed": SEED, **record}
    (REGISTRY / f"{exp_id}.json").write_text(json.dumps(record, indent=2, ensure_ascii=False), encoding="utf-8")
    return record


def peak_rss_mb():
    mi = psutil.Process().memory_info()
    return round(getattr(mi, "peak_wset", mi.rss) / 2 ** 20, 1)
