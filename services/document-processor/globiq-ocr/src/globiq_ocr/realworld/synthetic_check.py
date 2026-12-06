"""Evaluator self-check on SYNTHETIC documents. Not real-world evidence.

No real documents with ground truth are available yet. This module checks the real-document tooling itself by
converting generated documents (eval/ocr: damaged page images plus generator truth) into the real-document format:

    page images  -> one lossless multi-page TIFF per document, registered as an "original" (pixels unchanged)
    truth items  -> annotated lines (text + box in page pixels)
    truth fields -> annotated fields: visible (exact text, line, box), unreadable (covered by a stamp or cut off by
                    a crop: a person could not read it), not_present

The dataset is marked `source: synthetic`, every annotation says it came from the generator (not a person), and
every report of it carries a SYNTHETIC banner. The check then compares the real-document evaluator's per-value
results with the synthetic evaluator's on the same OCR responses: both should read the same text at the same place;
review decisions may differ only where the two evaluators are given different hints (the synthetic one knows the
document's number convention from the generator; the real one infers the decimal separator from the OCR text).
"""
from __future__ import annotations

import datetime as _dt
import json
import shutil
import tempfile
from pathlib import Path

from PIL import Image

from ..evaluation.fields import _ws, field_refs_for_document
from ..evaluation.metrics import _row_order
from . import dataset as ds
from .ground_truth import GT_VERSION

# damage condition of the generator -> quality tags an annotator would give the page
COND_TAGS = {"clean": ["clean_scan"], "blur": ["blurry"], "low_res": ["low_res_scan"], "skew": ["skewed"],
             "rot90": ["rotated"], "rot180": ["rotated"], "noise_jpeg": ["noise"],
             "shadow_low_contrast": ["shadow", "low_contrast"], "stamp": ["stamp"], "crop_edge": ["cropped"],
             "photo": ["photo"]}
ANNOTATOR = "synthetic generator (not a person)"
NOTE = ("SYNTHETIC: converted from generator truth to check the evaluation tooling; not a real document and not "
        "real-world evidence.")


def _clip(b, w, h):
    x0, y0, x1, y1 = max(0.0, b[0]), max(0.0, b[1]), min(float(w), b[2]), min(float(h), b[3])
    return [round(x0, 1), round(y0, 1), round(x1, 1), round(y1, 1)] if x0 < x1 and y0 < y1 else None


def gt_from_synthetic(truth: dict, base: dict, doc: dict) -> tuple[dict, int]:
    """Ground truth (globiq_gt/1.0) for a converted document; also the number of fields that could not be mapped."""
    pages, line_ok = [], {}
    for p in doc["pages"]:
        items = ((truth.get("pages") or {}).get(str(p["page"])) or {}).get("items") or []
        lines = []
        for k in _row_order(items):  # reading order of the upright page, as an annotator lists lines
            it = items[k]
            box = _clip(it["box_px"], p["width"], p["height"])
            if box is None:  # entirely outside the page
                continue
            if it.get("occluded") or it.get("cut"):  # a person cannot read it (stamp, crop)
                lines.append({"id": f"l{k}", "status": "unreadable", "bbox": box})
            else:
                lines.append({"id": f"l{k}", "text": it["text"], "bbox": box})
            line_ok[(p["page"], k)] = lines[-1]
        pages.append({"page": p["page"], "quality": list(doc.get("quality", [])), "lines": lines})
    refs, unmapped = field_refs_for_document(base)
    fields, n = [], 0
    for page, rs in sorted(refs.items()):
        for r in rs:
            name, _, row = r["name"].partition("#")
            ln = line_ok.get((page, r["item_index"]))
            n += 1
            f = {"id": f"f{n}", "page": page, "name": name, "status": "visible", "text": r["value"]}
            if row:
                f.update(row=int(row), table="items")
            if ln is None or ln.get("status") == "unreadable":
                f.update(status="unreadable", text=None)
                if ln is not None:
                    f.update(bbox=ln["bbox"], line_id=ln["id"])
            else:
                if r["value"] not in ln["text"]:
                    ln["text"] = _ws(ln["text"])  # the mapping matched after collapsing whitespace
                f.update(bbox=ln["bbox"], line_id=ln["id"])
            fields.append(f)
    for name, v in base.get("fields", {}).items():
        if v.get("state") == "not_present":
            n += 1
            fields.append({"id": f"f{n}", "page": None, "name": name.partition("#")[0], "status": "not_present",
                           "text": None})
    raw = {"schema_version": GT_VERSION, "doc_id": doc["doc_id"], "doc_type": doc["doc_type"],
           "language": doc["language"],
           "annotation": {"status": "verified", "annotator": ANNOTATOR, "verified_by": ANNOTATOR,
                          "verified_on": _dt.date.today().isoformat(), "notes": NOTE},
           "pages": pages, "fields": fields}
    return raw, unmapped


