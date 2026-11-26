"""Evaluation metrics (spec section 11).

Units used in this module
- character / word: edit operations over the reference length (counts are kept, rates are computed at the end).
- block: one line returned by the OCR (`blocks[]` in the handoff 0.1 response).
- item: one string printed on the synthetic page (ground truth). Items under a stamp (`occluded`) or cut by the page
  edge (`cut`) are "special": they are left out of the text references and reported separately, never dropped silently.

Legacy keys (`line_cer`, `order_cer`, `order_wer`, `text_coverage`, `block_exact`, `box_iou50`, `low_conf`) are kept so
existing reports and the CLI keep working. Their definitions, and how the new keys differ, are in
docs/EVALUATION_METRICS.md.
"""
from __future__ import annotations

import re as _re
import statistics as _st
import unicodedata as _ud
from dataclasses import dataclass

# ---------------------------------------------------------------- edit distance


def edit_distance(a, b) -> int:
    """Levenshtein distance over sequences (characters or words): insertions, deletions, substitutions, cost 1 each."""
    if len(a) < len(b):
        a, b = b, a
    prev = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        cur = [i]
        for j, y in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (x != y)))
        prev = cur
    return prev[-1]


@dataclass(frozen=True)
class ErrorCount:
    """Edit operations against a reference. `rate` is None when the reference is empty (the rate is undefined there;
    the insertions are still counted in `edits` and add to any aggregate numerator)."""
    edits: int
    ref_len: int
    hyp_len: int

    @property
    def rate(self) -> float | None:
        return self.edits / self.ref_len if self.ref_len else None

    def __add__(self, other: "ErrorCount") -> "ErrorCount":
        return ErrorCount(self.edits + other.edits, self.ref_len + other.ref_len, self.hyp_len + other.hyp_len)

    def as_dict(self) -> dict:
        return {"edits": self.edits, "ref_len": self.ref_len}


ZERO = ErrorCount(0, 0, 0)

# ---------------------------------------------------------------- normalization

WS_MODES = ("keep", "collapse", "remove")


def normalize_whitespace(s: str | None, mode: str = "collapse") -> str:
    """keep: unchanged. collapse: every run of Unicode whitespace becomes one space, ends stripped. remove: no whitespace."""
    if mode not in WS_MODES:
        raise ValueError(f"whitespace mode must be one of {WS_MODES}, got {mode!r}")
    s = s or ""
    if mode == "keep":
        return s
    if mode == "remove":
        return _re.sub(r"\s+", "", s)
    return _re.sub(r"\s+", " ", s).strip()


# Normalized WER: exactly these operations, in this order. Nothing else is changed: case, digits, decimal and thousands
# separators, currency codes and symbols, '-', '/', '#' and spaces inside a value all stay as printed.
NORMALIZED_WER_OPS = (
    "Unicode NFKC (full-width and compatibility forms to their plain equivalents)",
    "split on whitespace",
    "remove trailing ':' from a token (label colon: 'EXPORTER:' -> 'EXPORTER')",
    "drop tokens made only of . : ; , | or the middle dot (punctuation debris such as a lone '.')",
)
_DEBRIS = _re.compile(r"[.:;,|·]+")


def tokenize(s: str | None, normalized: bool = False) -> list[str]:
    """Raw: whitespace tokens. Normalized: the NORMALIZED_WER_OPS above."""
    if not normalized:
        return (s or "").split()
    out = []
    for t in _ud.normalize("NFKC", s or "").split():
        t = t.rstrip(":")
        if t and not _DEBRIS.fullmatch(t):
            out.append(t)
    return out


def char_errors(ref: str | None, hyp: str | None, whitespace: str = "collapse") -> ErrorCount:
    """Character edits after the same whitespace mode is applied to both strings; the denominator is the length of the
    reference after that mode, so numerator and denominator count the same characters."""
    r, h = normalize_whitespace(ref, whitespace), normalize_whitespace(hyp, whitespace)
    return ErrorCount(edit_distance(r, h), len(r), len(h))


def word_errors(ref: str | None, hyp: str | None, normalized: bool = False) -> ErrorCount:
    r, h = tokenize(ref, normalized), tokenize(hyp, normalized)
    return ErrorCount(edit_distance(r, h), len(r), len(h))


