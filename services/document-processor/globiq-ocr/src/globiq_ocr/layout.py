"""Lines and reading order (spec section 6)."""
from __future__ import annotations

import statistics

from .types import Box, Line, Word

# x median word height: a horizontal gap wider than this ends a line segment. Measured on the synthetic development
# split (docs/RELIABILITY_AUDIT.md): word spaces inside one printed string reach 0.97 word heights on degraded pages;
# table cells are ~1.5 apart. v0.7 used 2.5, which joined table cells into one block.
GAP_SPLIT = 1.2
# ... unless the page's own word spacing is wide: the threshold is then SPACE_FACTOR x the page's typical word space
# (25th percentile of the gaps between neighbouring words in a row, from at least MIN_GAPS gaps). Added after the
# v0.8 test-split run showed a widely spaced font (word spaces ~1.25 word heights) cut into single words. Neutral on
# the development split, where typical spaces are ~0.4 word heights (2.5 x 0.4 < 1.2).
SPACE_FACTOR = 2.5
SPACE_QUANTILE = 25
MIN_GAPS = 8


def _v_overlap(a: Box, b: Box) -> float:
    inter = min(a.y1, b.y1) - max(a.y0, b.y0)
    return inter / max(1.0, min(a.height, b.height))


def build_lines(words: list[Word], page: int, gap_split: float = GAP_SPLIT) -> list[Line]:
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
    for row in rows:
        row.sort(key=lambda w: w.box.x0)
    threshold = gap_split * med_h
    gaps = sorted(b.box.x0 - a.box.x1 for row in rows for a, b in zip(row, row[1:]) if b.box.x0 > a.box.x1)
    if len(gaps) >= MIN_GAPS:
        typical_space = gaps[min(len(gaps) - 1, int(len(gaps) * SPACE_QUANTILE / 100))]
        threshold = max(threshold, SPACE_FACTOR * typical_space)
    lines: list[Line] = []
    for row in rows:
        seg = [row[0]]
        for w in row[1:]:
            if w.box.x0 - seg[-1].box.x1 > threshold:
                lines.append(Line(seg, page))
                seg = [w]
            else:
                seg.append(w)
        lines.append(Line(seg, page))
    return lines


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