def convert(src: Path, dest: Path, *, split: str = "dev", select=None, version: str = "0.1",
            dest_split: str | None = None) -> list[dict]:
    """Convert the regular (non-special) documents of one synthetic split; `select(item) -> bool` narrows them.
    Synthetic held-out documents go to the real-document held-out split unless `dest_split` says otherwise."""
    dest_split = dest_split or ("heldout" if split.startswith("holdout") else "dev")
    src, dest = Path(src), Path(dest)
    items = [m for m in json.loads((src / "manifest.json").read_text(encoding="utf-8"))
             if m["split"] == split and not m.get("special") and (select is None or select(m))]
    ds.init_dataset(dest, f"SYNTHETIC-{src.name}-{split}", version, source="synthetic")
    mapping = []
    with tempfile.TemporaryDirectory() as tmp:
        for m in items:
            sid = m["document_id"]
            req = json.loads((src / "outgoing" / sid / "request.json").read_text(encoding="utf-8"))
            pages = sorted(req["pages"], key=lambda p: p["page_number"])
            if [p["page_number"] for p in pages] != list(range(1, len(pages) + 1)):
                continue  # page numbering must start at 1 to keep page numbers identical
            dpis = {p["image"]["dpi"] for p in pages}
            frames = [Image.open(src / "outgoing" / p["image_file"]) for p in pages]
            tif = Path(tmp) / f"{sid}.tif"
            frames[0].save(tif, save_all=True, append_images=frames[1:], compression="tiff_lzw",
                           dpi=(max(dpis), max(dpis)))
            for f in frames:
                f.close()
            doc = ds.add_document(dest, tif, doc_type=m["doc_type"], split=dest_split, language="en",
                                  quality=COND_TAGS.get(m["condition"], []), doc_id=f"syn_{sid[2:]}",
                                  dpi=max(dpis), note=f"SYNTHETIC {sid} ({m['condition']})")
            mapping.append({"doc_id": doc["doc_id"], "synthetic_id": sid, "condition": m["condition"]})
    (dest / "synthetic_mapping.json").write_text(json.dumps(mapping, indent=1), encoding="utf-8")
    write_ground_truth(src, dest, mapping)
    return mapping


def write_ground_truth(src: Path, dest: Path, mapping: list[dict]) -> None:
    """(Re)write the converted annotations of every mapped document from the generator truth."""
    src, dest = Path(src), Path(dest)
    items = {m["document_id"]: m for m in json.loads((src / "manifest.json").read_text(encoding="utf-8"))}
    docs = {d["doc_id"]: d for d in ds.load_dataset(dest, verify=False)["documents"]}
    for mp in mapping:
        m, doc = items[mp["synthetic_id"]], docs[mp["doc_id"]]
        truth = json.loads((src / "truth" / f"{m['document_id']}.json").read_text(encoding="utf-8"))
        base = json.loads((src / "_base" / f"{m['doc_type']}_f{m['family']}_s{m['seed']}.truth.json")
                          .read_text(encoding="utf-8"))
        raw, _ = gt_from_synthetic(truth, base, doc)
        (dest / "ground_truth" / f"{doc['doc_id']}.json").write_text(json.dumps(raw, indent=1), encoding="utf-8")


def import_responses(src: Path, dest: Path, run_id: str, mapping: list[dict]) -> int:
    """Copy the saved synthetic OCR responses as the predictions of a pseudo-run, so the real-document evaluator can
    score exactly the responses the synthetic evaluator scored (no second OCR run). Returns the number copied."""
    run = Path(dest) / "runs" / run_id
    if run.exists():
        raise ValueError(f"{run} exists")
    n = 0
    for m in mapping:
        r = Path(src) / "incoming" / m["synthetic_id"] / "response.json"
        if r.exists():
            (run / "predictions" / m["doc_id"]).mkdir(parents=True)
            shutil.copyfile(r, run / "predictions" / m["doc_id"] / "response.json")
            n += 1
    (run / "IMPORTED.md").write_text(f"Predictions imported from {Path(src).name}/incoming (saved synthetic OCR "
                                     f"responses). Not an evaluation run.\n", encoding="utf-8")
    return n


