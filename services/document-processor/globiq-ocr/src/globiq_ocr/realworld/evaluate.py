"""Evaluation runs on real documents: OCR with the unchanged pipeline, then scoring against verified annotations.

Per page: text metrics (CER, WER, exact lines, boxes, reading order) when the page has line annotations.
Per annotated field: the OCR reading at the field's box, whether it is exactly right, and the review decision that
field_validation.review() gives it with what an NLP step could know from the page (the column's other readings, the
field's unit, line arithmetic, the number convention seen in the OCR text). Ground truth is never passed to review.
"""
from __future__ import annotations

import datetime as _dt
import hashlib
import json
import platform
import subprocess
import sys
import time
from dataclasses import asdict
from pathlib import Path

import numpy as np

from ..config import Limits, Thresholds
from ..evaluation.fields import _ws, align, score_field_value
from ..evaluation.metrics import edit_distance, score_page
from ..evaluation.review_eval import FIELD_UNIT, KEYS, decision_rates, rate
from ..field_validation import review, validate
from ..field_validation.consistency import line_item_checks, total_check
from ..text_signals import page_convention
from .dataset import documents, load_dataset, manifest_hash
from .ground_truth import GTDocument, parse_gt

SEED = 20261128
BOOTSTRAP = 1000
CONVENTION_SEPARATOR = {"US": ".", "EU": ","}


# --- OCR -------------------------------------------------------------------------------------------------------------

def request_for(doc: dict, language_hint: bool = False) -> dict:
    """Handoff-0.1 request for a registered document. The id is opaque (derived from the checksum), as required.

    No language hint by default: production requests carry none, so OCR runs with its default languages. The
    annotated language is metadata for the breakdowns; `language_hint=True` sends it (an experiment, recorded)."""
    req = {"schema_version": "ocr_request/0.1",
           "document_id": "d_" + hashlib.sha256(doc["sha256"].encode()).hexdigest()[:12],
           "pages": [{"page_number": p["page"], "image_file": p["image"], "rotation_applied_deg": 0,
                      "image": {"format": "png", "width": p["width"], "height": p["height"], "dpi": p["dpi"]}}
                     for p in doc["pages"]]}
    if language_hint:
        req["languages"] = [doc.get("language") or "en"]
    return req


def run_ocr(root: Path, doc: dict, out_dir: Path, th: Thresholds, limits: Limits, language_hint: bool = False) -> dict:
    from ..handoff import process_request
    out_dir.mkdir(parents=True, exist_ok=True)
    req = request_for(doc, language_hint)
    (out_dir / "request.json").write_text(json.dumps(req, indent=1), encoding="utf-8")
    trace: dict = {}
    t0 = time.perf_counter()
    try:
        resp = process_request(req, Path(root), limits=limits, th=th, trace=trace)
    except ValueError as e:  # an invalid request is a tooling problem: reported, never hidden
        return {"error": f"request rejected: {e}"}
    secs = time.perf_counter() - t0
    (out_dir / "response.json").write_text(json.dumps(resp, indent=1, ensure_ascii=False), encoding="utf-8")
    (out_dir / "ocr_trace.json").write_text(json.dumps(trace, indent=1), encoding="utf-8")
    return {"response": resp, "trace": trace, "seconds": secs}


# --- locating a field in the OCR output -------------------------------------------------------------------------------

def _area(b) -> float:
    return max(0.0, b[2] - b[0]) * max(0.0, b[3] - b[1])


def _inter(a, b) -> float:
    return _area((max(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), min(a[3], b[3])))


def _owner(box, blocks) -> int | None:
    """Block sharing the most area with the annotated box, if it holds the box's centre or at least 30% of it.
    Hand-drawn boxes are often looser than the printed text, so a strict containment rule would lose values."""
    cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
    best, best_a = None, 0.0
    for j, b in enumerate(blocks):
        bb = b.get("bbox")
        if not bb:
            continue
        a = _inter(box, bb)
        centre = bb[0] <= cx <= bb[2] and bb[1] <= cy <= bb[3]
        if a > best_a and (centre or a >= 0.3 * (_area(box) or 1.0)):
            best, best_a = j, a
    return best


