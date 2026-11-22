"""Lines, reading order and label-to-value links (spec section 9, stage 6)."""
from __future__ import annotations

import statistics

from .types import Box, Line, Word

GAP_SPLIT = 2.5        # x median word heights: horizontal gap that ends a line segment
BELOW_MAX = 2.6        # x label height: how far below a label its value may sit
PARA_GAP = 1.2         # x median line height: vertical gap that separates blocks
GUTTER_MIN = 3.0       # x median line height: vertical whitespace that separates columns


def _v_overlap(a: Box, b: Box) -> float:
    inter = min(a.y1, b.y1) - max(a.y0, b.y0)
    return inter / max(1.0, min(a.height, b.height))


def build_lines(words: list[Word], page: int) -> list[Line]:
    if not words:
        return []
    med_h = statistics.median(w.box.height for w in words) or 1.0
    rows: list[list[Word]] = []
    for w in sorted(words, key=lambda w: w.box.center[1]):
        best, best_d = None, None
        for row in rows:
            cy = statistics.median(x.box.center[1] for x in row)
            rh = statistics.median(x.box.height for x in row)
            d = abs(w.box.center[1] - cy)
            # a row is defined by its typical words, so one tall word cannot pull two text rows together
            if d <= 0.5 * min(w.box.height, rh) and (best_d is None or d < best_d):
                best, best_d = row, d
        if best is None:
            rows.append([w])
        else:
            best.append(w)
    lines: list[Line] = []
    for row in rows:
        row.sort(key=lambda w: w.box.x0)
        seg = [row[0]]
        for w in row[1:]:
            if w.box.x0 - seg[-1].box.x1 > GAP_SPLIT * med_h:
                lines.append(Line(seg, page))
                seg = [w]
            else:
                seg.append(w)
        lines.append(Line(seg, page))
    return lines


def _gaps(intervals: list[tuple[float, float]]) -> list[tuple[float, float]]:
    """Empty spans between merged intervals, in order."""
    iv = sorted(intervals)
    gaps, end = [], iv[0][1]
    for a, b in iv[1:]:
        if a > end:
            gaps.append((end, a))
        end = max(end, b)
    return gaps


def _order(lines: list[Line], med_h: float) -> list[Line]:
    if len(lines) <= 1:
        return list(lines)
    # 1. blocks separated by large vertical gaps
    big = [g for g in _gaps([(l.box.y0, l.box.y1) for l in lines]) if g[1] - g[0] > PARA_GAP * med_h]
    if big:
        cuts = [(a + b) / 2 for a, b in big]
        bands: list[list[Line]] = [[] for _ in range(len(cuts) + 1)]
        for l in lines:
            bands[sum(l.box.center[1] > c for c in cuts)].append(l)
        return [x for band in bands for x in _order(band, med_h)]
    # 2. columns separated by a wide gutter
    gutters = [g for g in _gaps([(l.box.x0, l.box.x1) for l in lines]) if g[1] - g[0] >= GUTTER_MIN * med_h]
    if gutters:
        a, b = max(gutters, key=lambda g: g[1] - g[0])
        cut = (a + b) / 2
        left = [l for l in lines if l.box.center[0] < cut]
        right = [l for l in lines if l.box.center[0] >= cut]
        if left and right:
            return _order(left, med_h) + _order(right, med_h)
    # 3. rows, left to right
    rows = sorted(lines, key=lambda l: l.box.center[1])
    out, cur = [], [rows[0]]
    for l in rows[1:]:
        if _v_overlap(Box.union_of([c.box for c in cur]), l.box) >= 0.5:
            cur.append(l)
        else:
            out += sorted(cur, key=lambda l: l.box.x0)
            cur = [l]
    return out + sorted(cur, key=lambda l: l.box.x0)