def cer(ref: str, hyp: str) -> float:
    """Legacy scalar CER on the raw strings. Empty reference: 0.0 if the hypothesis is empty too, else 1.0 (a
    convention, not a rate; aggregates in this module use `char_errors` counts instead)."""
    if not ref:
        return 0.0 if not hyp else 1.0
    return edit_distance(ref, hyp) / len(ref)


def wer(ref: str, hyp: str) -> float:
    """Legacy scalar WER on whitespace tokens, same empty-reference convention as `cer`."""
    r, h = ref.split(), hyp.split()
    if not r:
        return 0.0 if not h else 1.0
    return edit_distance(r, h) / len(r)


# ---------------------------------------------------------------- OCR page scoring

CONF_BANDS = [(0, 50), (50, 70), (70, 80), (80, 90), (90, 95), (95, 101)]


def _ws(s: str | None) -> str:
    return normalize_whitespace(s, "collapse")


def _iou(a, b) -> float:
    ix = min(a[2], b[2]) - max(a[0], b[0])
    iy = min(a[3], b[3]) - max(a[1], b[1])
    if ix <= 0 or iy <= 0:
        return 0.0
    inter = ix * iy
    u = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter
    return inter / u if u > 0 else 0.0


def _contains(block, item) -> bool:
    """Text attribution rule: the item's center lies inside the block, padded by 0.3 x the item height."""
    cx, cy = (item[0] + item[2]) / 2, (item[1] + item[3]) / 2
    pad = 0.3 * (item[3] - item[1])
    return block[0] - pad <= cx <= block[2] + pad and block[1] - pad <= cy <= block[3] + pad


def _special(it: dict) -> bool:
    return bool(it.get("occluded") or it.get("cut"))


def _row_order(items: list[dict]) -> list[int]:
    """Indices of the printed strings in visual row order of the upright page (the order a reader follows)."""
    def box(i):
        return i.get("upright_px", i["box_px"])
    rows: list[list[dict]] = []
    for k, it in sorted(enumerate(items), key=lambda ki: (box(ki[1])[1] + box(ki[1])[3]) / 2):
        cy = (box(it)[1] + box(it)[3]) / 2
        h = box(it)[3] - box(it)[1]
        for row in rows:
            rcy = _st.median((box(r)[1] + box(r)[3]) / 2 for _, r in row)
            rh = _st.median(box(r)[3] - box(r)[1] for _, r in row)
            if abs(cy - rcy) <= 0.5 * min(h, rh):
                row.append((k, it))
                break
        else:
            rows.append([(k, it)])
    rows.sort(key=lambda r: _st.median((box(i)[1] + box(i)[3]) / 2 for _, i in r))
    return [k for r in rows for k, _ in sorted(r, key=lambda ki: box(ki[1])[0])]


def _row_order_text(items: list[dict]) -> str:
    """Printed strings in visual row order of the upright page (the order a reader of the document follows)."""
    return " ".join(items[k]["text"] for k in _row_order(items))


def _assign(blocks: list[dict], items: list[dict]) -> dict[int, int]:
    """item index -> block index: among blocks satisfying `_contains`, the one with the highest IoU (unchanged rule)."""
    owner = {}
    for k, it in enumerate(items):
        best, best_v = None, 0.0
        for j, b in enumerate(blocks):
            if b["bbox"] and _contains(b["bbox"], it["box_px"]):
                v = _iou(b["bbox"], it["box_px"]) + 0.01
                if v > best_v:
                    best, best_v = j, v
        if best is not None:
            owner[k] = best
    return owner


