"""Character-level alignment and confusion analysis for OCR output.

Alignment: Levenshtein (unit costs) between the reference text and the OCR text of one line unit, with whitespace runs
collapsed to one space on both sides (the same units and normalization as the primary line CER, metrics.py). One
optimal path is taken by backtracking with a fixed preference: match/substitution, then deletion, then insertion.
Each step is one of
  M  match          reference character read correctly
  S  substitution   reference character `actual` read as `predicted`
  D  deletion       reference character missing from the OCR text (predicted = EPS)
  I  insertion      OCR character with no reference character (actual = EPS)
The number of S + D + I steps equals the edit distance, so the totals agree with the line CER numerator.

Where several optimal paths exist the preference decides which edit is reported; totals do not change, but an
individual pair may be attributed differently (e.g. 'ab'->'b' is reported as a deletion of 'a').
"""
from __future__ import annotations

EPS = "∅"      # empty side of an insertion or deletion
SPACE = "␠"    # a space character, shown visibly
LOOKALIKES = [("O", "0"), ("I", "1"), ("l", "1"), ("S", "5"), ("B", "8"), ("Z", "2"), ("G", "6"), (",", "."),
              ("$", "5")]


def char_ops(ref: str, hyp: str) -> list[tuple[str, str, str]]:
    n, m = len(ref), len(hyp)
    d = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n + 1):
        d[i][0] = i
    for j in range(m + 1):
        d[0][j] = j
    for i in range(1, n + 1):
        ri, row, prev = ref[i - 1], d[i], d[i - 1]
        for j in range(1, m + 1):
            row[j] = min(prev[j - 1] + (ri != hyp[j - 1]), prev[j] + 1, row[j - 1] + 1)
    ops, i, j = [], n, m
    while i or j:
        if i and j and d[i][j] == d[i - 1][j - 1] + (ref[i - 1] != hyp[j - 1]):
            ops.append(("M" if ref[i - 1] == hyp[j - 1] else "S", ref[i - 1], hyp[j - 1]))
            i, j = i - 1, j - 1
        elif i and d[i][j] == d[i - 1][j] + 1:
            ops.append(("D", ref[i - 1], ""))
            i -= 1
        else:
            ops.append(("I", "", hyp[j - 1]))
            j -= 1
    return ops[::-1]


def pairs_from_ops(ops) -> dict[tuple[str, str], int]:
    """Error pairs (actual, predicted) -> count; '' marks the empty side. Matches are not included."""
    out: dict[tuple[str, str], int] = {}
    for op, r, h in ops:
        if op != "M":
            out[(r, h)] = out.get((r, h), 0) + 1
    return out


def merge_pairs(many) -> dict[tuple[str, str], int]:
    out: dict[tuple[str, str], int] = {}
    for p in many:
        for k, v in p.items():
            out[k] = out.get(k, 0) + v
    return out


def to_list(pairs: dict) -> list[list]:
    """JSON-friendly [[actual, predicted, count], ...]."""
    return [[r, h, n] for (r, h), n in sorted(pairs.items(), key=lambda kv: (-kv[1], kv[0]))]


def from_list(rows) -> dict[tuple[str, str], int]:
    return {(r, h): n for r, h, n in rows}


def show(c: str) -> str:
    if c == "":
        return EPS
    return SPACE if c == " " else c


def summarize_confusion(pairs: dict, matched: int, top: int = 25) -> dict:
    sub = sum(n for (r, h), n in pairs.items() if r and h)
    dele = sum(n for (r, h), n in pairs.items() if r and not h)
    ins = sum(n for (r, h), n in pairs.items() if h and not r)
    errors = sub + dele + ins
    ranked = sorted(pairs.items(), key=lambda kv: (-kv[1], kv[0]))
    rows = [{"actual": show(r), "predicted": show(h), "count": n,
             "share_of_errors": round(n / errors, 4) if errors else None,
             "share_of_substitutions": round(n / sub, 4) if (r and h and sub) else None} for (r, h), n in ranked[:top]]
    look = {f"{a}/{b}": {f"{a}->{b}": pairs.get((a, b), 0), f"{b}->{a}": pairs.get((b, a), 0)} for a, b in LOOKALIKES}
    return {"unit": "characters of line units (whitespace collapsed); see confusion.py for the alignment rule",
            "matched": matched, "substitutions": sub, "deletions": dele, "insertions": ins, "errors": errors,
            "distinct_pairs": len(pairs), "top_pairs": rows, "lookalike": look}


def confusion_matrix(pairs: dict, size: int = 15) -> dict:
    """Square matrix over the characters most involved in substitutions, plus EPS for deletions/insertions.
    Rows = actual, columns = predicted. Diagonal (correct reads) is not counted here and stays 0."""
    weight: dict[str, int] = {}
    for (r, h), n in pairs.items():
        if r and h:
            weight[r] = weight.get(r, 0) + n
            weight[h] = weight.get(h, 0) + n
    labels = [c for c, _ in sorted(weight.items(), key=lambda kv: (-kv[1], kv[0]))[:size]]
    idx = {c: k for k, c in enumerate(labels)}
    shown = [show(c) for c in labels]
    has_eps = any((r in idx and not h) or (h in idx and not r) for (r, h) in pairs)
    if has_eps:
        shown.append(EPS)
    k = len(shown)
    counts = [[0] * k for _ in range(k)]
    for (r, h), n in pairs.items():
        i = idx.get(r, k - 1 if has_eps and not r else None)
        j = idx.get(h, k - 1 if has_eps and not h else None)
        if i is not None and j is not None and not (not r and not h):
            counts[i][j] += n
    return {"labels": shown, "counts": counts, "rows": "actual", "columns": "predicted"}
