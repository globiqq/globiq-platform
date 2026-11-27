"""Field-level transcription metrics for critical trade-document values.

What this measures: under handoff 0.1 the OCR side returns lines, not fields (field extraction is the NLP side's job).
So this is *value transcription*, not field extraction: for every field the synthetic generator printed (invoice number,
PO number, IBAN, amounts, quantities, dates, currency, ...), did the OCR line that covers the printed string reproduce
the value exactly?

- The reference values come from the generator's truth file (`_base/<doc>.truth.json`, `fields`), which records the
  value and its box. Each value is mapped to the printed item that carries it (same box, or the labelled string that
  contains it, e.g. 'B/L No: MAEU7345'). Degradation keeps item order, so the index is valid on the damaged page too.
  No label is changed.
- Outcomes (every reference field gets exactly one, none leaves the denominator):
  correct      the value is reproduced character for character (after collapsing runs of whitespace);
  incorrect    a covering line exists but the value differs in any way (one digit, a decimal separator, a currency
               symbol, O for 0, an added space inside the value); `whitespace_only` counts the incorrect values that
               differ only by spaces;
  missing      no returned line covers the printed string;
  not_visible  the printed string is under a stamp or cut by the page edge.
- The value is located inside the line by a character alignment between the line's reference text and the OCR text,
  then widened to whole whitespace-delimited tokens (so 'INV-12' for 'INV-1' is caught). A look-alike value elsewhere
  on the same line cannot be credited.
"""
from __future__ import annotations

from .metrics import edit_distance
from .trade_fields import FIELDS

_KIND_CATEGORY = {"code": "identifier", "iban": "identifier", "swift": "identifier", "container": "identifier",
                  "hs": "identifier", "amount": "amount", "number": "quantity", "weight": "quantity", "date": "date",
                  "currency": "currency"}
# table columns recorded as fields that are not in the field dictionary
_COLUMN_CATEGORY = {"item_code": "identifier", "amount": "amount"}
CRITICAL = ("identifier", "amount", "quantity", "date", "currency")


def base_name(name: str) -> str:
    return name.split("#", 1)[0]


def category_of(name: str) -> str:
    b = base_name(name)
    if b in FIELDS:
        return _KIND_CATEGORY.get(FIELDS[b].kind, "other")
    return _COLUMN_CATEGORY.get(b, "other")


def _ws(s: str | None) -> str:
    return " ".join((s or "").split())


def _inside(f, i, tol=1.0) -> bool:
    return f[0] >= i[0] - tol and f[1] >= i[1] - tol and f[2] <= i[2] + tol and f[3] <= i[3] + tol


def field_refs_for_document(base: dict) -> tuple[dict[int, list[dict]], int]:
    """page_number (1-based) -> field references; also the number of printed values that could not be mapped."""
    refs: dict[int, list[dict]] = {}
    unmapped = 0
    for name, v in base.get("fields", {}).items():
        if v.get("raw_text") is None or v.get("box_px") is None or v.get("page") is None:
            continue
        items = base["items"][v["page"]] if v["page"] < len(base["items"]) else []
        idx = next((k for k, it in enumerate(items) if it["box_px"] == v["box_px"] and it["text"] == v["raw_text"]), None)
        if idx is None:
            idx = next((k for k, it in enumerate(items)
                        if _ws(v["raw_text"]) in _ws(it["text"]) and _inside(v["box_px"], it["box_px"])), None)
        if idx is None:
            unmapped += 1
            continue
        refs.setdefault(v["page"] + 1, []).append(
            {"name": name, "value": v["raw_text"], "item_index": idx, "category": category_of(name)})
    return refs, unmapped


def align(ref: str, hyp: str) -> list[tuple[int, int]]:
    """For each reference character, the hyp span [j0, j1) it is aligned to (empty span if deleted)."""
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
            ops.append("M")
            i, j = i - 1, j - 1
        elif i and d[i][j] == d[i - 1][j] + 1:
            ops.append("D")
            i -= 1
        else:
            ops.append("I")
            j -= 1
    out, i, j = [], 0, 0
    for op in reversed(ops):
        if op == "M":
            out.append((j, j + 1))
            i, j = i + 1, j + 1
        elif op == "D":
            out.append((j, j))
            i += 1
        else:
            j += 1
    return out


def score_field_value(ref: str, hyp: str, s: int, e: int, al: list | None = None) -> tuple[str, str]:
    """Outcome ('correct' | 'incorrect') and the OCR text found for ref[s:e]. `ref` and `hyp` are whitespace-collapsed."""
    want = ref[s:e]
    if ref == hyp:
        return "correct", want
    al = al if al is not None else align(ref, hyp)
    start, end = al[s][0], al[e - 1][1]
    if s == 0 or ref[s - 1] == " ":
        while start > 0 and hyp[start - 1] != " ":
            start -= 1
    if e == len(ref) or ref[e] == " ":
        while end < len(hyp) and hyp[end] != " ":
            end += 1
    got = hyp[start:end].strip()
    return ("correct" if got == want else "incorrect"), got


