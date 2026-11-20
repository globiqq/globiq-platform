"""Evaluation metrics (spec section 11)."""
from __future__ import annotations


def edit_distance(a, b) -> int:
    """Levenshtein distance over sequences (characters or words)."""
    if len(a) < len(b):
        a, b = b, a
    prev = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        cur = [i]
        for j, y in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (x != y)))
        prev = cur
    return prev[-1]


def cer(ref: str, hyp: str) -> float:
    if not ref:
        return 0.0 if not hyp else 1.0
    return edit_distance(ref, hyp) / len(ref)


def wer(ref: str, hyp: str) -> float:
    r, h = ref.split(), hyp.split()
    if not r:
        return 0.0 if not h else 1.0
    return edit_distance(r, h) / len(r)


# ---------------------------------------------------------------- document scoring
import re as _re
import statistics as _st

ABSTAIN = {"ambiguous", "unreadable"}
ABSENT = {"not_present", "not_applicable"}
SCORE_BANDS = [(0, 50), (50, 70), (70, 80), (80, 90), (90, 95), (95, 101)]


def _ws(s: str | None) -> str:
    return _re.sub(r"\s+", " ", s or "").strip()


def _iou(a, b) -> float:
    ix = min(a[2], b[2]) - max(a[0], b[0])
    iy = min(a[3], b[3]) - max(a[1], b[1])
    if ix <= 0 or iy <= 0:
        return 0.0
    inter = ix * iy
    ua = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter
    return inter / ua if ua > 0 else 0.0


def _pred_box(f: dict):
    ev = f.get("evidence") or []
    return (ev[0]["page"], ev[0]["box"]["px"]) if ev else (None, None)


def _outcome(t: dict, p: dict | None) -> str:
    acceptable = t.get("acceptable_states") or [t["state"]]
    readable = t["state"] == "extracted" and t.get("raw_text") is not None
    if p is None:
        return "missed" if readable else ("correct_state" if t["state"] in ABSENT else "state_mismatch")
    ps = p["state"]
    if ps == "extracted":
        if t.get("raw_text") is not None and _ws(p["raw_text"]) == _ws(t["raw_text"]) and \
                ("extracted" in acceptable):
            return "correct"
        return "wrong_extracted"
    if readable and acceptable == ["extracted"]:
        if ps in ABSTAIN:
            # abstaining was unnecessary if the primary reading was right; justified otherwise
            return "abstain_unnecessary" if _ws(p.get("raw_text")) == _ws(t["raw_text"]) else "abstain_justified"
        return "missed"
    if ps in acceptable:
        return "correct_state"
    if readable and ps in ABSTAIN:
        return "abstain_justified" if _ws(p.get("raw_text")) != _ws(t["raw_text"]) else "abstain_unnecessary"
    return "state_mismatch"