_NUM_TOKEN = __import__("re").compile(r"\d[\d.,]*\d")


def infer_separator(texts) -> str | None:
    """Decimal separator from the OCR text: the page convention when text_signals finds one, else the separator under
    which every number readable in only one convention agrees ('69,080.40' votes '.', '1.234,50' votes ',')."""
    sep = CONVENTION_SEPARATOR.get(page_convention(texts))
    if sep:
        return sep
    from ..field_validation.checks import VALID as _V
    from ..field_validation.numbers import validate_number
    votes = set()
    for t in texts:
        for tok in _NUM_TOKEN.findall(t):
            us = validate_number("amount", tok, decimal_separator=".").status == _V
            eu = validate_number("amount", tok, decimal_separator=",").status == _V
            if us != eu:
                votes.add("." if us else ",")
    return votes.pop() if len(votes) == 1 else None


def _nearest_substring(value: str, block: dict, box) -> str:
    """Run of whole tokens of the block closest to the annotated value, preferring tokens under the value's box
    (positions estimated proportionally along the block). A correct reading is always found when it is there."""
    text = block["text"]
    toks = [(m.start(), m.end()) for m in __import__("re").finditer(r"\S+", text)]
    if not toks:
        return text
    x0, x1 = block["bbox"][0], block["bbox"][2]
    per_char = (x1 - x0) / max(1, len(text))
    span = max(1, len(value.split()))
    cands = []
    for i in range(len(toks)):
        for j in range(i, min(len(toks), i + span + 2)):
            cs, ce = toks[i][0], toks[j][1]
            cx0, cx1 = x0 + cs * per_char, x0 + ce * per_char
            ov = max(0.0, min(cx1, box[2]) - max(cx0, box[0])) / max(1.0, box[2] - box[0])
            cands.append((ov > 0, edit_distance(value, text[cs:ce]), -ov, cs, text[cs:ce]))
    has_overlap = any(c[0] for c in cands)
    pool = [c for c in cands if c[0]] if has_overlap else cands
    return min(pool, key=lambda c: (c[1], c[2], c[3]))[4]


def _visible(ln: dict) -> bool:
    return ln.get("status", "visible") == "visible"


def _items(lines: list) -> list[dict]:
    """score_page items from annotated lines.

    Reading order is the order of the lines in the annotation: annotators list lines as a reader reads the upright
    page, which also holds when the image is rotated or skewed (image positions alone would give the wrong order).
    score_page takes order only from `upright_px`, so each line gets a placeholder upright box on its own row, in
    annotation order. Unreadable lines are passed as hidden items: OCR text over them is neither credited nor
    penalised, as for strings under a stamp in the synthetic evaluation."""
    out = []
    for k, ln in enumerate(lines):
        it = {"text": ln.get("text") or "", "box_px": ln["bbox"], "upright_px": [k, 10 * k, k + 1, 10 * k + 5]}
        if not _visible(ln):
            it["occluded"] = True
        out.append(it)
    return out


def _aligned(field, block: dict, lines: list) -> str | None:
    """Reading of the value by alignment with the annotated line(s) inside the block, joined in annotation (reading)
    order; None if not applicable."""
    target = next((ln for ln in lines if ln["id"] == field.line_id and _visible(ln)), None)
    if target is None or _inter(target["bbox"], block["bbox"]) < 0.5 * _area(target["bbox"]):
        return None
    inside = [ln for ln in lines if _visible(ln) and _inter(ln["bbox"], block["bbox"]) >= 0.5 * _area(ln["bbox"])]
    ref, start = "", None
    for ln in inside:
        if ref:
            ref += " "
        if ln is target:
            start = len(ref)
        ref += _ws(ln["text"])
    pos = _ws(target["text"]).find(_ws(field.text))
    if start is None or pos < 0:
        return None
    s = start + pos
    hyp = _ws(block["text"])
    return score_field_value(ref, hyp, s, s + len(_ws(field.text)), align(ref, hyp))[1]


# --- scoring one document --------------------------------------------------------------------------------------------

