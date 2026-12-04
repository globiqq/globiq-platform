"""A uniform interface over the candidate families so that calibration, open-set and selection code can treat them alike.

A learner is built for a fixed development pool `docs`; `fit_predict(train_idx, X_idx_or_fields)` returns probabilities in C.TYPES column order
(columns of classes absent from training stay 0). Learners never see the label of a document they predict.
"""
import sys

sys.dont_write_bytecode = True

import numpy as np
from scipy.sparse import csr_matrix, hstack
from sklearn.linear_model import LogisticRegression

import common as C
import framework as F


def to_columns(classes, proba):
    out = np.zeros((proba.shape[0], len(C.TYPES)))
    for j, c in enumerate(classes):
        out[:, C.TYPES.index(c)] = proba[:, j]
    return out


class PipelineLearner:
    """Any entry of framework.CANDIDATES (TF-IDF families)."""
    def __init__(self, name, docs):
        self.name = name
        self.fields = [d["fields"] for d in docs]
        self.variants = [d.get("variants") for d in docs]     # light copies only: learners are sent to worker processes
        self.y = np.array([d["type"] for d in docs])

    def fit_predict(self, train_idx, test_fields):
        pipe = F.CANDIDATES[self.name]()
        pipe.fit([self.fields[i] for i in train_idx], self.y[train_idx])
        return to_columns(F.Model(pipe).classes_, F.Model(pipe).proba(test_fields))

    def predict_idx(self, train_idx, test_idx, variant=None):
        tf = [self.variants[i][variant] if variant else self.fields[i] for i in test_idx]
        return self.fit_predict(train_idx, tf)

    def fit_full(self):
        pipe = F.CANDIDATES[self.name]()
        pipe.fit(self.fields, self.y)
        self.pipe = pipe
        return self

    def predict_readings(self, readings):
        import features as FT
        return to_columns(F.Model(self.pipe).classes_, F.Model(self.pipe).proba([FT.document_fields(r) for r in readings]))


class EmbedLearner:
    """Frozen encoder embeddings (precomputed for the pool) + Logistic Regression; optional hybrid with word TF-IDF."""
    def __init__(self, enc, c, docs, X, alpha=None):
        self.enc, self.c, self.X, self.alpha = enc, c, X, alpha
        self.texts = [d["fields"]["full"] for d in docs]
        self.y = np.array([d["type"] for d in docs])
        self.name = f"M2_{enc}_lr_C{c:g}" if alpha is None else f"M2h_{enc}_word_lr_C{c:g}_a{alpha:g}"

    def _design(self, vec, idx_or_texts, emb):
        if self.alpha is None:
            return emb
        return hstack([vec.transform(idx_or_texts), csr_matrix(emb * self.alpha)]).tocsr()

    def predict_idx(self, train_idx, test_idx, variant=None):
        assert variant is None, "embedding learners are evaluated on original documents only"
        vec = None
        if self.alpha is not None:
            vec = F.word_vec().fit([self.texts[i] for i in train_idx])
            xtr = hstack([vec.transform([self.texts[i] for i in train_idx]), csr_matrix(self.X[train_idx] * self.alpha)]).tocsr()
            xte = hstack([vec.transform([self.texts[i] for i in test_idx]), csr_matrix(self.X[test_idx] * self.alpha)]).tocsr()
        else:
            xtr, xte = self.X[train_idx], self.X[test_idx]
        m = LogisticRegression(C=self.c, solver="lbfgs", max_iter=3000, class_weight="balanced", random_state=0).fit(xtr, self.y[train_idx])
        return to_columns(list(m.classes_), m.predict_proba(xte))