def reading_order(lines: list[Line], atomic_regions: list[Box] | None = None) -> list[Line]:
    """Order lines for reading. Lines inside `atomic_regions` (tables) are read row by row."""
    if not lines:
        return []
    med_h = statistics.median(l.box.height for l in lines) or 1.0
    regions = atomic_regions or []
    free = [l for l in lines if not any(l.box.coverage_by(r) > 0.5 for r in regions)]
    blocks: list[tuple[float, list[Line]]] = []
    taken: set[int] = set()
    for r in regions:
        inside = [l for l in lines if l.box.coverage_by(r) > 0.5 and id(l) not in taken]
        taken.update(id(l) for l in inside)
        if inside:
            blocks.append((r.y0, sorted(inside, key=lambda l: (round(l.box.center[1] / med_h), l.box.x0))))
    ordered_free = _order(free, med_h)
    if not blocks:
        return ordered_free
    out: list[Line] = []
    blocks.sort(key=lambda b: b[0])
    for l in ordered_free:
        while blocks and blocks[0][0] <= l.box.y0:
            out += blocks.pop(0)[1]
        out.append(l)
    for _, b in blocks:
        out += b
    return out


def row_order(lines: list[Line]) -> list[Line]:
    """Reading order: visual rows top to bottom (lines overlapping vertically by half a line form a row),
    left to right within a row. No columns, tables or fields are inferred."""
    if not lines:
        return []
    rows = sorted(lines, key=lambda l: l.box.center[1])
    out, cur = [], [rows[0]]
    for l in rows[1:]:
        ref = Box.union_of([c.box for c in cur])
        if _v_overlap(ref, l.box) >= 0.5:
            cur.append(l)
        else:
            out += sorted(cur, key=lambda l: l.box.x0)
            cur = [l]
    return out + sorted(cur, key=lambda l: l.box.x0)


def same_row(line: Line, lines: list[Line]) -> list[Line]:
    return sorted([l for l in lines if _v_overlap(l.box, line.box) >= 0.5], key=lambda l: l.box.x0)


def _overlaps_any(box: Box, boxes: list[Box]) -> bool:
    return any(box.intersection(b) > 0.3 * min(box.area, b.area) for b in boxes)


def find_value_for_label(label: Box, line: Line, lines: list[Line],
                         label_boxes: list[Box] | None = None) -> list[tuple[str, list[Word], str]]:
    """Value candidates for a label located at `label` inside `line`.

    Returns (text, words, link) with link in {"same_line", "between", "below"}; [] when no value.
    `label_boxes` are all label hits on the page, so a neighbouring label is never taken as a value.
    """
    others = [b for b in (label_boxes or []) if b.iou(label) < 0.5]
    has_colon = any(w.text.endswith(":") for w in line.words if w.box.coverage_by(label) > 0.5)
    # words after the label on the same segment, up to the next label
    after: list[Word] = []
    for w in line.words:
        if w.box.x0 < label.x1 - 2:
            continue
        if _overlaps_any(w.box, others):
            break
        after.append(w)
    if after:
        return [(" ".join(w.text for w in after), after, "same_line")]
    # next segment to the right on the same row
    row = [l for l in same_row(line, lines) if l.box.x0 >= label.x1 - 2 and l is not line]
    if row:
        seg = row[0]
        if not _overlaps_any(seg.box, others):
            nxt = row[1] if len(row) > 1 else None
            if nxt is not None and _overlaps_any(nxt.box, others) and not has_colon:
                gap_left = seg.box.x0 - label.x1
                gap_right = nxt.box.x0 - seg.box.x1
                nxt_has_value = len(row) > 2 and not _overlaps_any(row[2].box, others)
                if not nxt_has_value and gap_left >= 0.5 * gap_right:
                    return [(seg.text, seg.words, "between")]
            return [(seg.text, seg.words, "same_line")]
    # first line below, roughly aligned with the label
    h = max(label.height, 1.0)
    below = [l for l in lines
             if l.box.y0 >= label.y1 - 0.2 * h and l.box.y0 - label.y1 <= BELOW_MAX * h
             and l.box.x0 < label.x1 + h and l.box.x1 > label.x0 - h and l is not line]
    if below:
        first = min(below, key=lambda l: l.box.y0)
        if _overlaps_any(first.box, others):
            return []
        return [(first.text, first.words, "below")]
    return []