def _page_of(resp: dict, n: int) -> dict | None:
    return next((p for p in resp.get("pages", []) if p.get("page_number") == n), None)


def _trace_page(trace: dict, n: int) -> dict:
    return next((p for p in (trace or {}).get("pages", []) if p.get("page_number") == n), {})


def _preprocessing(tp: dict) -> str:
    p = tp.get("primary_pass")
    return "unknown" if not p else f"pass {p}" + (" (sharpened page)" if tp.get("sharpened") else "")


def score_document(mdoc: dict, gtdoc: GTDocument, response: dict | None, trace: dict | None) -> dict:
    out = {"doc_id": mdoc["doc_id"], "doc_type": gtdoc.doc_type, "language": gtdoc.language}
    if not gtdoc.verified:
        out["skipped"] = "ground truth not verified"
        return out
    if response is None:
        out["skipped"] = "no OCR response"
        return out
    pages, values, located = [], [], []
    summary = {"not_present": 0, "unreadable": {"n": 0, "ocr_text_found": 0, "accepted": 0}}
    for n, gp in sorted(gtdoc.pages.items()):
        rp = _page_of(response, n)
        tp = _trace_page(trace, n)
        blocks = (rp or {}).get("blocks") or []
        rec = {"page": n, "status": (rp or {}).get("status", "missing"), "quality": gp.quality,
               "quality_flags": (rp or {}).get("quality_flags", []), "preprocessing": _preprocessing(tp),
               "blocks": len(blocks), "text": None}
        if rp and any(_visible(ln) for ln in gp.lines):  # text metrics need visible text to compare with
            s = score_page(rp, _items(gp.lines))
            rec["text"] = {k: s.get(k) for k in ("errors", "ref_chars", "exact", "scored_blocks", "detection",
                                                 "reading_order")}
            rec["text"]["words"] = (s.get("text") or {}).get("order_words_normalized")
        pages.append(rec)
        sep = infer_separator([b["text"] for b in blocks])
        by_id = {b["block_id"]: b.get("source_pass") for b in tp.get("blocks", [])}
        for f in (x for x in gtdoc.fields if x.page == n):
            if f.status == "not_present":
                continue
            j = _owner(f.bbox, blocks) if f.bbox else None
            got, how = None, None
            if j is not None:
                b = blocks[j]
                if f.status == "unreadable":
                    got, how = b["text"], "block_text"
                else:
                    got = _aligned(f, b, gp.lines) if f.line_id else None
                    how = "aligned" if got is not None else "nearest_substring"
                    if got is None:
                        got = _nearest_substring(f.text, b, f.bbox)
            located.append((f, j, got, how, rp, tp, sep, by_id, blocks, rec))
    for f in gtdoc.fields:
        if f.status == "not_present":
            summary["not_present"] += 1
    # column and line context from what OCR read, for every located value whatever its annotation status: in
    # production nobody knows which cells a person could read, so the status must not change the decision inputs
    readings: dict[tuple, dict] = {}
    for f, j, got, how, *_ in located:
        if got is not None:
            readings.setdefault((f.page, f.table), {})[f.key] = got
    for f, j, got, how, rp, tp, sep, by_id, blocks, rec in located:
        b = blocks[j] if j is not None else None
        v = {"doc_id": mdoc["doc_id"], "doc_type": gtdoc.doc_type, "field_id": f.id, "page": f.page, "name": f.name,
             "key": f.key, "category": f.category, "critical": f.critical, "validator_type": f.validator_type,
             "status": f.status, "gt": f.text,
             "alternatives": list(f.alternatives), "got": got, "located_by": how, "language": f.language,
             "quality": rec["quality"], "preprocessing": rec["preprocessing"],
             "block_id": b["block_id"] if b else None, "block_bbox": b["bbox"] if b else None,
             "confidence": b.get("confidence") if b else None, "line_flags": b.get("quality_flags", []) if b else [],
             "page_flags": rec["quality_flags"], "ocr_pass": by_id.get(b["block_id"]) if b else None,
             "unit": f.unit, "decimals": f.decimals, **_layout(f, j, blocks, gtdoc, gp_lines(gtdoc, f.page))}
        if f.status == "visible":
            v["correct"] = got == f.text if got is not None else False
            v["whitespace_only"] = got is not None and got != f.text and got.replace(" ", "") == f.text.replace(" ", "")
        elif f.status == "ambiguous":
            v["correct"] = None
            v["matches_a_reading"] = got in (f.text,) + f.alternatives
        else:
            v["correct"] = None
        if got is None:
            v.update(decision="missing", reasons=[], validation_status=None, extracted_value=None, equivalent=False)
        elif f.validator_type is None:
            v.update(decision="unchecked", reasons=[], validation_status=None, extracted_value=None, equivalent=False)
        else:
            column = [g for k, g in readings.get((f.page, f.table), {}).items()
                      if k != f.key and k.split("#")[0] == f.name] if f.table else []
            cons = _consistency(f, readings.get((f.page, f.table), {}), sep)
            ctx = {"column_values": column, "unit": FIELD_UNIT.get(f.name), "consistency_reasons": cons} \
                if f.validator_type in ("amount", "measure") else None
            r = review(f.validator_type, got, confidence=v["confidence"], quality_flags=v["line_flags"],
                       page_flags=v["page_flags"], source_box=v["block_bbox"], page_number=f.page, context=ctx,
                       ocr_pass=v["ocr_pass"], decimal_separator=sep if f.validator_type in ("amount", "measure", "count") else None)
            equivalent = bool(f.status == "visible" and not v["correct"] and r.extracted_value is not None
                              and validate(f.validator_type, f.text, decimal_separator=sep).value == r.extracted_value)
            v.update(decision=r.decision, reasons=list(r.reasons), validation_status=r.validation_status,
                     extracted_value=r.extracted_value, expected_format=r.expected_format, equivalent=equivalent)
        if f.status == "unreadable":
            summary["unreadable"]["n"] += 1
            summary["unreadable"]["ocr_text_found"] += got is not None
            summary["unreadable"]["accepted"] += v["decision"] == "accepted"
        values.append(v)
    out.update(pages=pages, values=values, summary=summary)
    return out