def synthetic_values(src: Path, synthetic_ids) -> dict[tuple, dict]:
    """(synthetic id, page, field name) -> the synthetic evaluator's review inputs and decisions for that value."""
    from ..evaluation import review_eval as rv
    from ..evaluation.run import _field_refs, score_response
    src, want = Path(src), set(synthetic_ids)
    old, rv.RECORD_INPUTS = rv.RECORD_INPUTS, True
    out = {}
    try:
        for m in json.loads((src / "manifest.json").read_text(encoding="utf-8")):
            if m["document_id"] not in want:
                continue
            sid = m["document_id"]
            resp = json.loads((src / "incoming" / sid / "response.json").read_text(encoding="utf-8"))
            req = json.loads((src / "outgoing" / sid / "request.json").read_text(encoding="utf-8"))
            truth = json.loads((src / "truth" / f"{sid}.json").read_text(encoding="utf-8"))
            for rp, page in zip(resp["pages"], score_response(resp, req, truth, _field_refs(src, m)[0])[1]):
                for x in (page.get("fields") or {}).get("review_inputs", []):
                    out[(sid, rp["page_number"], x["name"])] = x
    finally:
        rv.RECORD_INPUTS = old
    return out


def agreement(evaluation: dict, mapping: list[dict], synth: dict[tuple, dict]) -> dict:
    """Per-value agreement between the real-document evaluator and the synthetic evaluator on the same responses."""
    sid = {m["doc_id"]: m for m in mapping}
    rw = {}
    for d in evaluation["documents"]:
        if d.get("skipped") or d["doc_id"] not in sid:
            continue
        for v in d["values"]:
            if v["status"] == "visible":
                rw[(sid[d["doc_id"]]["synthetic_id"], v["page"], v["key"])] = (d["doc_id"], v)
    a = {"compared": 0, "same_reading": 0, "same_correctness": 0, "same_decision": 0, "disagreements": [],
         "only_realworld": sum(1 for k, (_, v) in rw.items() if k not in synth and v.get("critical")),
         "only_synthetic": sum(1 for k in synth if k not in rw)}
    cond = {m["synthetic_id"]: m["condition"] for m in mapping}
    for k, (doc_id, v) in sorted(rw.items()):
        s = synth.get(k)
        if s is None:
            continue
        a["compared"] += 1
        sd = s["decision"]["convention"].split("+")[0]
        same_read = v["got"] == s["got"]
        same_dec = v["decision"] == sd
        a["same_reading"] += same_read
        a["same_correctness"] += bool(v["correct"]) == (not s["wrong"] and s["got"] is not None)
        a["same_decision"] += same_dec
        if not (same_read and same_dec):
            a["disagreements"].append({"doc_id": doc_id, "synthetic_id": k[0], "condition": cond.get(k[0]),
                                       "page": k[1], "key": k[2], "gt": v["gt"], "got_realworld": v["got"],
                                       "got_synthetic": s["got"], "decision_realworld": v["decision"],
                                       "decision_synthetic": sd, "reasons_realworld": v.get("reasons", [])})
    return a


def ocr_identity(dest: Path, run_id: str, src: Path, mapping: list[dict]) -> dict:
    """Did a fresh OCR run on the converted images return what the synthetic run returned? (text, box, confidence,
    flags of every block; page flags)"""
    docs = same_docs = blocks = same_blocks = 0
    for m in mapping:
        p = Path(dest) / "runs" / run_id / "predictions" / m["doc_id"] / "response.json"
        q = Path(src) / "incoming" / m["synthetic_id"] / "response.json"
        if not (p.exists() and q.exists()):
            continue
        a, b = json.loads(p.read_text()), json.loads(q.read_text())
        docs += 1
        key = lambda bl: (bl["text"], tuple(bl["bbox"]), bl.get("confidence"), tuple(bl.get("quality_flags", [])))
        doc_same = len(a["pages"]) == len(b["pages"])
        for pa, pb in zip(a["pages"], b["pages"]):
            ka, kb = [key(x) for x in pa.get("blocks", [])], [key(x) for x in pb.get("blocks", [])]
            blocks += len(kb)
            same_blocks += sum(1 for x, y in zip(ka, kb) if x == y)
            doc_same &= ka == kb and pa.get("quality_flags") == pb.get("quality_flags")
        same_docs += doc_same
    return {"documents": docs, "identical_documents": same_docs, "blocks": blocks, "identical_blocks": same_blocks}