def score_document(result: dict, truth: dict, condition: str) -> dict:
    preds = result.get("fields", [])
    header = {f["name"]: f for f in preds if f.get("row_ref") is None}
    lines = [f for f in preds if f.get("row_ref") is not None]
    used: set[int] = set()
    out: dict[str, dict] = {}
    for key, t in truth["fields"].items():
        if "#" in key:
            name = key.split("#")[0]
            p = None
            if t.get("box_px"):
                best, best_i = 0.0, None
                for i, f in enumerate(lines):
                    if i in used or f["name"] != name:
                        continue
                    pg, bx = _pred_box(f)
                    if pg == t["page"] and bx:
                        v = _iou(bx, t["box_px"])
                        if v > best:
                            best, best_i = v, i
                if best_i is not None and best >= 0.2:
                    used.add(best_i)
                    p = lines[best_i]
        else:
            p = header.get(key)
        rec = {"outcome": _outcome(t, p), "truth_state": t["state"], "acceptable": t.get("acceptable_states"),
               "pred_state": p["state"] if p else None, "truth_raw": t.get("raw_text"),
               "pred_raw": p.get("raw_text") if p else None,
               "score": (p.get("score") or {}).get("value") if p else None,
               "reasons": p.get("reasons", []) if p else [], "box_iou": None}
        if p and t.get("box_px"):
            pg, bx = _pred_box(p)
            if bx and pg == t["page"]:
                rec["box_iou"] = round(_iou(bx, t["box_px"]), 3)
        out[key] = rec
    # predicted line values matching no truth row: spurious values
    spurious = [f for i, f in enumerate(lines) if i not in used and f["state"] == "extracted"
                and f["name"] in {k.split("#")[0] for k in truth["fields"] if "#" in k}]
    # page text
    page_cer, page_wer = [], []
    for i, ref_lines in enumerate(truth.get("page_lines", [])):
        pg = next((p for p in result.get("pages", []) if p["index"] == i), None)
        hyp = " ".join(l["text"] for l in (pg or {}).get("lines", []))
        ref = " ".join(ref_lines)
        page_cer.append((cer(_ws(ref), _ws(hyp)), len(_ws(ref))))
        page_wer.append((wer(ref, hyp), len(ref.split())))
    # table rows
    truth_rows = [r for r in truth.get("table_rows", []) if r["role"] == "item"]
    pred_rows = [r for t in result.get("tables", []) for r in t["rows"] if r["role"] == "item"]
    return {"doc_id": truth.get("doc_id"), "doc_type": truth["doc_type"], "family": truth["family"],
            "condition": condition, "special": truth.get("special"), "fields": out,
            "spurious_line_values": len(spurious), "page_cer": page_cer, "page_wer": page_wer,
            "rows_truth": len(truth_rows), "rows_pred": len(pred_rows),
            "seconds": result.get("run", {}).get("duration_s"), "n_pages": len(truth.get("page_lines", []))}


def _rate(a: int, b: int) -> float | None:
    return round(a / b, 4) if b else None


def _summ(items: list[dict], spurious: int = 0) -> dict:
    oc = [i["outcome"] for i in items]
    n_correct = oc.count("correct")
    n_wrong = oc.count("wrong_extracted") + spurious
    n_extracted = n_correct + n_wrong
    readable = [i for i in items if i["truth_state"] == "extracted" and i["truth_raw"] is not None
                and i["acceptable"] == ["extracted"]]
    readable_correct = sum(1 for i in readable if i["outcome"] == "correct")
    abst = [i for i in readable if i["pred_state"] in ABSTAIN]
    state_ok = sum(1 for i in items if (i["pred_state"] or "missing") in (i["acceptable"] or [i["truth_state"]]))
    prec = _rate(n_correct, n_extracted)
    rec = _rate(readable_correct, len(readable))
    f1 = round(2 * prec * rec / (prec + rec), 4) if prec and rec else None
    ious = [i["box_iou"] for i in items if i["outcome"] == "correct" and i["box_iou"] is not None]
    return {"n_fields": len(items), "n_readable": len(readable), "n_extracted": n_extracted,
            "field_accuracy": _rate(readable_correct, len(readable)), "precision": prec, "recall": rec, "f1": f1,
            "silent_errors": n_wrong, "silent_error_rate": _rate(n_wrong, n_extracted),
            "state_accuracy": _rate(state_ok, len(items)),
            "abstention_rate": _rate(len(abst), len(readable)),
            "abstain_justified": sum(1 for i in abst if _ws(i["pred_raw"]) != _ws(i["truth_raw"])),
            "abstain_unnecessary": sum(1 for i in abst if _ws(i["pred_raw"]) == _ws(i["truth_raw"])),
            "missed": oc.count("missed"),
            "evidence_iou50": _rate(sum(1 for v in ious if v >= 0.5), len(ious))}