def gp_lines(gtdoc: GTDocument, n: int) -> list:
    return gtdoc.pages[n].lines if n in gtdoc.pages else []


def _layout(f, j, blocks, gtdoc: GTDocument, lines: list) -> dict:
    """Layout facts for error classification: how many OCR blocks share the value's box (fragmentation), how many
    other annotated values / lines sit in the value's block (merged cells), and the block-to-line box overlap."""
    if not f.bbox:
        return {"blocks_on_value": None, "other_values_in_block": None, "lines_in_block": None, "line_box_iou": None}
    on_value = sum(1 for b in blocks if b.get("bbox") and _inter(f.bbox, b["bbox"]) >= 0.2 * (_area(f.bbox) or 1))
    out = {"blocks_on_value": on_value, "other_values_in_block": None, "lines_in_block": None, "line_box_iou": None}
    if j is None:
        return out
    bb = blocks[j]["bbox"]
    centre_in = lambda b: bb[0] <= (b[0] + b[2]) / 2 <= bb[2] and bb[1] <= (b[1] + b[3]) / 2 <= bb[3]
    out["other_values_in_block"] = sum(1 for g in gtdoc.fields if g is not f and g.page == f.page and g.bbox
                                       and g.status != "not_present" and centre_in(g.bbox))
    if lines:
        out["lines_in_block"] = sum(1 for ln in lines if centre_in(ln["bbox"]))
        tgt = next((ln for ln in lines if ln["id"] == f.line_id), None)
        if tgt is not None:
            i = _inter(tgt["bbox"], bb)
            out["line_box_iou"] = round(i / (_area(tgt["bbox"]) + _area(bb) - i), 3)
    return out


def _consistency(f, readings: dict, sep) -> list:
    if f.name not in ("quantity", "unit_price", "amount", "total_value") or sep is None:
        return []
    rows = sorted({int(k.split("#")[1]) for k in readings if k.split("#")[0] == "amount" and "#" in k})
    if f.name == "total_value":
        return list(total_check([readings[f"amount#{r}"] for r in rows], readings.get(f.key), decimal_separator=sep))
    if f.row is None:
        return []
    item = {n: readings.get(f"{n}#{f.row}") for n in ("quantity", "unit_price", "amount")}
    return list(line_item_checks([item], decimal_separator=sep)[0].get(f.name, ()))


