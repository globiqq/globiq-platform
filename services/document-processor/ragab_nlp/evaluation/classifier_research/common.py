"""Shared toolkit of the document-classifier research programme (evaluation only; the pipeline never imports this).

* corpus loading from the Reading cache + generator metadata (metadata = grouping and reporting only, never a feature);
* text representations that use ONLY Reading output (page text, blocks, bounding boxes): no file name, dataset config,
  declared type, label or rule-derived document type;
* perturbations for robustness tests;
* metrics: calibration (ECE with documented binning, log loss, Brier), selective risk versus coverage, abstention policies.
"""
import sys

sys.dont_write_bytecode = True

import copy
import hashlib
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]                       # ragab_nlp/
sys.path.insert(0, str(ROOT / "understanding" / "classification" / "ml"))
sys.path.insert(0, str(ROOT / "understanding"))
import dataset_access as DA  # noqa: E402
import ml_classifier as M  # noqa: E402

TYPES = DA.TYPES
RESULTS = ROOT / "evaluation" / "results" / "classifier_research"
HISTORICAL_TEST_RESULT = ROOT / "evaluation" / "results" / "primary_classifier" / "ml_test.json"
MANIFEST = HERE / "corpus_manifest.json"


def source_of(variant):
    return variant.split(".", 1)[1] if variant and "." in variant else None


def load_cached_docs(splits=("train", "validation", "test")):
    """Documents whose Reading result AND metadata are in the temp caches (no network). Returns docs, skipped_without_meta."""
    docs, skipped = [], 0
    for f in sorted(DA.CE.CACHE.glob("*.json")):
        split, cfg, off = f.stem.split("__")
        if split not in splits or cfg not in TYPES:
            continue
        mf = DA.META_CACHE / f.name
        if not mf.exists():
            skipped += 1
            continue
        meta = json.loads(mf.read_text(encoding="utf-8"))
        reading = json.loads(f.read_text(encoding="utf-8"))
        text = M.reading_text(reading)
        docs.append({"key": f.stem, "type": cfg, "split": split, "offset": int(off), "document_id": reading.get("document_id"),
                     "reading": reading, "text": text, "company": meta.get("company"), "template": meta.get("template"),
                     "layout": meta.get("layout"), "theme": meta.get("theme"), "variant": meta.get("variant"),
                     "source": source_of(meta.get("variant")), "locale": meta.get("locale"),
                     "pages": reading.get("page_count")})
    return docs, skipped


def historical_test_ids():
    """The 250 documents evaluated in the owner's test run of 2026-11-24 (already seen: not a fresh test set)."""
    r = json.loads(HISTORICAL_TEST_RESULT.read_text(encoding="utf-8"))
    return {d["document_id"] for d in r["documents"]}


# ----------------------------------------------------------------------------------------------------- representations
# the feature code lives in PRODUCTION (understanding/classification/ml/features.py): training, evaluation and inference share it
import features as FT  # noqa: E402

_pages, block_texts, BANDS, band_texts, layout_features = FT.text_pages, FT.block_texts, FT.BANDS, FT.band_texts, FT.layout_features


# ----------------------------------------------------------------------------------------------------- perturbations
def title_orders(page, index):
    from label_matcher import match_labels
    return {m["block_order"] for m in match_labels(page, index) if m["kind"] == "document_title" and m["match"] == "block_exact"}


def mask_titles(reading, label_index):
    """Remove the blocks the existing title vocabulary recognises as a document title. The vocabulary was written during the
    rule-based work, so a title wording it does not know is NOT masked; `masked_blocks` reports how many blocks were removed."""
    out = copy.deepcopy(reading)
    removed = 0
    for p in out["pages"]:
        if p.get("status") != "text_readable":
            continue
        drop = title_orders(p, label_index)
        removed += len(drop)
        p["blocks"] = [b for b in p["blocks"] if b["order"] not in drop]
        p["text"] = "\n".join(b["text"] for b in p["blocks"] if b.get("type") == "text")
    out["_masked_blocks"] = removed
    return out


def drop_band(reading, names):
    out = copy.deepcopy(reading)
    for p in out["pages"]:
        if p.get("status") != "text_readable" or p["page_number"] != 1:
            continue
        h = float(p.get("height") or 842.0)
        keep = []
        for b in p["blocks"]:
            y = (b["bbox"][1] / h) if b.get("bbox") else 0.5
            band = next((n for n, lo, hi in BANDS if lo <= y < hi), "body")
            if band not in names:
                keep.append(b)
        p["blocks"] = keep
        p["text"] = "\n".join(b["text"] for b in keep if b.get("type") == "text")
    return out