def aggregate(scores: list[dict]) -> dict:
    all_items = [dict(f, key=k, doc_type=s["doc_type"], condition=s["condition"]) for s in scores
                 for k, f in s["fields"].items()]
    spur = sum(s["spurious_line_values"] for s in scores)
    out: dict = {"n_documents": len(scores), "n_pages": sum(s["n_pages"] for s in scores),
                 "overall": _summ(all_items, spur)}
    for dim in ("doc_type", "condition"):
        out[f"by_{dim}"] = {}
        for v in sorted({i[dim] for i in all_items}):
            sp = sum(s["spurious_line_values"] for s in scores if s[dim] == v)
            out[f"by_{dim}"][v] = _summ([i for i in all_items if i[dim] == v], sp)
    out["by_field"] = {k: _summ([i for i in all_items if i["key"].split("#")[0] == k])
                       for k in sorted({i["key"].split("#")[0] for i in all_items})}
    cer_n = sum(c * n for s in scores for c, n in s["page_cer"])
    cer_d = sum(n for s in scores for _, n in s["page_cer"])
    wer_n = sum(c * n for s in scores for c, n in s["page_wer"])
    wer_d = sum(n for s in scores for _, n in s["page_wer"])
    out["cer"] = _rate(round(cer_n), cer_d) if cer_d else None
    out["wer"] = _rate(round(wer_n), wer_d) if wer_d else None
    out["cer_by_condition"] = {}
    for c in sorted({s["condition"] for s in scores}):
        n = sum(x * m for s in scores if s["condition"] == c for x, m in s["page_cer"])
        d = sum(m for s in scores if s["condition"] == c for _, m in s["page_cer"])
        nw = sum(x * m for s in scores if s["condition"] == c for x, m in s["page_wer"])
        dw = sum(m for s in scores if s["condition"] == c for _, m in s["page_wer"])
        out["cer_by_condition"][c] = {"cer": _rate(round(n), d), "wer": _rate(round(nw), dw)}
    # state confusion
    states = ["extracted", "ambiguous", "unreadable", "not_present", "not_applicable", "not_processed", "missing"]
    conf = {t: {p: 0 for p in states} for t in states}
    for i in all_items:
        conf[i["truth_state"]][i["pred_state"] or "missing"] += 1
    out["state_confusion"] = conf
    # what engine scores meant
    bands = {}
    for lo, hi in SCORE_BANDS:
        sel = [i for i in all_items if i["score"] is not None and lo <= i["score"] < hi
               and i["truth_raw"] is not None and i["acceptable"] == ["extracted"]]
        bands[f"{lo}-{min(hi, 100)}"] = {"n": len(sel), "value_correct": _rate(
            sum(1 for i in sel if _ws(i["pred_raw"]) == _ws(i["truth_raw"])), len(sel))}
    out["score_bands"] = bands
    out["table_rows"] = {"truth": sum(s["rows_truth"] for s in scores), "pred": sum(s["rows_pred"] for s in scores)}
    secs = [s["seconds"] / max(1, s["n_pages"]) for s in scores if s["seconds"]]
    if secs:
        q = sorted(secs)
        out["seconds_per_page"] = {"median": round(_st.median(q), 2), "p95": round(q[int(0.95 * (len(q) - 1))], 2)}
    return out


def sweep(scores: list[dict], thresholds: list[float]) -> list[dict]:
    """Replay the confidence rule at other thresholds from stored scores and reasons (no OCR re-run).

    A value is extracted at threshold t when its only obstacle was confidence and its score >= t; values held
    back for any other reason stay held back. Text-layer values (no score) are unchanged.
    """
    rows = []
    items = [f for s in scores for f in s["fields"].values()
             if f["pred_raw"] is not None and f["pred_state"] in ("extracted", "ambiguous", "unreadable")]
    readable = [f for s in scores for f in s["fields"].values()
                if f["truth_state"] == "extracted" and f["truth_raw"] is not None and f["acceptable"] == ["extracted"]]
    for t in thresholds:
        correct = wrong = abstained = 0
        for f in items:
            other = [r for r in f["reasons"] if r != "low_confidence"]
            if f["score"] is None:
                extracted = f["pred_state"] == "extracted"
            else:
                extracted = not other and f["score"] >= t
            if not extracted:
                abstained += 1
                continue
            ok = f["truth_raw"] is not None and _ws(f["pred_raw"]) == _ws(f["truth_raw"]) and \
                "extracted" in (f["acceptable"] or [])
            correct += ok
            wrong += not ok
        rows.append({"threshold": t, "extracted": correct + wrong, "silent_errors": wrong,
                     "silent_error_rate": _rate(wrong, correct + wrong), "abstained": abstained,
                     "recall": _rate(correct, len(readable))})
    return rows
