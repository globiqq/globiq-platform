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


# ---------------------------------------------------------------- OCR page scoring
import re as _re
import statistics as _st

CONF_BANDS = [(0, 50), (50, 70), (70, 80), (80, 90), (90, 95), (95, 101)]


def _ws(s: str | None) -> str:
    return _re.sub(r"\s+", " ", s or "").strip()


def _iou(a, b) -> float:
    ix = min(a[2], b[2]) - max(a[0], b[0])
    iy = min(a[3], b[3]) - max(a[1], b[1])
    if ix <= 0 or iy <= 0:
        return 0.0
    inter = ix * iy
    u = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter
    return inter / u if u > 0 else 0.0


def _contains(block, item) -> bool:
    cx, cy = (item[0] + item[2]) / 2, (item[1] + item[3]) / 2
    pad = 0.3 * (item[3] - item[1])
    return block[0] - pad <= cx <= block[2] + pad and block[1] - pad <= cy <= block[3] + pad


def _row_order_text(items: list[dict]) -> str:
    """Printed strings in visual row order of the upright page (the order a reader of the document follows)."""
    def box(i):
        return i.get("upright_px", i["box_px"])
    rows: list[list[dict]] = []
    for it in sorted(items, key=lambda i: (box(i)[1] + box(i)[3]) / 2):
        cy = (box(it)[1] + box(it)[3]) / 2
        h = box(it)[3] - box(it)[1]
        for row in rows:
            rcy = _st.median((box(r)[1] + box(r)[3]) / 2 for r in row)
            rh = _st.median(box(r)[3] - box(r)[1] for r in row)
            if abs(cy - rcy) <= 0.5 * min(h, rh):
                row.append(it)
                break
        else:
            rows.append([it])
    rows.sort(key=lambda r: _st.median((box(i)[1] + box(i)[3]) / 2 for i in r))
    return " ".join(i["text"] for r in rows for i in sorted(r, key=lambda i: box(i)[0]))


def score_page(page: dict, items: list[dict]) -> dict:
    """Compare one response page with the strings actually printed on it."""
    normal = [i for i in items if not i.get("occluded") and not i.get("cut")]
    special = [i for i in items if i.get("occluded") or i.get("cut")]
    blocks = [b for b in page.get("blocks", [])]
    assigned: dict[int, list[dict]] = {}
    covered = set()
    for k, it in enumerate(items):
        best, best_v = None, 0.0
        for j, b in enumerate(blocks):
            if b["bbox"] and _contains(b["bbox"], it["box_px"]):
                v = _iou(b["bbox"], it["box_px"]) + 0.01
                if v > best_v:
                    best, best_v = j, v
        if best is not None:
            assigned.setdefault(best, []).append(it)
            covered.add(k)
    errors = 0
    ref_chars = sum(len(i["text"]) for i in normal)
    n_cov = sum(1 for k, it in enumerate(items) if k in covered and it in normal)
    errors += sum(len(it["text"]) for k, it in enumerate(items) if k not in covered and it in normal)
    rec = {"blocks": len(blocks), "exact": 0, "scored_blocks": 0, "spurious_blocks": 0, "box_iou50": 0, "box_n": 0,
           "flag": {"flagged_wrong": 0, "flagged_right": 0, "unflagged_wrong": 0, "unflagged_right": 0},
           "bands": {f"{lo}-{min(hi, 100)}": [0, 0] for lo, hi in CONF_BANDS},
           "occluded_items": sum(1 for i in items if i.get("occluded")),
           "occluded_items_flagged": 0}
    for j, b in enumerate(blocks):
        its = assigned.get(j, [])
        nits = [i for i in its if i in normal]
        if not its:
            near_special = any(b["bbox"] and _iou(b["bbox"], s["box_px"]) > 0 for s in special)
            if not near_special and _ws(b["text"]):
                errors += len(_ws(b["text"]))
                rec["spurious_blocks"] += 1
            continue
        if any(i.get("occluded") for i in its) and "occluded" in b["quality_flags"]:
            rec["occluded_items_flagged"] += sum(1 for i in its if i.get("occluded"))
        if not nits:
            continue
        ref = " ".join(i["text"] for i in sorted(nits, key=lambda i: i.get("upright_px", i["box_px"])[0]))
        hyp = b["text"]
        errors += edit_distance(_ws(ref), _ws(hyp))
        ok = _ws(ref) == _ws(hyp)
        rec["scored_blocks"] += 1
        rec["exact"] += ok
        if len(its) == 1 and b["bbox"]:
            rec["box_n"] += 1
            rec["box_iou50"] += _iou(b["bbox"], its[0]["box_px"]) >= 0.5
        flagged = "low_confidence" in b["quality_flags"]
        rec["flag"][("flagged_" if flagged else "unflagged_") + ("right" if ok else "wrong")] += 1
        if b["confidence"] is not None:
            for lo, hi in CONF_BANDS:
                if lo <= b["confidence"] < hi:
                    band = rec["bands"][f"{lo}-{min(hi, 100)}"]
                    band[0] += 1
                    band[1] += ok
    ref_text = _ws(_row_order_text(normal))
    hyp_text = _ws(" ".join(b["text"] for b in sorted(blocks, key=lambda b: b["reading_order"])))
    rec.update({"ref_chars": ref_chars, "errors": errors, "items": len(normal), "items_covered": n_cov,
                "order_cer": cer(ref_text, hyp_text), "order_wer": wer(ref_text, hyp_text),
                "ref_words": len(ref_text.split()), "status": page["status"],
                "flags": page.get("quality_flags", [])})
    return rec