def _empty_counts() -> dict:
    return {"n": 0, "correct": 0, "incorrect": 0, "whitespace_only": 0, "missing": 0, "not_visible": 0,
            "char_edits": 0, "char_ref": 0, "warn": {"tp": 0, "fp": 0, "fn": 0, "tn": 0}}


def _validation_hook(c: dict, f: dict, got: str | None, flagged: bool | None, visible: bool, wrong: bool) -> None:
    """Field-type validation outcome (critical fields only); see validation_eval.py."""
    from . import validation_eval as ve
    if f["category"] not in CRITICAL or base_name(f["name"]) not in ve.VALIDATOR_TYPE:
        return
    c.setdefault("validation", ve.empty())
    ve.record(c["validation"], ve.outcome(f["name"], f["value"], got, flagged, visible), wrong, flagged)


def _decision_hook(c: dict, f: dict, got: str | None, block: dict | None, page_flags, wrong: bool,
                   column=(), inputs: list | None = None, consistency: dict | None = None) -> str | None:
    """Review decision for a visible critical value (review_eval.py); returns the 'convention' decision.
    `column`: the other values of the same field on the page, as OCR read them (v0.9 column context)."""
    from . import review_eval as rv
    from .validation_eval import VALIDATOR_TYPE
    if f["category"] not in CRITICAL or base_name(f["name"]) not in VALIDATOR_TYPE:
        return None
    c.setdefault("decision", rv.empty())
    d, why = rv.decide_full(f["name"], got, block, page_flags, ref=f["value"], column=column, consistency=consistency)
    rv.record(c["decision"], d, wrong)
    rv.record_reasons(c.setdefault("decision_reasons", {}), d, why, wrong)
    if inputs is not None:
        inputs.append({"name": f["name"], "ref": f["value"], "got": got, "wrong": wrong, "column": list(column),
                       "confidence": None if block is None else block.get("confidence"),
                       "quality_flags": [] if block is None else list(block.get("quality_flags") or []),
                       "page_flags": list(page_flags or []), "decision": d,
                       "consistency": {k: list(v) for k, v in (consistency or {}).items()}})
    return d["convention"]


def _deferred_decisions(pending: list, page_flags, all_names=()) -> list | None:
    """Decide every pending value once all values of the page are known, so each sees its column."""
    from . import review_eval as rv
    columns: dict[str, list] = {}
    for c, f, got, block, wrong, err in pending:
        if got is not None:
            columns.setdefault(base_name(f["name"]), []).append((f["name"], got))
    inputs = [] if rv.RECORD_INPUTS else None
    values = {f["name"]: got for c, f, got, block, wrong, err in pending if got is not None}
    by_scenario = {s: rv.page_consistency(values, s, all_names) for s in rv.SCENARIOS} if rv.USE_CONSISTENCY else {}
    for c, f, got, block, wrong, err in pending:
        col = tuple(g for n, g in columns.get(base_name(f["name"]), []) if n != f["name"]) if rv.USE_CONTEXT else ()
        cons = {s: r.get(f["name"], ()) for s, r in by_scenario.items()}
        d = _decision_hook(c, f, got, block, page_flags, wrong, col, inputs, cons)
        if err is not None:
            err["decision"] = d
    return inputs


def score_fields(fields: list[dict], items: list[dict], blocks: list[dict], owner: dict[int, int],
                 block_refs: dict[int, tuple[str, dict[int, int]]], page_flags=()) -> dict:
    counts: dict[str, dict] = {}
    cells = {"n": 0, "exact_block": 0}  # table-cell values (name#k): is the cell its own block, read exactly?
    errors: list[dict] = []
    cats: dict[str, str] = {}
    aligned: dict[int, list] = {}
    pending: list = []  # review decisions wait until every value of the page is known (column context)
    for f in fields:
        c = counts.setdefault(f["name"], _empty_counts())
        cats[f["name"]] = f["category"]
        c["n"] += 1
        it = items[f["item_index"]]
        if it.get("occluded") or it.get("cut"):
            c["not_visible"] += 1
            _validation_hook(c, f, None, None, False, False)
            continue
        j = owner.get(f["item_index"])
        if j is None:
            c["missing"] += 1
            c["char_edits"] += len(_ws(f["value"]))
            c["char_ref"] += len(_ws(f["value"]))
            errors.append({"name": f["name"], "category": f["category"], "ref": f["value"], "got": None,
                           "flagged": None, "outcome": "missing"})
            _validation_hook(c, f, None, None, True, False)
            pending.append((c, f, None, None, False, None))
            cells["n"] += "#" in f["name"]
            continue
        ref, offsets = block_refs[j]
        hyp = _ws(blocks[j]["text"])
        value = _ws(f["value"])
        pos = _ws(it["text"]).find(value)
        if pos < 0:  # cannot happen with refs from field_refs_for_document; never silently dropped
            raise ValueError(f"field value {f['name']!r} not found in its item")
        s = offsets[f["item_index"]] + pos
        if ref != hyp and j not in aligned:
            aligned[j] = align(ref, hyp)
        outcome, got = score_field_value(ref, hyp, s, s + len(value), aligned.get(j))
        flagged = "low_confidence" in blocks[j]["quality_flags"]
        c[outcome] += 1
        c["char_edits"] += 0 if outcome == "correct" else edit_distance(value, got)
        c["char_ref"] += len(value)
        wrong = outcome == "incorrect"
        _validation_hook(c, f, got, flagged, True, wrong)
        if "#" in f["name"]:
            cells["n"] += 1
            cells["exact_block"] += _ws(blocks[j]["text"]) == _ws(it["text"])
        c["warn"][("tp" if flagged else "fn") if wrong else ("fp" if flagged else "tn")] += 1
        err = None
        if wrong:
            ws_only = got.replace(" ", "") == value.replace(" ", "")
            c["whitespace_only"] += ws_only
            err = {"name": f["name"], "category": f["category"], "ref": value, "got": got, "flagged": flagged,
                   "outcome": "incorrect", "whitespace_only": ws_only, "decision": None}
            errors.append(err)
        pending.append((c, f, got, blocks[j], wrong, err))
    inputs = _deferred_decisions(pending, page_flags, [f["name"] for f in fields])
    out = {"counts": counts, "categories": cats, "errors": errors, "table_cells": cells}
    if inputs is not None:
        out["review_inputs"] = inputs
    return out