def synthetic_text(src: Path, synthetic_ids) -> dict:
    """Text and box metrics of the synthetic evaluator on the same documents and responses."""
    from ..evaluation.metrics import summarize
    from ..evaluation.run import score_response
    src, want, pages = Path(src), set(synthetic_ids), []
    for m in json.loads((src / "manifest.json").read_text(encoding="utf-8")):
        if m["document_id"] in want:
            sid = m["document_id"]
            resp = json.loads((src / "incoming" / sid / "response.json").read_text(encoding="utf-8"))
            req = json.loads((src / "outgoing" / sid / "request.json").read_text(encoding="utf-8"))
            truth = json.loads((src / "truth" / f"{sid}.json").read_text(encoding="utf-8"))
            pages += score_response(resp, req, truth, None)[1]
    s = summarize([p for p in pages if p.get("annotated")])
    det = s.get("detection") or {}
    return {"pages": s["pages"], "cer": s["line_cer"],
            "wer_normalized": ((s.get("text") or {}).get("order_words_normalized") or {}).get("rate"),
            "exact_lines": s["block_exact"], "box_precision": (det.get("precision") or {}).get("rate"),
            "box_recall": (det.get("recall") or {}).get("rate"), "box_f1": det.get("f1"),
            "reading_order": (s.get("reading_order") or {}).get("rate")}


def selfcheck_markdown(a: dict, text_rw: dict, text_syn: dict, label: str, identity: dict | None = None) -> str:
    pct = lambda n, of: f"{100 * n / of:.2f}% ({n:,}/{of:,})" if of else "n/a"
    r = lambda x: "n/a" if x is None else (f"{100 * x:.2f}%" if isinstance(x, float) and x <= 1 else str(x))
    L = [f"### {label}", "", "> SYNTHETIC documents in the real-document format: a check of the evaluation tooling, "
         "not real-world evidence.", ""]
    if identity:
        L += [f"- Fresh OCR on the converted images vs the saved synthetic responses: "
              f"{identity['identical_documents']}/{identity['documents']} documents identical, "
              f"{identity['identical_blocks']:,}/{identity['blocks']:,} blocks identical (text, box, confidence, flags)."]
    L += [f"- Visible values compared: {a['compared']:,} (values only one evaluator scores: real-document "
          f"{a['only_realworld']}, synthetic {a['only_synthetic']})",
          f"- Same OCR reading at the value's place: {pct(a['same_reading'], a['compared'])}",
          f"- Same correct / wrong verdict: {pct(a['same_correctness'], a['compared'])}",
          f"- Same review decision: {pct(a['same_decision'], a['compared'])}", "",
          "| Text metric | real-document evaluator | synthetic evaluator |", "|---|---:|---:|"]
    for k, name in (("pages", "pages"), ("cer", "CER"), ("wer_normalized", "WER (normalized)"),
                    ("exact_lines", "exact lines"), ("box_precision", "box precision"), ("box_recall", "box recall"),
                    ("box_f1", "box F1"), ("reading_order", "reading order")):
        rw = text_rw.get(k)
        rw = rw.get("rate") if isinstance(rw, dict) else rw
        L.append(f"| {name} | {r(rw)} | {r(text_syn.get(k))} |")
    if a["disagreements"]:
        L += ["", "Values where the evaluators differ:", "",
              "| doc | condition | value | printed | OCR (real-doc) | OCR (synthetic) | decision (real-doc) | "
              "decision (synthetic) |", "|---|---|---|---|---|---|---|---|"]
        L += [f"| `{d['doc_id']}` | {d['condition']} | {d['key']} | `{d['gt']}` | `{d['got_realworld']}` | "
              f"`{d['got_synthetic']}` | {d['decision_realworld']} | {d['decision_synthetic']} |"
              for d in a["disagreements"][:40]]
    return "\n".join(L) + "\n"


def run_selfcheck(src: Path, dest: Path, *, split: str = "dev", select=None, run_id: str = "synthetic-responses") -> dict:
    """Convert, import the saved synthetic responses, score them with the real-document evaluator and compare with the
    synthetic evaluator. Writes selfcheck.md and selfcheck.json into `dest`."""
    from .evaluate import evaluate
    src, dest = Path(src), Path(dest)
    mp = convert(src, dest, split=split, select=select)
    import_responses(src, dest, "import-synthetic", mp)
    dest_split = "heldout" if split.startswith("holdout") else "dev"
    ev = evaluate(dest, dest_split, run_id, reuse_predictions="import-synthetic")
    ids = [m["synthetic_id"] for m in mp]
    a = agreement(ev, mp, synthetic_values(src, ids))
    t_syn = synthetic_text(src, ids)
    label = f"{src.name} / {split}: {len(mp)} documents"
    (dest / "selfcheck.md").write_text(selfcheck_markdown(a, ev["summary"]["text"] or {}, t_syn, label),
                                       encoding="utf-8")
    out = {"label": label, "documents": len(mp), "agreement": a, "text_realworld": ev["summary"]["text"],
           "text_synthetic": t_syn, "run_id": run_id}
    (dest / "selfcheck.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    return out