def shuffle_blocks(reading, seed=0):
    out = copy.deepcopy(reading)
    rng = np.random.default_rng(seed)
    for p in out["pages"]:
        if p.get("status") != "text_readable":
            continue
        idx = rng.permutation(len(p["blocks"]))
        p["blocks"] = [p["blocks"][i] for i in idx]
        p["text"] = "\n".join(b["text"] for b in p["blocks"] if b.get("type") == "text")
    return out


def first_page_only(reading):
    out = copy.deepcopy(reading)
    out["pages"] = [p for p in out["pages"] if p["page_number"] == 1]
    return out


def truncate_blocks(reading, fraction=0.4):
    out = copy.deepcopy(reading)
    for p in out["pages"]:
        if p.get("status") != "text_readable":
            continue
        n = max(1, int(len(p["blocks"]) * fraction))
        p["blocks"] = p["blocks"][:n]
        p["text"] = "\n".join(b["text"] for b in p["blocks"] if b.get("type") == "text")
    return out


# ----------------------------------------------------------------------------------------------------- metrics
def ece(confidence, correct, bins=10):
    """Expected Calibration Error with `bins` EQUAL-WIDTH bins on [0, 1]; weighted mean of |accuracy - mean confidence|."""
    confidence, correct = np.asarray(confidence, float), np.asarray(correct, float)
    edges = np.linspace(0.0, 1.0, bins + 1)
    total, err = len(confidence), 0.0
    table = []
    for i in range(bins):
        hi = edges[i + 1] if i < bins - 1 else 1.0001
        m = (confidence >= edges[i]) & (confidence < hi)
        if m.sum():
            gap = abs(correct[m].mean() - confidence[m].mean())
            err += m.sum() / total * gap
            table.append({"bin": f"{edges[i]:.1f}-{edges[i + 1]:.1f}", "n": int(m.sum()), "mean_confidence": round(float(confidence[m].mean()), 4),
                          "accuracy": round(float(correct[m].mean()), 4)})
    return float(err), table


def probability_metrics(probs, y_idx, classes):
    probs = np.asarray(probs, float)
    n = len(y_idx)
    eps = 1e-12
    ll = float(-np.mean(np.log(np.clip(probs[np.arange(n), y_idx], eps, 1))))
    onehot = np.zeros_like(probs); onehot[np.arange(n), y_idx] = 1
    brier = float(np.mean(np.sum((probs - onehot) ** 2, axis=1)))
    conf = probs.max(1); correct = probs.argmax(1) == y_idx
    e, table = ece(conf, correct)
    return {"log_loss": round(ll, 4), "brier": round(brier, 4), "ece_10_equal_width_bins": round(e, 4),
            "accuracy_argmax": round(float(correct.mean()), 4), "mean_top1_confidence": round(float(conf.mean()), 4), "reliability_table": table}


def margin(probs):
    s = np.sort(np.asarray(probs), axis=1)
    return s[:, -1] - s[:, -2]


def risk_coverage(score, correct, points=21):
    """Selective risk (error rate among answered) versus coverage when answering the documents with the highest `score`."""
    score, correct = np.asarray(score, float), np.asarray(correct, bool)
    order = np.argsort(-score)
    out = []
    for q in np.linspace(0.05, 1.0, points):
        k = max(1, int(round(q * len(score))))
        sel = order[:k]
        out.append({"coverage": round(k / len(score), 3), "risk": round(float(1 - correct[sel].mean()), 4)})
    return out


def apply_policy(probs, classes, threshold=None, margin_min=None):
    """Answer = argmax if its probability >= threshold and its margin over the 2nd >= margin_min; otherwise 'unresolved'."""
    probs = np.asarray(probs)
    top = probs.argmax(1)
    ans = np.array([classes[i] for i in top], dtype=object)
    ok = np.ones(len(probs), bool)
    if threshold is not None:
        ok &= probs.max(1) >= threshold
    if margin_min is not None:
        ok &= margin(probs) >= margin_min
    ans[~ok] = "unresolved"
    return ans


def selective_metrics(truth, answer):
    truth, answer = np.asarray(truth, object), np.asarray(answer, object)
    n = len(truth)
    correct = int((truth == answer).sum()); unres = int((answer == "unresolved").sum()); wrong = n - correct - unres
    return {"n": n, "correct": correct, "wrong": wrong, "unresolved": unres, "coverage": round((correct + wrong) / n, 4),
            "accuracy": round(correct / n, 4), "selective_accuracy": round(correct / (correct + wrong), 4) if (correct + wrong) else None,
            "wrong_answer_rate": round(wrong / n, 4)}


def wilson(k, n, z=1.96):
    """95% Wilson interval for a proportion k/n (documents of one company are not independent: treat it as optimistic)."""
    if n == 0:
        return [None, None]
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(float(c - h), 4), round(float(c + h), 4)]


def sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()
