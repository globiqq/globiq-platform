"""Bounding-box detection metrics for OCR line blocks against printed strings (ground-truth items).

Matching strategy (documented in docs/EVALUATION_METRICS.md):
1. Ground truth = the page's normal items (not occluded, not cut). Occluded / cut items are counted in
   `excluded_gt_special` and are not part of precision or recall.
2. Predictions = blocks that have a bbox. Blocks without one are counted in `pred_without_box`.
3. One-to-one matching: every (block, item) pair with IoU >= IOU_THRESHOLD is a candidate; candidates are taken in
   descending IoU order (ties: lower block index, then lower item index) and accepted when neither side is used yet.
   This is the greedy rule used by PASCAL VOC / COCO detection scoring.
4. Every block and item is then put in exactly one bucket:
   matched (TP) | unmatched block: merged / duplicate / partial / spurious, or ignored | unmatched item: in_merged_block /
   partial / missed.
   - coverage(item, block) = area of the intersection / area of the item.
   - merged block: covers >= COVER_THRESHOLD of the area of two or more normal items.
   - duplicate: has IoU >= threshold with an item that another block already matched.
   - ignored: covers >= COVER_THRESHOLD of an occluded / cut item and of no normal item (it reads text that is excluded
     from the reference, so it is neither a true nor a false positive).
5. Fragmented item: two or more blocks each lie at least COVER_THRESHOLD inside the item (intersection / block area),
   i.e. one printed string was returned as several boxes. Reported in addition to the buckets above.
"""
from __future__ import annotations

import statistics as st

IOU_THRESHOLD = 0.5
COVER_THRESHOLD = 0.5


def _area(b) -> float:
    return max(0.0, b[2] - b[0]) * max(0.0, b[3] - b[1])


def _inter(a, b) -> float:
    ix = min(a[2], b[2]) - max(a[0], b[0])
    iy = min(a[3], b[3]) - max(a[1], b[1])
    return ix * iy if ix > 0 and iy > 0 else 0.0


def iou(a, b) -> float:
    i = _inter(a, b)
    u = _area(a) + _area(b) - i
    return i / u if u > 0 else 0.0


def coverage(item, block) -> float:
    a = _area(item)
    return _inter(item, block) / a if a > 0 else 0.0


def match_boxes(preds: list, gts: list, thr: float = IOU_THRESHOLD) -> list[tuple[int, int, float]]:
    """Greedy one-to-one matching by descending IoU; returns (pred index, gt index, IoU) for pairs with IoU >= thr."""
    cand = [(iou(p, g), pi, gi) for pi, p in enumerate(preds) for gi, g in enumerate(gts)]
    cand = sorted((c for c in cand if c[0] >= thr), key=lambda c: (-c[0], c[1], c[2]))
    used_p, used_g, out = set(), set(), []
    for v, pi, gi in cand:
        if pi in used_p or gi in used_g:
            continue
        used_p.add(pi)
        used_g.add(gi)
        out.append((pi, gi, v))
    return sorted(out, key=lambda t: (t[0], t[1]))


