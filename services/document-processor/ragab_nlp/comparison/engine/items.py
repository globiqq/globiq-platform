"""Item / row alignment for the comparison engine.

Rows of the two documents are joined ONLY on an exactly equal, extracted item key (the item code after N-REF normalisation). Nothing is joined on description, position or similarity.
A row whose table alignment Stage 05/07 did not resolve (unaligned, ambiguous, empty, cells without a column) is NEVER joined: it is reported as an untrusted row, and any item on the other
document that might have its counterpart inside such rows is AMBIGUOUS, not "missing" and not a mismatch.
"""
import sys

sys.dont_write_bytecode = True

from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from comparison.engine import findings as E  # noqa: E402
from comparison.models import vocabulary as V  # noqa: E402
from comparison.models.document_view import side_reference  # noqa: E402
from comparison.normalization import normalizers as N  # noqa: E402
from comparison.rules import checks as K  # noqa: E402


def _unjoinable(row):
    return any(r.startswith("ROW_") or r == "CELL_WITHOUT_COLUMN" or r.startswith("DUPLICATE_CELL_") for r in row["untrusted_reasons"])


class Partition:
    def __init__(self, view, key_field):
        self.by_code = defaultdict(list)
        self.keyless, self.unjoinable_rows, self.untrusted_codes = [], [], set()
        self.has_unlabeled_unjoinable = False
        for row in view.rows:
            cell = row["cells"].get(key_field)
            code = None
            if cell is not None and cell.get("extraction_state") == "extracted":
                text = (cell.get("interpreted") or {}).get("value") or cell.get("raw_value")
                code = N.norm_reference(text)
                display = str(text).strip()
            if _unjoinable(row):
                self.unjoinable_rows.append(row)
                if code:
                    self.untrusted_codes.add(code)
                else:
                    self.has_unlabeled_unjoinable = True
            elif code:
                self.by_code[code].append((row, cell, display))
            else:
                self.keyless.append(row)


def _pick(row, fields):
    fields = fields if isinstance(fields, list) else [fields]
    for f in fields:
        if f in row["cells"]:
            return f, row["cells"][f]
    return fields[0], None


def _ctx(row, mapping):
    return {name: row["cells"].get(field) for name, field in (mapping or {}).items()}


def _side(view, row, field, cand, norm):
    hint = "item/%s/%s/%s" % (row.get("table_id"), row.get("row_id"), field)
    return side_reference(view, field, cand, norm, row=row, path_hint=hint, absent_reason=None if cand is not None else "no such cell in this row")


def _absent_side(view, field, reason):
    return side_reference(view, field, None, None, row=None, path_hint=None, absent_reason=reason)