# --- aggregation -----------------------------------------------------------------------------------------------------

def _decision_key(v: dict) -> str | None:
    d = v["decision"]
    if d == "missing":
        return "missing"
    if d not in ("accepted", "needs_review", "rejected"):
        return None
    if v["correct"]:
        return f"{d}_correct"
    if v.get("equivalent") and d in ("accepted", "needs_review"):
        return f"{d}_equivalent"
    return f"{d}_wrong"


def field_stats(values: list[dict]) -> dict:
    vis = [v for v in values if v["status"] == "visible"]
    counts = dict.fromkeys(KEYS, 0)
    for v in vis:
        k = _decision_key(v)
        if k:
            counts[k] += 1
    reasons: dict[str, dict] = {}
    for v in vis:
        if v["decision"] in ("needs_review", "rejected"):
            tag = "correct" if v["correct"] or v.get("equivalent") else "wrong"
            rs = [r for r in v["reasons"] if r != "correction_not_auto_accepted"]
            for r in rs:
                c = reasons.setdefault(r, {"wrong": 0, "correct": 0, "only_wrong": 0, "only_correct": 0})
                c[tag] += 1
                c[f"only_{tag}"] += len(rs) == 1
    return {"visible": len(vis), "exact": rate(sum(bool(v["correct"]) for v in vis), len(vis)),
            "missing": sum(v["got"] is None for v in vis), "whitespace_only": sum(bool(v.get("whitespace_only")) for v in vis),
            "decisions": decision_rates(counts),
            "reasons": reasons, "ambiguous": sum(v["status"] == "ambiguous" for v in values),
            "unreadable": sum(v["status"] == "unreadable" for v in values),
            "unreadable_accepted": sum(v["status"] == "unreadable" and v["decision"] == "accepted" for v in values)}


def text_stats(pages: list[dict]) -> dict | None:
    t = [p["text"] for p in pages if p.get("text")]
    if not t:
        return None
    s = lambda k: sum((x.get(k) or 0) for x in t)
    det = [x.get("detection") or {} for x in t]
    tp, pred, gt = (sum(d.get(k, 0) for d in det) for k in ("tp", "pred", "gt"))
    words = [x.get("words") or {} for x in t]
    ro = [x.get("reading_order") or {} for x in t]
    return {"pages": len(t), "cer": rate(s("errors"), s("ref_chars")),
            "wer_normalized": rate(sum(w.get("edits", 0) for w in words), sum(w.get("ref_len", 0) for w in words)),
            "exact_lines": rate(s("exact"), s("scored_blocks")),
            "box_precision": rate(tp, pred), "box_recall": rate(tp, gt),
            "box_f1": round(2 * tp / (pred + gt), 4) if pred + gt else None,
            "reading_order": rate(sum(r.get("correct", 0) for r in ro), sum(r.get("pairs", 0) for r in ro))}


def _group(results: list[dict], key_fn_values, key_fn_pages) -> dict:
    groups: dict[str, dict] = {}
    for r in results:
        for v in r["values"]:
            for k in key_fn_values(v):
                groups.setdefault(k, {"values": [], "pages": []})["values"].append(v)
        for p in r["pages"]:
            for k in key_fn_pages(r, p):
                groups.setdefault(k, {"values": [], "pages": []})["pages"].append(p)
    return {k: {"fields": field_stats([v for v in g["values"] if v["critical"]]) if g["values"] else None,
                "text": text_stats(g["pages"])} for k, g in sorted(groups.items())}