def _r(a, b):
    return round(a / b, 4) if b else None


def _frac(n, of):
    return {"n": n, "of": of, "rate": _r(n, of)}


def _f1(p, r):
    if p is None or r is None:
        return None
    return 0.0 if p + r == 0 else round(2 * p * r / (p + r), 4)


def _finish(c: dict) -> dict:
    out = _finish_core(c)
    if "validation" in c:
        from . import validation_eval as ve
        out["validation"] = ve.finish(c["validation"], c["n"])
    if "decision" in c:
        from . import review_eval as rv
        out["decision"] = rv.finish(c["decision"])
        out["decision_reasons"] = c.get("decision_reasons", {})
    return out


def _finish_core(c: dict) -> dict:
    visible = c["n"] - c["not_visible"]
    p, r = _frac(c["correct"], c["correct"] + c["incorrect"]), _frac(c["correct"], c["n"])
    w = c["warn"]
    wp, wr = _frac(w["tp"], w["tp"] + w["fp"]), _frac(w["tp"], w["tp"] + w["fn"])
    return {**{k: c[k] for k in ("n", "correct", "incorrect", "whitespace_only", "missing", "not_visible")},
            "visible": visible,
            "exact_match": _frac(c["correct"], c["n"]), "exact_match_visible": _frac(c["correct"], visible),
            "precision": p, "recall": r, "f1": _f1(p["rate"], r["rate"]),
            "cer": {"edits": c["char_edits"], "ref_len": c["char_ref"], "rate": _r(c["char_edits"], c["char_ref"])},
            "warn": {**w, "precision": wp, "recall": wr, "f1": _f1(wp["rate"], wr["rate"]),
                     "fnr": _frac(w["fn"], w["tp"] + w["fn"])}}


def _add(a: dict, b: dict) -> None:
    if "validation" in b:
        from . import validation_eval as ve
        a.setdefault("validation", ve.empty())
        ve.add(a["validation"], b["validation"])
    if "decision" in b:
        from . import review_eval as rv
        rv.add(a.setdefault("decision", {}), b["decision"])
        rv.add_reasons(a.setdefault("decision_reasons", {}), b.get("decision_reasons", {}))
    for k in ("n", "correct", "incorrect", "whitespace_only", "missing", "not_visible", "char_edits", "char_ref"):
        a[k] += b.get(k, 0)
    for k in a["warn"]:
        a["warn"][k] += b["warn"][k]


def summarize_fields(pages: list[dict]) -> dict:
    by_field: dict[str, dict] = {}
    by_cat: dict[str, dict] = {}
    crit, total = _empty_counts(), _empty_counts()
    for pg in pages:
        for name, c in pg["counts"].items():
            cat = pg["categories"][name]
            _add(by_field.setdefault(base_name(name), _empty_counts()), c)
            _add(by_cat.setdefault(cat, _empty_counts()), c)
            _add(total, c)
            if cat in CRITICAL:
                _add(crit, c)
    cat_of = {base_name(n): pg["categories"][n] for pg in pages for n in pg["counts"]}
    cells = {k: sum((pg.get("table_cells") or {}).get(k, 0) for pg in pages) for k in ("n", "exact_block")}
    return {"unit": "printed field values (synthetic ground truth); exact transcription in the covering OCR line",
            "critical_categories": list(CRITICAL),
            "all": _finish(total), "critical": _finish(crit),
            "by_category": {k: _finish(v) for k, v in sorted(by_cat.items())},
            "by_field": {k: {"category": cat_of[k], **_finish(v)} for k, v in sorted(by_field.items())},
            "table_cells": {**cells, "exact_block_rate": _frac(cells["exact_block"], cells["n"])}}