def run_item_checks(rp, va, vb, ctx):
    spec = rp["items"]
    ka, kb = spec["key"]["a"], spec["key"]["b"]
    pa, pb = Partition(va, ka), Partition(vb, kb)
    un = spec["unmatched"]
    base = {"id": un["id"], "label": "Item alignment and coverage", "materiality": V.MATERIAL}
    findings = []

    for tag, part, view, key in (("A", pa, va, ka), ("B", pb, vb, kb)):
        if part.unjoinable_rows:
            rows = [{"row_id": r["row_id"], "reasons": r["untrusted_reasons"]} for r in part.unjoinable_rows]
            v = K.Verdict(V.REQUIRES_REVIEW, ["ROW_UNTRUSTED"], "%d table row(s) on document %s have unverified alignment (%s). They are not joined; items that might sit inside them cannot be judged missing or different."
                          % (len(rows), tag, ", ".join(sorted({x for r in rows for x in r["reasons"]}))), basis={"rows": rows})
            sa = _absent_side(va, ka, "untrusted rows on A") if tag == "A" else _absent_side(va, ka, "not applicable to this finding")
            sb = _absent_side(vb, kb, "untrusted rows on B") if tag == "B" else _absent_side(vb, kb, "not applicable to this finding")
            findings.append(E.make_finding(base, "item_set", "rows:" + tag, v, sa, sb))
    for tag, part, view, key in (("A", pa, va, ka), ("B", pb, vb, kb)):
        for row in part.keyless:
            v = K.Verdict(V.AMBIGUOUS, ["ITEM_KEY_MISSING"], "A row on document %s has no extracted item code, so it cannot be joined with the other document." % tag)
            sa = _absent_side(va, ka, "row %s has no item code" % row["row_id"]) if tag == "A" else _absent_side(va, ka, "not applicable")
            sb = _absent_side(vb, kb, "row %s has no item code" % row["row_id"]) if tag == "B" else _absent_side(vb, kb, "not applicable")
            findings.append(E.make_finding(base, "item", row["row_id"], v, sa, sb))

    for code in sorted(set(pa.by_code) | set(pb.by_code)):
        la, lb = pa.by_code.get(code, []), pb.by_code.get(code, [])
        display = (la or lb)[0][2]
        if len(la) > 1 or len(lb) > 1:
            v = K.Verdict(V.AMBIGUOUS, ["ITEM_CODE_DUPLICATED"], "The item code %r appears on %d row(s) of A and %d of B: the rows cannot be paired one-to-one and are NOT summed." % (display, len(la), len(lb)))
            findings.append(E.make_finding(base, "item", display, v, _side(va, la[0][0], ka, la[0][1], code) if la else _absent_side(va, ka, "not on A"),
                                           _side(vb, lb[0][0], kb, lb[0][1], code) if lb else _absent_side(vb, kb, "not on B")))
            continue
        if la and lb:
            (rowa, cella, _), (rowb, cellb, _) = la[0], lb[0]
            for chk in spec["checks"]:
                fa, ca = _pick(rowa, chk["a"])
                fb, cb = _pick(rowb, chk["b"])
                kind = chk["kind"]
                if kind == "description":
                    v = K.cmp_description(ca, cb, rowa, rowb)
                elif kind == "quantity":
                    v = K.cmp_quantity(ca, cb, rowa, rowb, chk["policy"], ctx["unit_field"], ctx["strict_units"], _ctx(rowa, chk.get("a_context")), _ctx(rowb, chk.get("b_context")))
                elif kind == "money":
                    v = K.cmp_money(ca, cb, rowa, rowb, policy=chk.get("policy", "equal_review"))
                else:
                    raise ValueError("unknown item rule kind %r in rule %s" % (kind, chk["id"]))
                findings.append(E.make_finding(chk, "item", display, v, _side(va, rowa, fa, ca, v.norm_a), _side(vb, rowb, fb, cb, v.norm_b)))
            continue
        only, other, tag = (la, pb, "A") if la else (lb, pa, "B")
        policy = un["a_only" if tag == "A" else "b_only"]
        row, cell, _ = only[0]
        side_here = _side(va if tag == "A" else vb, row, ka if tag == "A" else kb, cell, code)
        side_other = _absent_side(vb if tag == "A" else va, kb if tag == "A" else ka, "no row with this item code on the other document")
        sa, sb = (side_here, side_other) if tag == "A" else (side_other, side_here)
        if code in other.untrusted_codes or other.has_unlabeled_unjoinable:
            v = K.Verdict(V.AMBIGUOUS, ["ITEM_COUNTERPART_IN_UNTRUSTED_ROW"], "Item %r is only on document %s among the trustworthy rows, but the other document has untrusted rows that may contain it: it is not called missing." % (display, tag))
            findings.append(E.make_finding(base, "item", display, v, sa, sb))
        elif policy.get("ignore"):
            continue
        else:
            v = K.Verdict(policy["outcome"], [policy["reason"]], "Item %r: %s." % (display, policy["text"]))
            rule = dict(base, materiality=policy.get("materiality", V.MATERIAL))
            findings.append(E.make_finding(rule, "item", display, v, sa, sb))
    return findings