def score_page(page: dict, items: list[dict], fields: list[dict] | None = None) -> dict:
    """Compare one response page with the strings actually printed on it.

    `fields`: optional critical-field references for this page ({name, value, item_index, category}); see fields.py.
    """
    from .confusion import char_ops, merge_pairs, pairs_from_ops, to_list
    from .detection import score_detection
    from .fields import score_fields

    normal_idx = [k for k, it in enumerate(items) if not _special(it)]
    normal_set = set(normal_idx)
    special = [it for it in items if _special(it)]
    blocks = list(page.get("blocks", []))
    owner = _assign(blocks, items)
    assigned: dict[int, list[int]] = {}
    for k, j in owner.items():
        assigned.setdefault(j, []).append(k)

    # ---- legacy line CER (kept unchanged; its denominator leaves out the separators the numerator can count)
    errors = 0
    ref_chars = sum(len(items[k]["text"]) for k in normal_idx)
    n_cov = sum(1 for k in normal_idx if k in owner)
    errors += sum(len(items[k]["text"]) for k in normal_idx if k not in owner)
    # ---- new line CER: one unit per block (its normal items joined by a space) or per unattributed item
    lc, ln = ZERO, ZERO
    matched, char_pairs = 0, []  # character alignment over the same line units as `lc`
    for k in normal_idx:
        if k not in owner:
            lc += char_errors(items[k]["text"], "", "collapse")
            ln += char_errors(items[k]["text"], "", "remove")
            char_pairs.append(pairs_from_ops(char_ops(_ws(items[k]["text"]), "")))
    rec = {"blocks": len(blocks), "exact": 0, "scored_blocks": 0, "spurious_blocks": 0, "box_iou50": 0, "box_n": 0,
           "flag": {"flagged_wrong": 0, "flagged_right": 0, "unflagged_wrong": 0, "unflagged_right": 0},
           "spurious_flag": {"flagged": 0, "unflagged": 0},
           "bands": {f"{lo}-{min(hi, 100)}": [0, 0] for lo, hi in CONF_BANDS},
           "occluded_items": sum(1 for i in items if i.get("occluded")),
           "occluded_items_flagged": 0}
    block_refs: dict[int, tuple[str, dict[int, int]]] = {}
    for j, b in enumerate(blocks):
        ks = assigned.get(j, [])
        nks = [k for k in ks if k in normal_set]
        flagged = "low_confidence" in b["quality_flags"]
        if not ks:
            near_special = any(b["bbox"] and _iou(b["bbox"], s["box_px"]) > 0 for s in special)
            if not near_special and _ws(b["text"]):
                errors += len(_ws(b["text"]))
                lc += char_errors("", b["text"], "collapse")
                ln += char_errors("", b["text"], "remove")
                char_pairs.append(pairs_from_ops(char_ops("", _ws(b["text"]))))
                rec["spurious_blocks"] += 1
                rec["spurious_flag"]["flagged" if flagged else "unflagged"] += 1
            continue
        if any(items[k].get("occluded") for k in ks) and "occluded" in b["quality_flags"]:
            rec["occluded_items_flagged"] += sum(1 for k in ks if items[k].get("occluded"))
        if not nks:
            continue
        ordered = sorted(nks, key=lambda k: items[k].get("upright_px", items[k]["box_px"])[0])
        ref = " ".join(items[k]["text"] for k in ordered)
        hyp = b["text"]
        errors += edit_distance(_ws(ref), _ws(hyp))
        lc += char_errors(ref, hyp, "collapse")
        ln += char_errors(ref, hyp, "remove")
        if _ws(ref) == _ws(hyp):
            matched += len(_ws(ref))
        else:
            ops = char_ops(_ws(ref), _ws(hyp))
            matched += sum(op == "M" for op, _, _ in ops)
            char_pairs.append(pairs_from_ops(ops))
        offsets, pos, parts = {}, 0, []
        for k in ordered:
            t = _ws(items[k]["text"])
            offsets[k] = pos
            parts.append(t)
            pos += len(t) + 1
        block_refs[j] = (" ".join(parts), offsets)
        ok = _ws(ref) == _ws(hyp)
        rec["scored_blocks"] += 1
        rec["exact"] += ok
        if len(ks) == 1 and b["bbox"]:
            rec["box_n"] += 1
            rec["box_iou50"] += _iou(b["bbox"], items[ks[0]]["box_px"]) >= 0.5
        rec["flag"][("flagged_" if flagged else "unflagged_") + ("right" if ok else "wrong")] += 1
        if b["confidence"] is not None:
            for lo, hi in CONF_BANDS:
                if lo <= b["confidence"] < hi:
                    band = rec["bands"][f"{lo}-{min(hi, 100)}"]
                    band[0] += 1
                    band[1] += ok
    normal = [items[k] for k in normal_idx]
    ref_text = _ws(_row_order_text(normal))
    hyp_text = _ws(" ".join(b["text"] for b in sorted(blocks, key=lambda b: b["reading_order"])))
    oc = char_errors(ref_text, hyp_text, "collapse")
    ow, own = word_errors(ref_text, hyp_text), word_errors(ref_text, hyp_text, normalized=True)
    rec.update({"ref_chars": ref_chars, "errors": errors, "items": len(normal), "items_covered": n_cov,
                "order_cer": cer(ref_text, hyp_text), "order_wer": wer(ref_text, hyp_text),
                "ref_words": len(ref_text.split()), "status": page["status"],
                "flags": page.get("quality_flags", []),
                "special_items": len(special),
                "exact_page": bool(normal) and oc.edits == 0,
                "chars": _char_record(matched, merge_pairs(char_pairs), to_list),
                "text": {"chars_collapse": lc.as_dict(), "chars_nospace": ln.as_dict(), "order_chars": oc.as_dict(),
                         "order_words_raw": ow.as_dict(), "order_words_normalized": own.as_dict()},
                "detection": score_detection(blocks, items)})
    # reading order: consecutive strings (visual row order) held by different blocks must come in block order
    pos = [b["reading_order"] for b in blocks]
    seq = [owner[normal_idx[k]] for k in _row_order(normal) if normal_idx[k] in owner]
    pairs = [(a, b) for a, b in zip(seq, seq[1:]) if a != b]
    rec["reading_order"] = {"pairs": len(pairs), "correct": sum(pos[a] < pos[b] for a, b in pairs)}
    if fields is not None:
        owner_normal = {k: j for k, j in owner.items() if k in normal_set}
        rec["fields"] = score_fields(fields, items, blocks, owner_normal, block_refs, page.get("quality_flags") or ())
    return rec