def _bootstrap(results: list[dict]) -> dict:
    """Document-level bootstrap 95% intervals (resample documents) for the critical field rates."""
    per_doc = []
    for r in results:
        vis = [v for v in r["values"] if v["critical"] and v["status"] == "visible"]
        wrong = [v for v in vis if not v["correct"] and not v.get("equivalent")]
        per_doc.append((sum(bool(v["correct"]) for v in vis), len(vis),
                        sum(v["decision"] in ("needs_review", "rejected") for v in wrong),
                        sum(v["decision"] in ("needs_review", "rejected", "accepted") for v in wrong)))
    if not per_doc:
        return {}
    a = np.array(per_doc, float)
    rng = np.random.default_rng(SEED)
    idx = rng.integers(0, len(a), size=(BOOTSTRAP, len(a)))
    out = {}
    for name, (n, d) in {"critical_exact": (0, 1), "critical_warning_recall": (2, 3)}.items():
        num, den = a[idx, n].sum(1), a[idx, d].sum(1)
        ok = den > 0
        if a[:, d].sum() == 0 or not ok.any():
            out[name] = None
            continue
        lo, hi = np.percentile(num[ok] / den[ok], [2.5, 97.5])
        out[name] = {"estimate": round(float(a[:, n].sum() / a[:, d].sum()), 4), "ci95": [round(float(lo), 4), round(float(hi), 4)],
                     "documents": len(a)}
    return out


def aggregate(results: list[dict]) -> dict:
    scored = [r for r in results if not r.get("skipped")]
    values = [v for r in scored for v in r["values"]]
    crit = [v for v in values if v["critical"]]
    docs_review = sum(any(v["decision"] in ("needs_review", "rejected", "missing") for v in r["values"] if v["critical"])
                      for r in scored)
    vis_crit = [v for v in crit if v["status"] == "visible"]
    reviewed = [v for v in vis_crit if v["decision"] in ("needs_review", "rejected")]
    escaped = [v for v in vis_crit if not v["correct"] and not v.get("equivalent") and v["decision"] == "accepted"]
    return {
        "documents": {"scored": len(scored), "skipped": [{"doc_id": r["doc_id"], "reason": r["skipped"]}
                                                         for r in results if r.get("skipped")]},
        "text": text_stats([p for r in scored for p in r["pages"]]),
        "fields": {"critical": field_stats(crit), "all": field_stats(values)},
        "review": {"documents_needing_review": rate(docs_review, len(scored)),
                   "critical_fields_needing_review": rate(len(reviewed), len(vis_crit)),
                   "false_positive_review_rate": rate(sum(bool(v["correct"] or v.get("equivalent")) for v in reviewed),
                                                      len(reviewed)),
                   "incorrect_values_not_sent_to_review": len(escaped),
                   "correct_values_sent_to_review": sum(bool(v["correct"] or v.get("equivalent")) for v in reviewed)},
        "unreadable": {k: sum(r["summary"]["unreadable"][k] for r in scored) for k in ("n", "ocr_text_found", "accepted")},
        "not_present": sum(r["summary"]["not_present"] for r in scored),
        "by": {
            "doc_type": _group(scored, lambda v: [v["doc_type"]], lambda r, p: [r["doc_type"]]),
            "field": {n: field_stats([v for v in values if v["name"] == n]) for n in sorted({v["name"] for v in values})},
            "quality": _group(scored, lambda v: v["quality"] or ["(untagged)"], lambda r, p: p["quality"] or ["(untagged)"]),
            "language": _group(scored, lambda v: [v["language"]], lambda r, p: [r["language"]]),
            "preprocessing": _group(scored, lambda v: [v["preprocessing"]], lambda r, p: [p["preprocessing"]]),
        },
        "intervals": _bootstrap(scored),
    }


# --- run record and the evaluation command --------------------------------------------------------------------------

def _git(*args) -> str | None:
    try:
        return subprocess.run(["git", *args], cwd=Path(__file__).resolve().parents[3], capture_output=True,
                              text=True, timeout=10).stdout.strip() or None
    except (OSError, subprocess.SubprocessError):
        return None


