"""Milestone 4 - semantic embeddings (frozen encoder + lightweight classifier) under the same company-grouped protocols.

Encoders (both small, multilingual, permissive licences; CPU only on this machine - torch has no CUDA build):
  paraphrase-multilingual-MiniLM-L12-v2  Apache-2.0, 118M parameters, ~470 MB download, 50+ languages incl. English and French
  multilingual-e5-small                  MIT,        118M parameters, ~470 MB download, 100 languages ("query: " prefix required)

A document is encoded as: mean of the embeddings of ~100-word chunks of the full text, concatenated with the embedding of the first chunk
(head of the page: title and header). Chunking keeps every chunk inside the encoder's input window. Embeddings are computed once per
document (cache on disk) and a Logistic Regression is fitted on top inside each fold - the encoder itself is NOT fine-tuned here.

Resource figures are measured and written to the registry (download size, embedding time per document, memory).

Run (from the project root; downloads the checkpoint on first use):
    python ragab_nlp/evaluation/classifier_research/milestone4_embeddings.py
"""
import sys

sys.dont_write_bytecode = True

import argparse
import json
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common as C  # noqa: E402
import framework as F  # noqa: E402
import milestone3_classical as M3  # noqa: E402
from sklearn.linear_model import LogisticRegression  # noqa: E402
from sklearn.preprocessing import normalize  # noqa: E402

ENCODERS = {"minilm": {"id": "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2", "prefix": "", "license": "apache-2.0"},
            "e5small": {"id": "intfloat/multilingual-e5-small", "prefix": "query: ", "license": "mit"}}
EMB_DIR = C.RESULTS / "embeddings"


def chunks(text, words=100):
    w = text.split()
    return [" ".join(w[i:i + words]) for i in range(0, max(1, len(w)), words)] or [""]


def embed_docs(model, prefix, texts, batch=64):
    allc, owner = [], []
    for i, t in enumerate(texts):
        for c in chunks(t):
            allc.append(prefix + c); owner.append(i)
    emb = model.encode(allc, batch_size=batch, show_progress_bar=False, normalize_embeddings=True, convert_to_numpy=True)
    owner = np.array(owner)
    mean = np.stack([emb[owner == i].mean(0) for i in range(len(texts))])
    head = np.stack([emb[np.where(owner == i)[0][0]] for i in range(len(texts))])
    return np.hstack([normalize(mean), head]).astype(np.float32), len(allc)


def get_embeddings(name, docs, field="full"):
    EMB_DIR.mkdir(parents=True, exist_ok=True)
    f = EMB_DIR / f"{name}__{field}__{C.sha(''.join(d['key'] for d in docs))[:10]}.npz"
    if f.exists():
        z = np.load(f, allow_pickle=True)
        return z["X"], json.loads(str(z["meta"]))
    from sentence_transformers import SentenceTransformer
    spec = ENCODERS[name]
    t0 = time.time()
    model = SentenceTransformer(spec["id"], device="cpu")
    load_s = time.time() - t0
    model.max_seq_length = 256
    t0 = time.time()
    X, n_chunks = embed_docs(model, spec["prefix"], [d["fields"][field] for d in docs])
    emb_s = time.time() - t0
    meta = {"encoder": spec["id"], "license": spec["license"], "load_seconds": round(load_s, 1), "embedding_seconds_total": round(emb_s, 1),
            "embedding_ms_per_document": round(emb_s / len(docs) * 1000, 1), "chunks": n_chunks, "dim": int(X.shape[1]), "max_seq_length": 256,
            "peak_rss_mb": F.peak_rss_mb(), "parameters": sum(p.numel() for p in model.parameters())}
    np.savez_compressed(f, X=X, meta=json.dumps(meta))
    return X, meta


def lr_probs(X, y, folds, train_mask, c):
    out = np.zeros((len(y), len(C.TYPES)))
    for k in sorted(k for k in set(folds) if k >= 0):
        tr = np.where((folds != k) & train_mask)[0]; te = np.where(folds == k)[0]
        m = LogisticRegression(C=c, solver="lbfgs", max_iter=3000, class_weight="balanced", random_state=0).fit(X[tr], y[tr])
        p = m.predict_proba(X[te])
        for j, cl in enumerate(m.classes_):
            out[te, C.TYPES.index(cl)] = p[:, j]
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--encoders", default="minilm,e5small")
    ap.add_argument("--c-values", default="1,10,100")
    ap.add_argument("--tag", default="m4")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    docs, info = F.build_pool(variants=False)
    assign = M3.protocol_assignments(docs)
    y = np.array([d["type"] for d in docs])
    rows = []
    for enc in args.encoders.split(","):
        X, meta = get_embeddings(enc, docs)
        for c in [float(v) for v in args.c_values.split(",")]:
            name = f"M2_{enc}_lr_C{c:g}"
            rec = {"candidate": name, "dataset_version": info["dataset_version"], "encoder": meta, "protocols": {}}
            for proto in ("company", "source", "layout", "lang"):
                folds, _, train_mask = assign[proto]
                p = lr_probs(X, y, folds, train_mask, c)
                test_mask = np.array([d["locale"] == "fr" for d in docs]) if proto == "lang" else np.ones(len(docs), bool)
                res = M3.evaluate_scope(p, docs, test_mask, M3.eligible_mask(docs, folds, train_mask))
                if proto == "company":
                    res["bootstrap"] = F.company_bootstrap(p, docs)
                    np.savez_compressed(M3.OOF_DIR / f"{name}.npz", probs=p, keys=np.array([d["key"] for d in docs]))
                rec["protocols"][proto] = res
            t0 = time.time(); m = LogisticRegression(C=c, solver="lbfgs", max_iter=3000, class_weight="balanced").fit(X, y)
            rec["final_model"] = {"classifier_fit_seconds": round(time.time() - t0, 2), "inference_ms_per_document": round(meta["embedding_ms_per_document"] + 0.1, 1),
                                  "note": "latency is dominated by the encoder on CPU"}
            F.register(f"{args.tag}__{name}", rec)
            r = rec["protocols"]
            row = {"candidate": name, **{p: r[p]["argmax_accuracy"] for p in r}, "macro_f1": r["company"]["macro_f1"], "log_loss": r["company"]["log_loss"],
                   "ece": r["company"]["ece_10_equal_width_bins"], "ms/doc": rec["final_model"]["inference_ms_per_document"]}
            rows.append(row); print(json.dumps(row), flush=True)
    (C.RESULTS / f"{args.tag}_summary.json").write_text(json.dumps(rows, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