def _char_record(matched: int, pairs: dict, to_list) -> dict:
    return {"matched": matched,
            "sub": sum(n for (r, h), n in pairs.items() if r and h),
            "del": sum(n for (r, h), n in pairs.items() if r and not h),
            "ins": sum(n for (r, h), n in pairs.items() if h and not r),
            "pairs": to_list(pairs)}


# ---------------------------------------------------------------- aggregation


def _r(a, b):
    return round(a / b, 4) if b else None


def frac(n: int, of: int) -> dict:
    """A rate that carries its numerator and denominator."""
    return {"n": n, "of": of, "rate": _r(n, of)}


def f1_score(p: float | None, r: float | None) -> float | None:
    if p is None or r is None or p + r == 0:
        return None if p is None or r is None else 0.0
    return round(2 * p * r / (p + r), 4)


def confusion(tp: int, fp: int, fn: int, tn: int) -> dict:
    """Warning metrics; the positive class is 'output is wrong'."""
    p, r = frac(tp, tp + fp), frac(tp, tp + fn)
    return {"tp": tp, "fp": fp, "fn": fn, "tn": tn, "precision": p, "recall": r,
            "f1": f1_score(p["rate"], r["rate"]), "fnr": frac(fn, tp + fn)}


def _sum_counts(pages: list[dict], key: str) -> dict:
    e = sum(p["text"][key]["edits"] for p in pages)
    n = sum(p["text"][key]["ref_len"] for p in pages)
    return {"edits": e, "ref_len": n, "rate": _r(e, n)}