def run_record(run_id: str, split: str, dataset: dict, gt_hash: str, engine_version: str | None,
               th: Thresholds = Thresholds(), limits: Limits = Limits(), reused_from: str | None = None,
               language_hint: bool = False) -> dict:
    return {"run_id": run_id, "split": split, "dataset_source": dataset.get("source", "real"),
            "git_commit": _git("rev-parse", "HEAD"), "language_hint_sent": language_hint,
            "git_dirty": bool(_git("status", "--porcelain")), "thresholds": asdict(th), "limits": asdict(limits),
            "dataset_name": dataset.get("name"), "dataset_version": dataset.get("version"),
            "manifest_sha256": manifest_hash(dataset), "ground_truth_sha256": gt_hash,
            "evaluated_at": _dt.datetime.now(_dt.timezone.utc).isoformat(timespec="seconds"),
            "bootstrap_seed": SEED, "bootstrap_resamples": BOOTSTRAP, "tesseract": engine_version,
            "python": sys.version.split()[0], "platform": platform.platform(), "predictions_reused_from": reused_from}


def evaluate(root: Path, split: str, run_id: str, th: Thresholds = Thresholds(), limits: Limits = Limits(),
             reuse_predictions: str | None = None, language_hint: bool = False) -> dict:
    """Run OCR on every document of `split` (or reuse the predictions of an earlier run), score, write the results."""
    root = Path(root)
    m = load_dataset(root)  # stops if an original changed
    run = root / "runs" / run_id
    if run.exists():
        raise ValueError(f"run {run_id} already exists; runs are never overwritten")
    (run / "predictions").mkdir(parents=True)
    (run / "results").mkdir()
    (run / "error_analysis").mkdir()
    if split == "heldout":
        with open(root / "heldout_runs.log", "a", encoding="utf-8") as log:
            log.write(f"{_dt.datetime.now(_dt.timezone.utc).isoformat(timespec='seconds')}\t{run_id}\t{_git('rev-parse', 'HEAD')}\n")
    gt_digest = hashlib.sha256()
    results, timings, engine_version = [], [], None
    for doc in documents(m, split):
        gt_path = root / "ground_truth" / f"{doc['doc_id']}.json"
        raw = json.loads(gt_path.read_text(encoding="utf-8")) if gt_path.exists() else None
        if raw is None:
            results.append({"doc_id": doc["doc_id"], "skipped": "no ground truth file"})
            continue
        gt_digest.update(gt_path.read_bytes())
        try:
            gtdoc = parse_gt(raw, doc)
        except ValueError as e:
            results.append({"doc_id": doc["doc_id"], "skipped": f"ground truth invalid: {e}"})
            continue
        if not gtdoc.verified:
            results.append({"doc_id": doc["doc_id"], "skipped": "ground truth not verified"})
            continue
        pdir = run / "predictions" / doc["doc_id"]
        if reuse_predictions:
            src = root / "runs" / reuse_predictions / "predictions" / doc["doc_id"]
            pdir.mkdir(parents=True)
            for name in ("request.json", "response.json", "ocr_trace.json"):
                if (src / name).exists():
                    (pdir / name).write_bytes((src / name).read_bytes())
            resp = json.loads((pdir / "response.json").read_text()) if (pdir / "response.json").exists() else None
            trace = json.loads((pdir / "ocr_trace.json").read_text()) if (pdir / "ocr_trace.json").exists() else None
        else:
            o = run_ocr(root, doc, pdir, th, limits, language_hint)
            if "error" in o:
                results.append({"doc_id": doc["doc_id"], "skipped": o["error"]})
                continue
            resp, trace = o["response"], o["trace"]
            timings.append(o["seconds"] / max(1, len(doc["pages"])))
        if resp is not None:
            engine_version = engine_version or (resp.get("engine") or {}).get("version")
        results.append(score_document(doc, gtdoc, resp, trace))
    out = {"run": run_record(run_id, split, m, gt_digest.hexdigest(), engine_version, th, limits, reuse_predictions,
                             language_hint),
           "summary": aggregate(results), "documents": results,
           "seconds_per_page": {"median": round(float(np.median(timings)), 2), "p95": round(float(np.percentile(timings, 95)), 2)}
           if timings else None}
    (run / "results" / "run_record.json").write_text(json.dumps(out["run"], indent=1), encoding="utf-8")
    (run / "results" / "evaluation.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    try:
        from .report import write_reports
        write_reports(run, out)
    except ImportError:
        pass
    return out