def score_detection(blocks: list[dict], items: list[dict], thr: float = IOU_THRESHOLD) -> dict:
    gts = [it["box_px"] for it in items if not (it.get("occluded") or it.get("cut"))]
    specials = [it["box_px"] for it in items if it.get("occluded") or it.get("cut")]
    boxed = [b for b in blocks if b.get("bbox")]
    preds = [b["bbox"] for b in boxed]
    pairs = match_boxes(preds, gts, thr)
    mp = {pi: gi for pi, gi, _ in pairs}
    mg = {gi for _, gi, _ in pairs}
    cov = [[coverage(g, p) for g in gts] for p in preds]
    merged = {pi for pi in range(len(preds)) if sum(c >= COVER_THRESHOLD for c in cov[pi]) >= 2}
    up = {"merged": 0, "duplicate": 0, "partial": 0, "spurious": 0}
    ignored = 0
    for pi, p in enumerate(preds):
        if pi in mp:
            continue
        covers_normal = any(c >= COVER_THRESHOLD for c in cov[pi])
        if not covers_normal and any(coverage(s, p) >= COVER_THRESHOLD for s in specials):
            ignored += 1
        elif pi in merged:
            up["merged"] += 1
        elif any(gi in mg and iou(p, g) >= thr for gi, g in enumerate(gts)):
            up["duplicate"] += 1
        elif any(_inter(p, g) > 0 for g in gts):
            up["partial"] += 1
        else:
            up["spurious"] += 1
    ug = {"in_merged_block": 0, "partial": 0, "missed": 0}
    for gi, g in enumerate(gts):
        if gi in mg:
            continue
        if any(cov[pi][gi] >= COVER_THRESHOLD for pi in merged):
            ug["in_merged_block"] += 1
        elif any(_inter(p, g) > 0 for p in preds):
            ug["partial"] += 1
        else:
            ug["missed"] += 1
    inside = [[(_inter(g, p) / _area(p) if _area(p) > 0 else 0.0) >= COVER_THRESHOLD for g in gts] for p in preds]
    frag_items = [gi for gi in range(len(gts)) if sum(inside[pi][gi] for pi in range(len(preds))) >= 2]
    frag_blocks = {pi for gi in frag_items for pi in range(len(preds)) if inside[pi][gi]}
    return {"gt": len(gts), "pred": len(preds) - ignored, "tp": len(pairs), "ignored_pred": ignored,
            "fragmented_items": len(frag_items), "fragment_blocks": len(frag_blocks),
            "pred_without_box": len(blocks) - len(boxed), "excluded_gt_special": len(specials),
            "unmatched_pred": up, "unmatched_gt": ug, "merged_blocks": len(merged),
            "items_in_merged_blocks": sum(1 for gi in range(len(gts)) if any(cov[pi][gi] >= COVER_THRESHOLD for pi in merged)),
            "gt_covered": sum(1 for gi in range(len(gts)) if any(cov[pi][gi] >= COVER_THRESHOLD for pi in range(len(preds)))),
            "ious": [round(v, 4) for _, _, v in pairs]}


def _r(a, b):
    return round(a / b, 4) if b else None


def _frac(n, of):
    return {"n": n, "of": of, "rate": _r(n, of)}


def summarize_detection(pages: list[dict]) -> dict:
    s = lambda k: sum(p[k] for p in pages)
    tp, n_pred, n_gt = s("tp"), s("pred"), s("gt")
    p, r = _frac(tp, n_pred), _frac(tp, n_gt)
    f1 = None if p["rate"] is None or r["rate"] is None else (
        0.0 if p["rate"] + r["rate"] == 0 else round(2 * p["rate"] * r["rate"] / (p["rate"] + r["rate"]), 4))
    ious = sorted(v for pg in pages for v in pg["ious"])
    stats = {"n": len(ious)}
    if ious:
        stats.update({"mean": round(st.fmean(ious), 4), "median": round(st.median(ious), 4),
                      "p10": ious[max(0, -(-len(ious) // 10) - 1)], "min": ious[0]})
    return {"unit": "boxes: normal printed strings (gt) vs OCR line blocks with a bbox (pred)",
            "iou_threshold": IOU_THRESHOLD, "cover_threshold": COVER_THRESHOLD,
            "gt": n_gt, "pred": n_pred, "tp": tp, "fp": n_pred - tp, "fn": n_gt - tp,
            "precision": p, "recall": r, "f1": f1, "iou_matched": stats,
            "gt_coverage": _frac(s("gt_covered"), n_gt),
            "unmatched_gt": {k: sum(pg["unmatched_gt"][k] for pg in pages) for k in ("in_merged_block", "partial", "missed")},
            "unmatched_pred": {k: sum(pg["unmatched_pred"][k] for pg in pages)
                               for k in ("merged", "duplicate", "partial", "spurious")},
            "merged_blocks": s("merged_blocks"), "items_in_merged_blocks": s("items_in_merged_blocks"),
            "fragmented_items": sum(p.get("fragmented_items", 0) for p in pages),
            "fragment_blocks": sum(p.get("fragment_blocks", 0) for p in pages),
            "ignored_pred": s("ignored_pred"), "pred_without_box": s("pred_without_box"),
            "excluded_gt_special": s("excluded_gt_special")}