def summarize(pages: list[dict]) -> dict:
    """Aggregate page scores (only pages that have printed text). Rates are sums of counts over sums of denominators."""
    from .detection import summarize_detection
    from .fields import summarize_fields

    tp = [p for p in pages if p.get("ref_chars")]
    out = {"pages": len(tp)}
    out["line_cer"] = _r(sum(p["errors"] for p in tp), sum(p["ref_chars"] for p in tp))
    out["line_cer_counts"] = {"edits": sum(p["errors"] for p in tp), "ref_len": sum(p["ref_chars"] for p in tp),
                              "rate": out["line_cer"]}
    new = [p for p in tp if "text" in p]
    if new:
        out["text"] = {k: _sum_counts(new, k) for k in ("chars_collapse", "chars_nospace", "order_chars",
                                                        "order_words_raw", "order_words_normalized")}
        out["order_cer"] = out["text"]["order_chars"]["rate"]
        ro = [p["reading_order"] for p in tp if "reading_order" in p]
        out["reading_order"] = frac(sum(r["correct"] for r in ro), sum(r["pairs"] for r in ro))
        out["order_wer"] = out["text"]["order_words_raw"]["rate"]
    else:  # page records from an older run
        out["order_cer"] = _r(sum(p["order_cer"] * p["ref_chars"] for p in tp), sum(p["ref_chars"] for p in tp))
        out["order_wer"] = _r(sum(p["order_wer"] * p["ref_words"] for p in tp), sum(p["ref_words"] for p in tp))
    out["text_coverage"] = _r(sum(p["items_covered"] for p in tp), sum(p["items"] for p in tp))
    out["block_exact"] = _r(sum(p["exact"] for p in tp), sum(p["scored_blocks"] for p in tp))
    out["box_iou50"] = _r(sum(p["box_iou50"] for p in tp), sum(p["box_n"] for p in tp))
    out["box_iou50_counts"] = frac(sum(p["box_iou50"] for p in tp), sum(p["box_n"] for p in tp))
    out["spurious_blocks"] = sum(p["spurious_blocks"] for p in tp)
    out["counts"] = {"items": sum(p["items"] for p in tp), "items_covered": sum(p["items_covered"] for p in tp),
                     "special_items": sum(p.get("special_items", 0) for p in tp),
                     "scored_blocks": sum(p["scored_blocks"] for p in tp), "exact_blocks": sum(p["exact"] for p in tp),
                     "blocks": sum(p["blocks"] for p in tp)}
    f = {k: sum(p["flag"][k] for p in tp) for k in tp[0]["flag"]} if tp else {}
    if f:
        wrong = f["flagged_wrong"] + f["unflagged_wrong"]
        flagged = f["flagged_wrong"] + f["flagged_right"]
        out["low_conf"] = {**f, "share_flagged": _r(flagged, flagged + f["unflagged_right"] + f["unflagged_wrong"]),
                           "errors_caught": _r(f["flagged_wrong"], wrong),
                           "flag_precision": _r(f["flagged_wrong"], flagged),
                           "wrong_unflagged": f["unflagged_wrong"]}
        sf = {k: sum(p.get("spurious_flag", {}).get(k, 0) for p in tp) for k in ("flagged", "unflagged")}
        block = confusion(f["flagged_wrong"], f["flagged_right"], f["unflagged_wrong"], f["unflagged_right"])
        out["warning"] = {"block": block, "spurious_blocks": sf,
                          "block_with_spurious": confusion(f["flagged_wrong"] + sf["flagged"], f["flagged_right"],
                                                           f["unflagged_wrong"] + sf["unflagged"], f["unflagged_right"])}
    bands = {}
    for p in tp:
        for k, (n, ok) in p["bands"].items():
            bands.setdefault(k, [0, 0])
            bands[k][0] += n
            bands[k][1] += ok
    out["confidence_bands"] = {k: {"blocks": n, "exact": _r(ok, n), "exact_n": ok} for k, (n, ok) in bands.items()}
    occ = sum(p["occluded_items"] for p in tp)
    out["occluded_items_flagged"] = _r(sum(p["occluded_items_flagged"] for p in tp), occ)
    out["occluded_items_flagged_counts"] = frac(sum(p["occluded_items_flagged"] for p in tp), occ)
    ch = [p for p in tp if "chars" in p and "text" in p]
    if ch:
        from .confusion import from_list, merge_pairs, summarize_confusion
        matched = sum(p["chars"]["matched"] for p in ch)
        out["character_accuracy"] = frac(matched, sum(p["text"]["chars_collapse"]["ref_len"] for p in ch))
        out["exact_pages"] = frac(sum(1 for p in ch if p.get("exact_page")), len(ch))
        out["confusion"] = summarize_confusion(merge_pairs(from_list(p["chars"]["pairs"]) for p in ch), matched)
        out["_confusion_pairs"] = [[r, h, n] for (r, h), n in
                                   merge_pairs(from_list(p["chars"]["pairs"]) for p in ch).items()]
    dets = [p["detection"] for p in tp if "detection" in p]
    if dets:
        out["detection"] = summarize_detection(dets)
    flds = [p["fields"] for p in tp if "fields" in p]
    if flds:
        out["fields"] = summarize_fields(flds)
    return out
