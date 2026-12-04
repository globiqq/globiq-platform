"""Dataset access and split-leakage audit shared by train_primary.py and evaluation/evaluate_classifier.py.

What this adds to the existing helpers (evaluation/classification_eval.py fetches and caches Reading results):
  * deterministic sampling of rows per class and split (same rule as the earlier scripts);
  * row METADATA (company, layout, theme, variant, locale) read through the same datasets-server API. The
    metadata is used ONLY to build CV groups and to audit splits. It is never a feature of any classifier;
  * an audit of an evaluation set against a reference set: shared companies, shared templates, identical text
    (raw and with digits masked) and near-duplicates (TF-IDF cosine).

Everything here is for training/evaluation scripts. The Understanding pipeline never imports this module.
(It reuses the fetch/cache helpers of evaluation/classification_eval.py: the project has one data-access path.)
"""
import sys

sys.dont_write_bytecode = True

import hashlib
import json
import re
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]        # ragab_nlp/
sys.path.insert(0, str(HERE))
for _sub in ("evaluation", "intake", "reading", "understanding"):
    sys.path.insert(0, str(ROOT / _sub))
import classification_eval as CE  # noqa: E402  (fetch/cache helpers and the class list only)
import intake_stage  # noqa: E402
import ml_classifier as M  # noqa: E402

TYPES = CE.TYPES
SPLITS = ("train", "validation", "test")
META_CACHE = Path(tempfile.gettempdir()) / "ragab_nlp_primary_meta"
META_FIELDS = ("company", "layout", "theme", "variant", "locale")


def pick_offsets(total, per_type, shift=0):
    """Evenly spaced row offsets (same rule as classification_eval and the first experiment)."""
    n = min(per_type, total)
    return sorted({min(int(i * total / n) + shift, total - 1) for i in range(n)})


def fetch_metadata(config, split, offset, offline=False):
    """Generator metadata of one row, cached. None if it cannot be obtained (never invented)."""
    cache_file = META_CACHE / f"{split}__{config}__{offset}.json"
    if cache_file.exists():
        return json.loads(cache_file.read_text(encoding="utf-8"))
    if offline:
        return None
    try:
        row, _ = intake_stage.fetch_row(config, split, offset)
    except intake_stage.IntakeError:
        return None
    meta = {k: row.get(k) for k in META_FIELDS}
    meta["template"] = "|".join(str(row.get(k)) for k in ("layout", "theme", "variant"))
    META_CACHE.mkdir(parents=True, exist_ok=True)
    cache_file.write_text(json.dumps(meta, ensure_ascii=False), encoding="utf-8")
    return meta


def collect_documents(split, per_type, shift=0, pause=2.0, offline=False, with_meta=True, types=None):
    """Documents of one split: [{type, split, offset, document_id, reading, text, company, template, locale}], failures.

    The label `type` is the dataset config the row was fetched from (generator label). It is the answer key / training
    target and is never given to a classifier as input. Documents that cannot be obtained are listed, not dropped
    silently. A document without readable text is kept with text=None (the caller decides)."""
    docs, failures = [], []
    for label in (types or TYPES):
        if offline:
            offsets = sorted(int(f.stem.rsplit("__", 1)[1]) for f in CE.CACHE.glob(f"{split}__{label}__*.json"))
        else:
            total = CE.total_rows(label, split)
            if not total:
                failures.append({"type": label, "offset": None, "reason": "could not get the row count"})
                continue
            offsets = pick_offsets(total, per_type, shift)
        for offset in offsets:
            reading, intake = CE.fetch_and_read(label, split, offset, pause)
            if reading is None:
                failures.append({"type": label, "offset": offset, "reason": f"intake {intake['failure']['code']}"})
                continue
            meta = (fetch_metadata(label, split, offset, offline) if with_meta else None) or {}
            docs.append({"type": label, "split": split, "offset": offset, "document_id": reading.get("document_id"),
                         "reading": reading, "text": M.reading_text(reading), "company": meta.get("company"),
                         "template": meta.get("template"), "locale": meta.get("locale")})
        print(f"  {split:<10} {label:<24} {sum(1 for d in docs if d['type'] == label):>3} documents", flush=True)
    return docs, failures


def normalised(text):
    return re.sub(r"\s+", " ", re.sub(r"\d", "0", text.lower())).strip()


def _sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def audit_against_reference(reference_docs, eval_docs, vectorizer=None):
    """Compare an evaluation/validation set with a reference (training) set.

    Returns (summary, flags) where flags[document_id] says, per evaluation document, whether its company or template
    occurs in the reference set, whether its text is identical (raw / digits masked) and its nearest cosine similarity.
    Documents without metadata are counted as `metadata_unknown`: the audit cannot vouch for them."""
    ref_companies = {d["company"] for d in reference_docs if d.get("company")}
    ref_templates = {d["template"] for d in reference_docs if d.get("template")}
    texts = [d for d in reference_docs if d.get("text")]
    raw = {_sha(d["text"]) for d in texts}
    masked = {_sha(normalised(d["text"])) for d in texts}
    sims = {}
    ev_with_text = [d for d in eval_docs if d.get("text")]
    if vectorizer is not None and texts and ev_with_text:
        from sklearn.metrics.pairwise import cosine_similarity
        sim = cosine_similarity(vectorizer.transform([d["text"] for d in ev_with_text]),
                                vectorizer.transform([d["text"] for d in texts]))
        sims = {d["document_id"]: float(sim[i].max()) for i, d in enumerate(ev_with_text)}
    flags = {}
    for d in eval_docs:
        flags[d["document_id"]] = {
            "metadata_unknown": not d.get("company"),
            "shared_company": bool(d.get("company")) and d["company"] in ref_companies,
            "shared_template": bool(d.get("template")) and d["template"] in ref_templates,
            "identical_text": bool(d.get("text")) and _sha(d["text"]) in raw,
            "identical_text_digits_masked": bool(d.get("text")) and _sha(normalised(d["text"])) in masked,
            "nearest_cosine": round(sims[d["document_id"]], 4) if d["document_id"] in sims else None}
    values = [f["nearest_cosine"] for f in flags.values() if f["nearest_cosine"] is not None]
    summary = {
        "reference_documents": len(reference_docs), "evaluation_documents": len(eval_docs),
        "reference_companies": len(ref_companies), "evaluation_companies": len({d["company"] for d in eval_docs if d.get("company")}),
        "evaluation_documents_with_unknown_metadata": sum(1 for f in flags.values() if f["metadata_unknown"]),
        "evaluation_documents_sharing_a_company_with_reference": sum(1 for f in flags.values() if f["shared_company"]),
        "evaluation_documents_sharing_a_template_with_reference": sum(1 for f in flags.values() if f["shared_template"]),
        "identical_text_in_reference": sum(1 for f in flags.values() if f["identical_text"]),
        "identical_text_digits_masked_in_reference": sum(1 for f in flags.values() if f["identical_text_digits_masked"]),
        "nearest_reference_cosine": ({"median": round(sorted(values)[len(values) // 2], 3), "max": round(max(values), 3),
                                      "share_ge_0.90": round(sum(v >= 0.90 for v in values) / len(values), 3),
                                      "share_ge_0.95": round(sum(v >= 0.95 for v in values) / len(values), 3),
                                      "share_ge_0.98": round(sum(v >= 0.98 for v in values) / len(values), 3)}
                                     if values else None),
        "note": "cosine similarity uses a TF-IDF vectorizer fitted on TRAINING text only; it is an analysis, not a model input"}
    return summary, flags