def _r(a, b):
    return round(a / b, 4) if b else None


def summarize(pages: list[dict]) -> dict:
    """Aggregate page scores (only pages that have printed text)."""
    tp = [p for p in pages if p.get("ref_chars")]
    out = {"pages": len(tp)}
    out["line_cer"] = _r(sum(p["errors"] for p in tp), sum(p["ref_chars"] for p in tp))
    out["order_cer"] = _r(sum(p["order_cer"] * p["ref_chars"] for p in tp), sum(p["ref_chars"] for p in tp))
    out["order_wer"] = _r(sum(p["order_wer"] * p["ref_words"] for p in tp), sum(p["ref_words"] for p in tp))
    out["text_coverage"] = _r(sum(p["items_covered"] for p in tp), sum(p["items"] for p in tp))
    out["block_exact"] = _r(sum(p["exact"] for p in tp), sum(p["scored_blocks"] for p in tp))
    out["box_iou50"] = _r(sum(p["box_iou50"] for p in tp), sum(p["box_n"] for p in tp))
    out["spurious_blocks"] = sum(p["spurious_blocks"] for p in tp)
    f = {k: sum(p["flag"][k] for p in tp) for k in tp[0]["flag"]} if tp else {}
    if f:
        wrong = f["flagged_wrong"] + f["unflagged_wrong"]
        flagged = f["flagged_wrong"] + f["flagged_right"]
        out["low_conf"] = {**f, "share_flagged": _r(flagged, flagged + f["unflagged_right"] + f["unflagged_wrong"]),
                           "errors_caught": _r(f["flagged_wrong"], wrong),
                           "flag_precision": _r(f["flagged_wrong"], flagged),
                           "wrong_unflagged": f["unflagged_wrong"]}
    bands = {}
    for p in tp:
        for k, (n, ok) in p["bands"].items():
            bands.setdefault(k, [0, 0])
            bands[k][0] += n
            bands[k][1] += ok
    out["confidence_bands"] = {k: {"blocks": n, "exact": _r(ok, n)} for k, (n, ok) in bands.items()}
    occ = sum(p["occluded_items"] for p in tp)
    out["occluded_items_flagged"] = _r(sum(p["occluded_items_flagged"] for p in tp), occ)
    return out
