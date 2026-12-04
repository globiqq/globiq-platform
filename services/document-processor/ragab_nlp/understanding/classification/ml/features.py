"""Document features for the ML classifier, computed from Reading output ONLY (page text, text blocks and their boxes).

Training and inference both call `document_fields(reading)`, so preprocessing cannot drift between them (PREPROCESSING_VERSION is stored
in every model bundle and checked on load).

What is available at inference time, and what is not:
  * page text of the text_readable pages, block text and block bounding boxes (points) - from Reading;
  * NOT used: file name, dataset config, declared type, document id, labels, rule-derived zones/labels/title matches, or any resolved
    document type. Geometry bands are plain vertical positions on page 1, so there is no circular dependence on Understanding's own output.

The classes FieldVec / LayoutVec are scikit-learn transformers that live HERE (not in the research code) so that a saved pipeline can be
unpickled by the production path without importing anything from evaluation/.
"""
import sys

sys.dont_write_bytecode = True

import numpy as np
from sklearn.base import BaseEstimator, TransformerMixin, clone
from sklearn.feature_extraction.text import TfidfVectorizer

PREPROCESSING_VERSION = "fields-1"
BANDS = (("top", 0.0, 0.18), ("upper", 0.18, 0.45), ("body", 0.45, 0.85), ("bottom", 0.85, 1.01))
FIELD_NAMES = ("full", "top", "upper", "body", "bottom", "later")


def text_pages(reading):
    return [p for p in reading.get("pages", []) if p.get("status") == "text_readable"]


def block_texts(page):
    return [b for b in page.get("blocks", []) if b.get("type") == "text" and (b.get("text") or "").strip()]


def full_text(reading):
    """Text of all text_readable pages, joined (the representation of the first experiment; None when there is none)."""
    text = "\n".join((p.get("text") or "") for p in text_pages(reading)).strip()
    return text or None


def band_texts(reading):
    """Page-1 text split by vertical position (geometry only) + the text of later pages."""
    out = {"top": [], "upper": [], "body": [], "bottom": [], "later": []}
    for p in text_pages(reading):
        h = float(p.get("height") or 842.0)
        for b in block_texts(p):
            if p["page_number"] != 1:
                out["later"].append(b["text"])
                continue
            y = (b["bbox"][1] / h) if b.get("bbox") else 0.5
            for name, lo, hi in BANDS:
                if lo <= y < hi:
                    out[name].append(b["text"])
                    break
    return {k: "\n".join(v) for k, v in out.items()}


def layout_features(reading):
    """Eight numbers describing page 1: block count, page count, x/y mean and spread, mean block width, characters."""
    pages = text_pages(reading)
    if not pages:
        return [0.0] * 8
    p = pages[0]
    w, h = float(p.get("width") or 595.0), float(p.get("height") or 842.0)
    bl = [b for b in block_texts(p) if b.get("bbox")]
    if not bl:
        return [0.0] * 8
    ys = np.array([b["bbox"][1] / h for b in bl]); xs = np.array([b["bbox"][0] / w for b in bl])
    widths = np.array([(b["bbox"][2] - b["bbox"][0]) / w for b in bl])
    return [float(len(bl)), float(len(pages)), float(xs.mean()), float(xs.std()), float(ys.mean()), float(ys.std()), float(widths.mean()),
            float(sum(len(b["text"]) for b in bl))]


def document_fields(reading):
    """The per-document input of every pipeline: {'full', 'top', 'upper', 'body', 'bottom', 'later', 'layout'}."""
    return {"full": full_text(reading) or "", **band_texts(reading), "layout": layout_features(reading)}


class FieldVec(BaseEstimator, TransformerMixin):
    """Vectorise one text field of the per-document dict (fitted on TRAINING documents only)."""
    def __init__(self, field="full", vec=None, weight=1.0):
        self.field, self.vec, self.weight = field, vec, weight

    def fit(self, X, y=None):
        self.vec_ = clone(self.vec).fit([d[self.field] for d in X])
        return self

    def transform(self, X):
        m = self.vec_.transform([d[self.field] for d in X])
        return m * self.weight if self.weight != 1.0 else m

    def get_feature_names_out(self, input_features=None):
        return self.vec_.get_feature_names_out()


class LayoutVec(BaseEstimator, TransformerMixin):
    def __init__(self, weight=1.0):
        self.weight = weight

    def fit(self, X, y=None):
        from sklearn.preprocessing import StandardScaler
        self.sc_ = StandardScaler().fit(np.array([d["layout"] for d in X]))
        return self

    def transform(self, X):
        from scipy.sparse import csr_matrix
        return csr_matrix(np.clip(self.sc_.transform(np.array([d["layout"] for d in X])), -5, 5) * self.weight)

    def get_feature_names_out(self, input_features=None):
        return np.array([f"layout_{i}" for i in range(8)])


def word_vec(ngram=(1, 2), min_df=2, max_df=1.0):
    return TfidfVectorizer(analyzer="word", ngram_range=ngram, token_pattern=r"(?u)\b[^\W\d_]{2,}\b", lowercase=True, strip_accents="unicode",
                           sublinear_tf=True, min_df=min_df, max_df=max_df, dtype=np.float32)


def char_vec(ngram=(2, 5), min_df=2):
    return TfidfVectorizer(analyzer="char_wb", ngram_range=ngram, lowercase=True, strip_accents="unicode", sublinear_tf=True, min_df=min_df,
                           dtype=np.float32)
