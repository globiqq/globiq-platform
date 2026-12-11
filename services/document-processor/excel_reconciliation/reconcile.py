"""The deterministic reconciliation engine: two parsed workbooks + two user-confirmed mappings -> findings with exact cell evidence.

Principles:
  * Matching is by normalized item code, independent of row order. No fuzzy matching.
  * Arithmetic is exact (Decimal). Every signed difference is B - A.
  * Empty is not zero; an error, a formula without a stored result, an ambiguous value or an unresolved event kind is never coerced into a number.
  * Quantities, unit prices and monetary amounts are never mixed in one calculation, except the explicit "amount = quantity x unit cost" checks, which are labelled as assumptions.
  * Returns are reported with their recorded reasons and never netted. A recorded reason is not a verified cause.
  * Matching cells are compared and kept for audit but they are never findings and never highlighted.
"""
import hashlib
import json
from collections import defaultdict
from decimal import Decimal

from . import ENGINE_NAME, ENGINE_VERSION, RESULT_SCHEMA, RULESET_VERSION
from . import formulas as F
from . import identity as ID
from .intake import display
from .mapping import MONEY_ROLES, QUANTITY_ROLES
from .normalize import FLOAT_TOLERANCE, NValue, format_decimal, loose_key, parse_return_expression, to_decimal, to_item_key, to_text
from .rules import CATEGORIES, DIRECTION, DIRECTION_TEXT, RULES
from .xlsx_writer import col_letter

TOTAL_WORDS = {"TOTAL", "TOTALS", "GRAND TOTAL", "SUM", "SUBTOTAL", "SUB TOTAL"}
TEXT_ROLES = ("DESCRIPTION", "SECONDARY_IDENTIFIER", "PRODUCT_CATEGORY", "CURRENCY", "UNIT_OF_MEASURE", "RETURN_REASON")
DOC_LABEL = {"a": "A", "b": "B"}

FIELD_RULES = (
    # rule id, label, role (or "RECEIVED*" for the derived received quantity), measure kind, category for a mismatch
    ("XR-QTY-PO", "PO quantity", "PO_QUANTITY", "QUANTITY", "QUANTITY_MISMATCH"),
    ("XR-PRICE-UNIT-COST", "Unit cost", "UNIT_COST", "UNIT_PRICE", "FINANCIAL_DIFFERENCE"),
    ("XR-PRICE-RETAIL", "Unit retail price", "UNIT_RETAIL_PRICE", "UNIT_PRICE", "FINANCIAL_DIFFERENCE"),
    ("XR-AMT-PO", "PO amount", "PO_AMOUNT", "MONETARY_AMOUNT", "FINANCIAL_DIFFERENCE"),
    ("XR-QTY-RECEIVED", "Received quantity", "RECEIVED*", "QUANTITY", "QUANTITY_MISMATCH"),
    ("XR-AMT-RECEIVED", "Received amount", "RECEIVED_AMOUNT", "MONETARY_AMOUNT", "FINANCIAL_DIFFERENCE"),
    ("XR-QTY-OUTSTANDING", "Outstanding quantity", "OUTSTANDING_QUANTITY", "QUANTITY", "OUTSTANDING_DIFFERENCE"),
    ("XR-AMT-OUTSTANDING", "Outstanding amount", "OUTSTANDING_AMOUNT", "MONETARY_AMOUNT", "OUTSTANDING_DIFFERENCE"),
    ("XR-QTY-RECORDED-TOTAL", "Recorded total quantity", "RECORDED_TOTAL_QUANTITY", "QUANTITY", "QUANTITY_MISMATCH"),
)
CALC_PRODUCT = (("PO_AMOUNT", "PO_QUANTITY"), ("RECEIVED_AMOUNT", "RECEIVED_QUANTITY"), ("OUTSTANDING_AMOUNT", "OUTSTANDING_QUANTITY"))

LIMITATIONS = [
    "Local, synthetic-data-first test tool. Not production approval, not an accounting or settlement result, and not authorization to process real customer documents.",
    "Column meanings, the worksheet, event kinds (receipt / schedule / return), currency, unit of measure and company identity are user confirmations or remain unresolved; none is verified by this tool.",
    "Formulas are never executed. Stored (cached) results are used as recorded and re-checked only for a small set of recognised same-row formula shapes.",
    "Returns are reported with their recorded reasons and are never netted against received or outstanding quantities. A recorded reason is not a verified root cause.",
    "Financial totals are shown only when both workbooks have the same declared currency. They are observed differences in recorded amounts, never a settlement or approved amount.",
    "Possible explanations are deterministic arithmetic coincidences supported by evidence. They are hypotheses, not causes.",
    "No LLM, model or external service is used. Nothing is sent to or stored in the Backend.",
]


def _dec_text(d):
    return format_decimal(d) if isinstance(d, Decimal) else (str(d) if d is not None else None)


def _signed(d):
    t = format_decimal(d)
    return ("+" + t) if d > 0 else t


class Doc:
    """One workbook seen through its confirmed mapping."""

    def __init__(self, key, display_name, parsed, mapping, inspection):
        self.key, self.display_name, self.parsed, self.mapping = key, display_name, parsed, mapping
        self.sheet = parsed.sheet(mapping["sheet"])
        self.header_row = mapping["header_row"]
        self.cols = mapping["columns"]
        self.by_role = defaultdict(list)
        for c in self.cols:
            self.by_role[c["role"]].append(c)
        self.col_by_index = {c["index"]: c for c in self.cols}
        sheet_prop = next(s for s in inspection["sheets"] if s["name"] == mapping["sheet"])
        self.sheet_prop = sheet_prop
        self.identity = ID.effective_identity(mapping["identity"], ID.propose_identity(self.sheet))
        self.document_type = ID.propose_document_type(self.cols)
        self.currency = mapping["currency"]
        self.uom = mapping["unit_of_measure"]
        self.rows = []                    # ItemRow-like dicts
        self.no_identifier = []
        self.excluded = []
        self._extract()

    # -- references
    def ref(self, row, col, role=None):
        cell = self.sheet.get(row, col)
        colmap = self.col_by_index.get(col)
        header_cell = self.sheet.get(self.header_row, col)
        return {"doc": self.key, "sheet": self.sheet.name, "cell": "%s%d" % (col_letter(col), row), "row": row, "col": col, "column": col_letter(col),
                "raw": display(cell.value) if cell is not None else "", "kind": cell.kind if cell is not None else "empty",
                "formula": cell.formula if cell is not None else None, "header": display(header_cell.value) if header_cell is not None else "",
                "role": role or (colmap["role"] if colmap else None)}

    def one(self, role):
        lst = self.by_role.get(role)
        return lst[0] if lst else None

    # -- extraction
    def _is_total_row(self, r):
        for c in range(1, self.sheet.max_col + 1):
            cell = self.sheet.get(r, c)
            if cell is None:
                continue
            if cell.is_formula:
                p = F.parse(cell.formula)
                if p and p["op"] == "sum" and p.get("axis") == "column":
                    return True
            elif cell.kind == "text" and c <= 4 and display(cell.value).strip().upper() in TOTAL_WORDS:
                return True
        return False

    def _extract(self):
        item_col = self.one("ITEM_CODE")["index"]
        mapped = [c["index"] for c in self.cols]
        numeric_cols = [c["index"] for c in self.cols if c["role"] in QUANTITY_ROLES + MONEY_ROLES + ("UNIT_COST", "DATED_QUANTITY", "RETURN_EXPRESSION")]
        for r in range(self.header_row + 1, self.sheet.max_row + 1):
            cells = [self.sheet.get(r, c) for c in mapped]
            if not any(x is not None and (x.kind != "empty" or x.is_formula) for x in cells):
                continue
            key_cell = self.sheet.get(r, item_col)
            keyv = to_item_key(key_cell)
            if keyv.state == "EMPTY" or (keyv.ok and keyv.value in TOTAL_WORDS):
                if self._is_total_row(r) or (keyv.ok and keyv.value in TOTAL_WORDS):
                    self.excluded.append({"row": r, "reason": "TOTAL_ROW", "detail": "a totals row (column SUM formulas or a 'Total' label); not an item"})
                elif any(self.sheet.get(r, c) is not None and (self.sheet.get(r, c).kind == "number" or self.sheet.get(r, c).is_formula) for c in numeric_cols):
                    self.no_identifier.append({"row": r, "key": keyv})
                else:
                    self.excluded.append({"row": r, "reason": "NON_DATA_ROW", "detail": "text without an item code (e.g. a note); not an item"})
                continue
            if not keyv.ok:
                self.no_identifier.append({"row": r, "key": keyv})
                continue
            row = {"row": r, "key": keyv, "fields": {}, "events": []}
            for c in self.cols:
                role, cell = c["role"], self.sheet.get(r, c["index"])
                if role in ("ITEM_CODE",):
                    continue
                if role in TEXT_ROLES:
                    row["fields"].setdefault(role, (to_text(cell), c))
                elif role == "DATED_QUANTITY":
                    nv = to_decimal(cell)
                    if nv.state == "EMPTY":
                        continue
                    ev = {"kind": c["event_kind"], "date": c["event_date"], "qty": nv, "reason_raw": None, "reason_category": None, "col": c, "parse_state": nv.state}
                    if nv.state == "INVALID" and cell is not None and cell.kind == "text":
                        pr = parse_return_expression(cell)
                        if pr["state"] == "VALUE":
                            ev.update(qty=NValue("VALUE", pr["quantity"], pr["raw"]), reason_raw=pr["reason_raw"], reason_category=pr["reason_category"], parse_state="VALUE")
                    row["events"].append(ev)
                elif role == "RETURN_EXPRESSION":
                    pr = parse_return_expression(cell)
                    if pr["state"] == "EMPTY":
                        continue
                    qty = NValue("VALUE", pr["quantity"], pr.get("raw", "")) if pr["state"] == "VALUE" else NValue(pr["state"] if pr["state"] != "UNPARSED" else "INVALID", raw=pr.get("raw", ""))
                    row["events"].append({"kind": "RETURN", "date": c["event_date"], "qty": qty, "reason_raw": pr.get("reason_raw"), "reason_category": pr.get("reason_category"),
                                          "col": c, "parse_state": pr["state"], "expression": True})
                elif role in ("IGNORE", "UNRESOLVED"):
                    continue
                else:
                    row["fields"].setdefault(role, (to_decimal(cell), c))
            self.rows.append(row)

    # -- derived values
    def received(self, row):
        """-> dict {state, value, cells, steps, candidates, basis} or None when this workbook has no received definition."""
        r = row["row"]
        col = self.one("RECEIVED_QUANTITY")
        if col:
            nv = row["fields"]["RECEIVED_QUANTITY"][0]
            return {"state": nv.state, "value": nv.value, "nv": nv, "cells": [self.ref(r, col["index"])], "steps": [], "basis": "COLUMN %s (%s)" % (col["letter"], col["header_raw"])}
        receipt_cols = [c for c in self.by_role.get("DATED_QUANTITY", []) if c["event_kind"] == "RECEIPT"]
        unresolved_cols = [c for c in self.by_role.get("DATED_QUANTITY", []) if c["event_kind"] == "UNRESOLVED"]
        if not receipt_cols and not unresolved_cols:
            return None
        receipts = [e for e in row["events"] if e["kind"] == "RECEIPT"]
        unresolved = [e for e in row["events"] if e["kind"] == "UNRESOLVED"]
        cells = [self.ref(r, e["col"]["index"]) for e in receipts]
        bad = [e for e in receipts + unresolved if not e["qty"].ok]
        if bad:
            return {"state": "NOT_COMPARABLE", "value": None, "cells": cells + [self.ref(r, e["col"]["index"]) for e in bad], "steps": [],
                    "basis": "receipt events", "detail": "a dated cell in this row is not a readable number (%s)" % ", ".join("%s%d" % (e["col"]["letter"], r) for e in bad)}
        total = sum((e["qty"].value for e in receipts), Decimal(0))
        terms = " + ".join("%s%d" % (e["col"]["letter"], r) for e in receipts) or "(no receipt cells filled)"
        vals = " + ".join(format_decimal(e["qty"].value) for e in receipts) or "0"
        steps = ["%s received = sum of RECEIPT event cells %s = %s = %s" % (DOC_LABEL[self.key], terms, vals, format_decimal(total))]
        if unresolved:
            extra = sum((e["qty"].value for e in unresolved), Decimal(0))
            ucells = [self.ref(r, e["col"]["index"]) for e in unresolved]
            return {"state": "AMBIGUOUS", "value": None, "cells": cells + ucells, "unresolved_cells": ucells, "steps": steps,
                    "candidates": [format_decimal(total), format_decimal(total + extra)], "basis": "receipt events",
                    "detail": "dated quantities in %s are not confirmed as receipts or schedules, so the received quantity is either %s or %s" % (
                        ", ".join(u["cell"] for u in ucells), format_decimal(total), format_decimal(total + extra))}
        if not receipt_cols:
            return None
        return {"state": "VALUE", "value": total, "nv": NValue("VALUE", total, format_decimal(total)), "cells": cells, "steps": steps, "derived": True,
                "basis": "sum of RECEIPT event columns %s" % ", ".join(c["letter"] for c in receipt_cols),
                "assumption": "Empty receipt-event cells are read as 'no receipt recorded on that date' (they contribute nothing to the sum)."}

    def describe_row(self, row):
        d = row["fields"].get("DESCRIPTION")
        return d[0].value if d and d[0].ok else None


# ------------------------------------------------------------------------------------------------------------------ the engine
class Engine:
    def __init__(self, docs):
        self.a, self.b = docs["a"], docs["b"]
        self.docs = docs
        self.findings = []
        self.comparisons = []
        self.matched_items = []
        self.timeline = []
        self.formula_checks = {"a": {"checked": 0, "consistent": 0, "inconsistent": 0, "not_verifiable": 0, "unsupported": 0, "unsupported_examples": []},
                               "b": {"checked": 0, "consistent": 0, "inconsistent": 0, "not_verifiable": 0, "unsupported": 0, "unsupported_examples": []}}
        self.stale = {}                                  # (doc, row, col) -> calc finding temp id
        self._tmp = 0

    # -- finding construction
    def add(self, **f):
        self._tmp += 1
        f.setdefault("explanations", [])
        f.setdefault("evidence", {"primary": [], "supporting": []})
        f.setdefault("calculation", None)
        f.setdefault("difference", None)
        f.setdefault("values", {"a": None, "b": None})
        f.setdefault("measure", {"kind": "NONE"})
        f.setdefault("financial_conclusion", None)
        f.setdefault("related", [])
        f["review_required"] = True
        f["_tmp"] = self._tmp
        self.findings.append(f)
        return f

    def measure(self, kind):
        if kind == "QUANTITY":
            a, b = self.a.uom, self.b.uom
            return {"kind": kind, "unit": a if a and a == b else None, "unit_a": a, "unit_b": b,
                    "unit_status": "DECLARED_SAME" if a and a == b else ("DECLARED_DIFFERENT" if a and b else "UNRESOLVED")}
        if kind in ("UNIT_PRICE", "MONETARY_AMOUNT"):
            a, b = self.a.currency, self.b.currency
            return {"kind": kind, "currency": a if a and a == b else None, "currency_a": a, "currency_b": b,
                    "currency_status": "DECLARED_SAME" if a and a == b else ("DECLARED_DIFFERENT" if a and b else "UNRESOLVED")}
        return {"kind": kind}

    @staticmethod
    def side(nv, cells, extra=None):
        out = {"state": nv.state if nv else "NOT_AVAILABLE", "raw": nv.raw if nv else None, "normalized": nv.text() if nv else None, "notes": list(nv.notes) if nv else [], "cells": cells}
        if extra:
            out.update(extra)
        return out

    # -- main
    def run(self):
        index = {"a": defaultdict(list), "b": defaultdict(list)}
        for d in (self.a, self.b):
            for row in d.rows:
                index[d.key][row["key"].value].append(row)
            self.formula_pass(d)
            self.product_checks(d)
            self.total_spans_returns(d)
            for bad in d.no_identifier:
                self.no_identifier_finding(d, bad)
        keys_a, keys_b = set(index["a"]), set(index["b"])
        dup = {"a": {k for k, v in index["a"].items() if len(v) > 1}, "b": {k for k, v in index["b"].items() if len(v) > 1}}
        for dk in ("a", "b"):
            other = "b" if dk == "a" else "a"
            for k in sorted(dup[dk]):
                self.duplicate_finding(self.docs[dk], k, index[dk][k], self.docs[other], index[other].get(k, []))
        only_a = sorted(k for k in keys_a - keys_b if k not in dup["a"])
        only_b = sorted(k for k in keys_b - keys_a if k not in dup["b"])
        loose_b = defaultdict(list)
        for k in only_b:
            loose_b[loose_key(k)].append(k)
        loose_a = defaultdict(list)
        for k in only_a:
            loose_a[loose_key(k)].append(k)
        for k in only_a:
            self.missing_finding(self.a, index["a"][k][0], self.b, [index["b"][v][0] for v in loose_b.get(loose_key(k), [])])
        for k in only_b:
            self.missing_finding(self.b, index["b"][k][0], self.a, [index["a"][v][0] for v in loose_a.get(loose_key(k), [])])
        for k in sorted(keys_a & keys_b):
            if k in dup["a"] or k in dup["b"]:
                continue
            self.compare_item(k, index["a"][k][0], index["b"][k][0])
        for k in sorted(keys_a | keys_b):
            rows_a = index["a"].get(k, [])
            rows_b = index["b"].get(k, [])
            if len(rows_a) <= 1 and len(rows_b) <= 1:
                self.returns_for_item(k, rows_a[0] if rows_a else None, rows_b[0] if rows_b else None)
        self.coverage = self.field_coverage()
        return self.finalize()

    # -- formula re-checks (XR-CALC-FORMULA)
    def formula_pass(self, d):
        fc = self.formula_checks[d.key]
        numeric = {c["index"] for c in d.cols if c["role"] in QUANTITY_ROLES + MONEY_ROLES + ("UNIT_COST", "UNIT_RETAIL_PRICE", "DATED_QUANTITY")}
        for row in d.rows:
            r = row["row"]
            for c in sorted(numeric):
                cell = d.sheet.get(r, c)
                if cell is None or not cell.is_formula:
                    continue
                fc["checked"] += 1
                parsed = F.parse(cell.formula)
                if parsed is None or any(rr < 1 or cc < 1 for rr, cc in parsed["refs"]):
                    fc["unsupported"] += 1
                    if len(fc["unsupported_examples"]) < 20:
                        fc["unsupported_examples"].append(d.ref(r, c))
                    continue
                stored = to_decimal(cell)
                if not stored.ok:
                    fc["not_verifiable"] += 1
                    continue
                expected, why = F.recompute(parsed, lambda rr, cc: to_decimal(d.sheet.get(rr, cc)))
                if expected is None:
                    fc["not_verifiable"] += 1
                    continue
                delta = stored.value - expected
                if delta == 0 or (abs(delta) <= FLOAT_TOLERANCE and stored.binary_float):
                    fc["consistent"] += 1
                    continue
                fc["inconsistent"] += 1
                refs = [d.ref(rr, cc) for rr, cc in parsed["refs"]]
                f = self.add(category="CALCULATION_CHECK", status="REQUIRES_REVIEW", rule_id="XR-CALC-FORMULA", field=(d.col_by_index.get(c) or {}).get("role"),
                             item={"key": row["key"].value, "description": {d.key: d.describe_row(row)}, "rows": {d.key: [r]}},
                             measure={"kind": "NONE"},
                             values={d.key: self.side(stored, [d.ref(r, c)], {"formula": cell.formula, "recomputed": format_decimal(expected)})},
                             evidence={"primary": [d.ref(r, c)], "supporting": refs},
                             calculation={"rule": "XR-CALC-FORMULA", "formula": "stored result of %s vs exact recomputation" % cell.formula,
                                          "inputs": [{"cell": x["cell"], "doc": d.key, "raw": x["raw"]} for x in refs],
                                          "steps": ["recomputed %s = %s" % (cell.formula, format_decimal(expected)), "stored result in %s = %s" % (cell.coord, stored.raw),
                                                    "stored - recomputed = %s" % _signed(delta)],
                                          "result": format_decimal(delta), "assumptions": [], "unsupported": ["The workbook was not recalculated; the stored value is what Excel last saved."]},
                             explanations=[{"type": "OBSERVED_DIFFERENCE", "text": "In %s, %s!%s stores %s, but its own formula %s gives %s from the stored values it references." % (
                                 DOC_LABEL[d.key], d.sheet.name, cell.coord, stored.raw, cell.formula, format_decimal(expected))},
                                 {"type": "UNKNOWN_REASON", "text": "The workbook does not record why the stored result differs (for example, it may not have been recalculated before saving). This is not verified."}])
                self.stale[(d.key, r, c)] = f["_tmp"]

    def product_checks(self, d):
        cost = d.one("UNIT_COST")
        if not cost:
            return
        for amount_role, qty_role in CALC_PRODUCT:
            amt_col, qty_col = d.one(amount_role), d.one(qty_role)
            if not amt_col or not qty_col:
                continue
            for row in d.rows:
                r = row["row"]
                amt_cell = d.sheet.get(r, amt_col["index"])
                if amt_cell is None or amt_cell.is_formula:
                    continue                            # formula cells are re-checked against their own formula instead
                a, q, u = row["fields"][amount_role][0], row["fields"][qty_role][0], row["fields"]["UNIT_COST"][0]
                if not (a.ok and q.ok and u.ok):
                    continue
                expected = q.value * u.value
                delta = a.value - expected
                if delta == 0 or (abs(delta) <= FLOAT_TOLERANCE and a.binary_float):
                    continue
                cells = [d.ref(r, qty_col["index"]), d.ref(r, cost["index"])]
                self.add(category="CALCULATION_CHECK", status="REQUIRES_REVIEW", rule_id="XR-CALC-PRODUCT", field=amount_role,
                         item={"key": row["key"].value, "description": {d.key: d.describe_row(row)}, "rows": {d.key: [r]}},
                         measure=self.measure("MONETARY_AMOUNT"),
                         values={d.key: self.side(a, [d.ref(r, amt_col["index"])], {"expected": format_decimal(expected)})},
                         evidence={"primary": [d.ref(r, amt_col["index"])], "supporting": cells},
                         calculation={"rule": "XR-CALC-PRODUCT", "formula": "%s = %s x UNIT_COST" % (amount_role, qty_role),
                                      "inputs": [{"doc": d.key, "cell": x["cell"], "raw": x["raw"]} for x in cells + [d.ref(r, amt_col["index"])]],
                                      "steps": ["%s x %s = %s x %s = %s" % (cells[0]["cell"], cells[1]["cell"], q.text(), u.text(), format_decimal(expected)),
                                                "recorded %s = %s" % (amt_col["letter"] + str(r), a.text()), "recorded - expected = %s" % _signed(delta)],
                                      "result": format_decimal(delta),
                                      "assumptions": ["%s is assumed to be %s x unit cost (suggested by the column mapping; not an approved accounting definition)." % (amount_role, qty_role)],
                                      "unsupported": []},
                         explanations=[{"type": "OBSERVED_DIFFERENCE", "text": "%s!%s records %s; %s x unit cost gives %s." % (d.sheet.name, amt_col["letter"] + str(r), a.text(), qty_role.replace("_", " ").lower(), format_decimal(expected))},
                                       {"type": "UNKNOWN_REASON", "text": "No reason is recorded in the workbook for this difference."}])

    def total_spans_returns(self, d):
        return_cols = {c["index"]: c for c in d.cols if c.get("event_kind") == "RETURN"}
        if not return_cols:
            return
        for role in ("RECORDED_TOTAL_QUANTITY", "OUTSTANDING_QUANTITY", "RECEIVED_QUANTITY"):
            col = d.one(role)
            if not col:
                continue
            example = None
            for row in d.rows:
                cell = d.sheet.get(row["row"], col["index"])
                if cell is not None and cell.is_formula:
                    p = F.parse(cell.formula)
                    if p and p["op"] == "sum" and p.get("axis") == "row" and any(cc in return_cols for _, cc in p["refs"]):
                        example = (row, cell, p)
                        break
            if not example:
                continue
            row, cell, p = example
            spanned = sorted({cc for _, cc in p["refs"] if cc in return_cols})
            self.add(category="DATA_QUALITY", status="REQUIRES_REVIEW", rule_id="XR-CALC-TOTAL-SPANS-RETURNS", field=role, item=None,
                     values={d.key: {"state": "VALUE", "raw": cell.formula, "normalized": None, "notes": [], "cells": [d.ref(row["row"], col["index"])]}},
                     evidence={"primary": [d.ref(d.header_row, col["index"])], "supporting": [d.ref(row["row"], col["index"])] + [d.ref(d.header_row, cc) for cc in spanned]},
                     explanations=[{"type": "OBSERVED_DIFFERENCE", "text": "In %s, column %s ('%s') is computed as %s (for example %s!%s), and that range includes the return column(s) %s." % (
                         DOC_LABEL[d.key], col["letter"], col["header_raw"], cell.formula, d.sheet.name, cell.coord, ", ".join("%s ('%s')" % (return_cols[c]["letter"], return_cols[c]["header_raw"]) for c in spanned))},
                         {"type": "UNKNOWN_REASON", "text": "The workbook does not say whether returned quantities are meant to count as received. The business rule is unresolved, so no figure is adjusted."}])

    def no_identifier_finding(self, d, bad):
        r = bad["row"]
        item_col = d.one("ITEM_CODE")["index"]
        numeric = [c for c in d.cols if c["role"] in QUANTITY_ROLES + MONEY_ROLES + ("UNIT_COST", "DATED_QUANTITY") and d.sheet.get(r, c["index"]) is not None]
        self.add(category="DATA_QUALITY", status="MISSING" if bad["key"].state == "EMPTY" else "NOT_COMPARABLE", rule_id="XR-ITEM-NO-IDENTIFIER", field="ITEM_CODE",
                 item={"key": None, "description": {}, "rows": {d.key: [r]}},
                 values={d.key: self.side(bad["key"], [d.ref(r, item_col)])},
                 evidence={"primary": [d.ref(r, item_col)], "supporting": [d.ref(r, c["index"]) for c in numeric][:8]},
                 explanations=[{"type": "OBSERVED_DIFFERENCE", "text": "Row %d of %s has quantities or amounts but %s item code (%s!%s)." % (
                     r, DOC_LABEL[d.key], "no" if bad["key"].state == "EMPTY" else "an unreadable", d.sheet.name, "%s%d" % (col_letter(item_col), r))},
                     {"type": "UNKNOWN_REASON", "text": "The row cannot be matched to the other workbook without an item code."}])

    def duplicate_finding(self, d, key, rows, other, other_rows):
        item_col = d.one("ITEM_CODE")["index"]
        prim = [d.ref(r["row"], item_col) for r in rows]
        po = d.one("PO_QUANTITY")
        sup = [d.ref(r["row"], po["index"]) for r in rows] if po else []
        if other_rows:
            sup += [other.ref(r["row"], other.one("ITEM_CODE")["index"]) for r in other_rows]
        self.add(category="DUPLICATE_ITEM", status="AMBIGUOUS", rule_id="XR-ITEM-DUPLICATE", field="ITEM_CODE",
                 item={"key": key, "description": {d.key: d.describe_row(rows[0])}, "rows": {d.key: [r["row"] for r in rows], other.key: [r["row"] for r in other_rows]}},
                 values={d.key: {"state": "VALUE", "raw": key, "normalized": key, "notes": ["%d rows" % len(rows)], "cells": prim}},
                 evidence={"primary": prim, "supporting": sup},
                 explanations=[{"type": "OBSERVED_DIFFERENCE", "text": "Item code %s appears on %d rows of %s (rows %s). The item is not compared, because the right row cannot be chosen automatically%s." % (
                     key, len(rows), DOC_LABEL[d.key], ", ".join(str(r["row"]) for r in rows), "; %s has it on row %s" % (DOC_LABEL[other.key], ", ".join(str(r["row"]) for r in other_rows)) if other_rows else "")},
                     {"type": "UNKNOWN_REASON", "text": "The workbook does not record why the item appears more than once."}])

    def missing_finding(self, d, row, other, variants):
        item_col = d.one("ITEM_CODE")["index"]
        key = row["key"].value
        po = d.one("PO_QUANTITY")
        sup = [d.ref(row["row"], po["index"])] if po else []
        expl = [{"type": "OBSERVED_DIFFERENCE", "text": "Item code %s is on row %d of %s (%s) and not on any data row of %s." % (key, row["row"], DOC_LABEL[d.key], d.sheet.name, DOC_LABEL[other.key])}]
        related_cells = []
        for v in variants:
            vref = other.ref(v["row"], other.one("ITEM_CODE")["index"])
            related_cells.append(vref)
            expl.append({"type": "POSSIBLE_EXPLANATION", "rule": "XE-KEY-VARIANT",
                         "text": "%s has the unmatched code '%s' at %s!%s, which differs from %s only in punctuation or spacing. They may be the same item; they are not matched automatically." % (
                             DOC_LABEL[other.key], vref["raw"], other.sheet.name, vref["cell"], key), "cells": [vref]})
        if not variants:
            expl.append({"type": "UNKNOWN_REASON", "text": "Neither workbook records why the item is absent from %s." % DOC_LABEL[other.key]})
        po_nv = row["fields"].get("PO_QUANTITY", (None,))[0]
        self.add(category="MISSING_ITEM", status="MISSING", rule_id="XR-ITEM-MISSING", field="ITEM_CODE",
                 item={"key": key, "description": {d.key: d.describe_row(row)}, "rows": {d.key: [row["row"]]}, "present_in": d.key, "absent_from": other.key},
                 values={d.key: self.side(row["key"], [d.ref(row["row"], item_col)], {"po_quantity": po_nv.text() if po_nv else None}), other.key: None},
                 evidence={"primary": [d.ref(row["row"], item_col)], "supporting": sup + related_cells},
                 explanations=expl)

    # -- one matched item
    def compare_item(self, key, ra, rb):
        a, b = self.a, self.b
        results = {}
        any_finding = False
        for rule_id, label, role, kind, category in FIELD_RULES:
            if role == "RECEIVED*":
                va, vb = a.received(ra), b.received(rb)
                if va is None or vb is None:
                    continue
                na = va.get("nv") or NValue(va["state"], va.get("value"))
                nb = vb.get("nv") or NValue(vb["state"], vb.get("value"))
                ca, cb = va["cells"], vb["cells"]
                extra = (va, vb)
            else:
                cola, colb = a.one(role), b.one(role)
                if not cola or not colb:
                    continue
                na, nb = ra["fields"][role][0], rb["fields"][role][0]
                ca, cb = [a.ref(ra["row"], cola["index"])], [b.ref(rb["row"], colb["index"])]
                extra = None
            status, note, diff = self.compare_values(na, nb, kind)
            comp = {"item_key": key, "rule_id": rule_id, "field": role.rstrip("*"), "label": label, "status": status, "note": note,
                    "a": {"cells": [c["cell"] for c in ca], "normalized": na.text(), "state": na.state},
                    "b": {"cells": [c["cell"] for c in cb], "normalized": nb.text(), "state": nb.state},
                    "difference": format_decimal(diff) if diff is not None else None, "finding": None}
            results[rule_id] = (status, na, nb, diff, comp)
            self.comparisons.append(comp)
            if status == "MATCH":
                continue
            any_finding = True
            f = self.field_finding(key, ra, rb, rule_id, label, role, kind, category, status, note, na, nb, diff, ca, cb, extra)
            comp["finding"] = f["_tmp"]
        # possible explanations that need several comparisons of the same item
        self.cross_explanations(key, ra, rb, results)
        if not any_finding:
            self.matched_items.append({"item_key": key, "a_row": ra["row"], "b_row": rb["row"], "description_a": a.describe_row(ra), "description_b": b.describe_row(rb),
                                       "fields_compared": len(results)})

    def compare_values(self, na, nb, kind):
        bad = ("ERROR", "INVALID", "FORMULA_NO_CACHE", "NOT_COMPARABLE")
        if na.state in bad or nb.state in bad:
            return "NOT_COMPARABLE", "VALUE_NOT_READABLE", None
        if na.state == "AMBIGUOUS" or nb.state == "AMBIGUOUS":
            return "AMBIGUOUS", "VALUE_AMBIGUOUS", None
        if na.state == "EMPTY" and nb.state == "EMPTY":
            return "MATCH", "BOTH_EMPTY", None
        if na.state == "EMPTY" or nb.state == "EMPTY":
            return "MISSING", "VALUE_MISSING_IN_%s" % ("A" if na.state == "EMPTY" else "B"), None
        m = self.measure(kind)
        if m.get("unit_status") == "DECLARED_DIFFERENT":
            return "NOT_COMPARABLE", "UNITS_DIFFER", None
        if m.get("currency_status") == "DECLARED_DIFFERENT":
            return "NOT_COMPARABLE", "CURRENCIES_DIFFER", None
        diff = nb.value - na.value
        if diff == 0:
            return "MATCH", None, diff
        if abs(diff) <= FLOAT_TOLERANCE and (na.binary_float or nb.binary_float):
            return "MATCH", "FLOAT_PRECISION_ONLY", diff
        return "MISMATCH", None, diff

    def field_finding(self, key, ra, rb, rule_id, label, role, kind, category, status, note, na, nb, diff, ca, cb, extra):
        a, b = self.a, self.b
        measure = self.measure(kind)
        unit_word = ""
        if kind == "QUANTITY":
            unit_word = (" " + measure["unit"]) if measure.get("unit") else " (unit unresolved)"
        elif kind in ("UNIT_PRICE", "MONETARY_AMOUNT"):
            unit_word = (" " + measure["currency"]) if measure.get("currency") else " (currency unresolved)"
        cat = category if status == "MISMATCH" else "DATA_QUALITY"
        sa = self.side(na, ca, {"basis": extra[0]["basis"], "detail": extra[0].get("detail"), "candidates": extra[0].get("candidates")} if extra else None)
        sb = self.side(nb, cb, {"basis": extra[1]["basis"], "detail": extra[1].get("detail"), "candidates": extra[1].get("candidates")} if extra else None)
        loc_a = ", ".join("%s!%s" % (c["sheet"], c["cell"]) for c in ca) or "no cell"
        loc_b = ", ".join("%s!%s" % (c["sheet"], c["cell"]) for c in cb) or "no cell"
        f = {"category": cat, "status": status, "rule_id": rule_id, "field": role.rstrip("*"), "label": label,
             "item": {"key": key, "description": {"a": a.describe_row(ra), "b": b.describe_row(rb)}, "rows": {"a": [ra["row"]], "b": [rb["row"]]}},
             "measure": measure, "values": {"a": sa, "b": sb}, "note": note}
        expl, assumptions, unsupported = [], [], []
        steps = []
        if extra:
            steps += extra[0].get("steps", []) + extra[1].get("steps", [])
            for x in extra:
                if x.get("assumption"):
                    assumptions.append(x["assumption"])
        if status == "MISMATCH":
            f["difference"] = {"value": format_decimal(diff), "signed": _signed(diff), "direction": DIRECTION, "unit": measure.get("unit"), "currency": measure.get("currency"),
                               "expression": "B - A = %s - %s = %s" % (nb.text(), na.text(), _signed(diff))}
            steps.append("B - A = %s - %s = %s" % (nb.text(), na.text(), _signed(diff)))
            expl.append({"type": "OBSERVED_DIFFERENCE", "text": "%s differs: A records %s%s (%s); B records %s%s (%s). B - A = %s%s." % (
                label, na.text(), unit_word, loc_a, nb.text(), unit_word, loc_b, _signed(diff), unit_word)})
            if kind == "QUANTITY" and measure["unit_status"] == "UNRESOLVED":
                assumptions.append("The unit of measure is not declared for %s; the two quantities are compared as plain numbers, as if counted in the same unit." % (
                    "A and B" if not (a.uom or b.uom) else ("A" if not a.uom else "B")))
            if kind in ("UNIT_PRICE", "MONETARY_AMOUNT"):
                if measure["currency_status"] == "UNRESOLVED":
                    f["financial_conclusion"] = "WITHHELD_CURRENCY_UNRESOLVED"
                    unsupported.append("A monetary conclusion needs the same verified currency in both workbooks. The currency is unresolved, so this is a numeric difference only.")
                else:
                    f["financial_conclusion"] = "OBSERVED_RECORDED_AMOUNT_DIFFERENCE_NOT_A_SETTLEMENT"
        else:
            text = {"MISSING": "%s is recorded in one workbook only: A %s (%s); B %s (%s)." % (label, na.text() or "empty", loc_a, nb.text() or "empty", loc_b),
                    "AMBIGUOUS": "%s cannot be compared because a value is ambiguous: %s." % (label, (extra[0].get("detail") if extra and extra[0]["state"] == "AMBIGUOUS" else None)
                                                                                         or (extra[1].get("detail") if extra and extra[1]["state"] == "AMBIGUOUS" else None)
                                                                                         or "; ".join(n for n in na.notes + nb.notes) or "see the cells"),
                    "NOT_COMPARABLE": "%s is not comparable: %s." % (label, {"UNITS_DIFFER": "the declared units differ (%s vs %s); no conversion is made" % (a.uom, b.uom),
                                                                            "CURRENCIES_DIFFER": "the declared currencies differ (%s vs %s); no exchange rate is applied" % (a.currency, b.currency)}.get(
                        note, "A is %s and B is %s (%s / %s)" % (na.state.lower().replace("_", " "), nb.state.lower().replace("_", " "), loc_a, loc_b)))}[status]
            expl.append({"type": "OBSERVED_DIFFERENCE", "text": text})
        f["calculation"] = {"rule": rule_id, "formula": RULES[rule_id].get("formula", RULES[rule_id].get("text")), "direction": DIRECTION,
                            "inputs": [{"doc": c["doc"], "cell": c["cell"], "sheet": c["sheet"], "raw": c["raw"], "formula": c["formula"]} for c in ca + cb],
                            "normalized": {"a": na.text(), "b": nb.text()}, "steps": steps, "result": format_decimal(diff) if status == "MISMATCH" else None,
                            "assumptions": assumptions, "unsupported": unsupported}
        f["evidence"] = {"primary": list(ca) + list(cb), "supporting": self.supporting(ra, rb)}
        # a compared value that is a stored formula result inconsistent with its own formula
        for c in ca + cb:
            tmp = self.stale.get((c["doc"], c["row"], c["col"]))
            if tmp:
                expl.append({"type": "POSSIBLE_EXPLANATION", "rule": "XE-STALE-STORED-RESULT", "related_tmp": tmp,
                             "text": "%s!%s is a stored formula result that does not agree with its own formula (see the calculation check); the stored figure may be out of date." % (c["sheet"], c["cell"])})
        # recorded returns of this item, for quantity / amount fields that returns can touch
        if status == "MISMATCH" and role in ("RECEIVED*", "OUTSTANDING_QUANTITY", "RECORDED_TOTAL_QUANTITY", "RECEIVED_AMOUNT", "OUTSTANDING_AMOUNT"):
            self.return_explanations(expl, ra, rb, diff, role)
        f["explanations"] = expl
        return self.add(**f)

    def supporting(self, ra, rb):
        out = []
        for d, row in ((self.a, ra), (self.b, rb)):
            for role in ("ITEM_CODE", "DESCRIPTION"):
                c = d.one(role)
                if c:
                    out.append(d.ref(row["row"], c["index"]))
        return out

    def return_explanations(self, expl, ra, rb, diff, role):
        a, b = self.a, self.b
        returns = [(a, ra, e) for e in ra["events"] if e["kind"] == "RETURN" and e["qty"].ok] + [(b, rb, e) for e in rb["events"] if e["kind"] == "RETURN" and e["qty"].ok]
        if diff is not None and role in ("RECEIVED*", "OUTSTANDING_QUANTITY", "RECORDED_TOTAL_QUANTITY"):
            for d, row in ((a, ra), (b, rb)):
                sched = [e for e in row["events"] if e["kind"] == "SCHEDULE" and e["qty"].ok]
                if sched and sum((e["qty"].value for e in sched), Decimal(0)) == abs(diff):
                    cells = [d.ref(row["row"], e["col"]["index"]) for e in sched]
                    expl.append({"type": "POSSIBLE_EXPLANATION", "rule": "XE-SCHEDULE-QTY-EQUALS-DIFF", "cells": cells,
                                 "text": "The absolute difference (%s) equals the quantity %s records as SCHEDULED for this item (%s). This is consistent with scheduled, not yet received, quantities being counted in one workbook's figure; it is not proven." % (
                                     format_decimal(abs(diff)), DOC_LABEL[d.key], ", ".join("%s!%s" % (c["sheet"], c["cell"]) for c in cells))})
        seen_reason = set()
        for d, row, e in returns:
            cell = d.ref(row["row"], e["col"]["index"])
            if e["reason_raw"] and (d.key, e["col"]["index"]) not in seen_reason:
                seen_reason.add((d.key, e["col"]["index"]))
                expl.append({"type": "RECORDED_REASON", "rule": "XR-RETURN-RECORDED", "cells": [cell],
                             "text": "%s records a return of %s on %s with the reason '%s' (%s!%s). The reason is quoted from the source; it is not verified and it is not shown to have caused this difference." % (
                                 DOC_LABEL[d.key], format_decimal(e["qty"].value), _date_text(e["date"]), e["reason_raw"], d.sheet.name, cell["cell"])})
        if diff is None or not returns:
            return
        mag = abs(diff)
        if role in ("RECEIVED*", "OUTSTANDING_QUANTITY", "RECORDED_TOTAL_QUANTITY"):
            for d, row in ((a, ra), (b, rb)):
                records, consistent = return_records(row)
                cells_of = lambda rec: [d.ref(row["row"], e["col"]["index"]) for e in rec["events"]]  # noqa: E731
                single = next((rec for rec in records if rec["qty"] == mag), None)
                if single:
                    cells = cells_of(single)
                    expl.append({"type": "POSSIBLE_EXPLANATION", "rule": "XE-RETURN-QTY-EQUALS-DIFF", "cells": cells,
                                 "text": "The absolute difference (%s) equals the return of %s recorded in %s (%s). This is consistent with the return being counted in one workbook's figure and not the other's; it is not proven." % (
                                     format_decimal(mag), format_decimal(single["qty"]), DOC_LABEL[d.key], ", ".join("%s!%s" % (c["sheet"], c["cell"]) for c in cells))})
                elif consistent and len(records) > 1 and sum((rec["qty"] for rec in records), Decimal(0)) == mag:
                    cells = [c for rec in records for c in cells_of(rec)]
                    expl.append({"type": "POSSIBLE_EXPLANATION", "rule": "XE-RETURN-QTY-EQUALS-DIFF", "cells": cells,
                                 "text": "The absolute difference (%s) equals the total of the %d returns recorded in %s. This is consistent with those returns being counted in one workbook only; it is not proven." % (
                                     format_decimal(mag), len(records), DOC_LABEL[d.key])})
        else:
            for d, row, e in returns:
                u = row["fields"].get("UNIT_COST", (None,))[0]
                if u is not None and u.ok and e["qty"].value * u.value == mag:
                    cell = d.ref(row["row"], e["col"]["index"])
                    expl.append({"type": "POSSIBLE_EXPLANATION", "rule": "XE-RETURN-AMOUNT-EQUALS-DIFF", "cells": [cell, d.ref(row["row"], d.one("UNIT_COST")["index"])],
                                 "text": "The absolute amount difference (%s) equals the return of %s recorded in %s (%s!%s) x the unit cost %s. Consistent, not proven." % (
                                     format_decimal(mag), format_decimal(e["qty"].value), DOC_LABEL[d.key], d.sheet.name, cell["cell"], u.text())})
                    break

    def cross_explanations(self, key, ra, rb, results):
        def get(rule):
            return results.get(rule)
        amt = get("XR-AMT-PO")
        qty, cost = get("XR-QTY-PO"), get("XR-PRICE-UNIT-COST")
        tmp_of = {r: v[4]["finding"] for r, v in results.items()}
        if amt and amt[0] == "MISMATCH":
            f = self._finding_by_tmp(tmp_of["XR-AMT-PO"])
            if cost and qty and cost[0] == "MISMATCH" and qty[0] == "MATCH" and qty[1].ok:
                if qty[1].value * cost[3] == amt[3]:
                    f["explanations"].append({"type": "POSSIBLE_EXPLANATION", "rule": "XE-PRICE-DRIVES-AMOUNT", "related_tmp": tmp_of["XR-PRICE-UNIT-COST"],
                                              "text": "The PO amount difference (%s) equals the PO quantity %s x the unit-cost difference %s. It is consistent with the unit-cost difference; it is not proven." % (
                                                  _signed(amt[3]), qty[1].text(), _signed(cost[3]))})
            if qty and cost and qty[0] == "MISMATCH" and cost[0] == "MATCH" and cost[1].ok:
                if cost[1].value * qty[3] == amt[3]:
                    f["explanations"].append({"type": "POSSIBLE_EXPLANATION", "rule": "XE-QTY-DRIVES-AMOUNT", "related_tmp": tmp_of["XR-QTY-PO"],
                                              "text": "The PO amount difference (%s) equals the unit cost %s x the PO quantity difference %s. It is consistent with the quantity difference; it is not proven." % (
                                                  _signed(amt[3]), cost[1].text(), _signed(qty[3]))})
        out, rec = get("XR-QTY-OUTSTANDING"), get("XR-QTY-RECEIVED")
        if out and rec and out[0] == "MISMATCH" and rec[0] == "MISMATCH" and (not qty or qty[0] == "MATCH") and out[3] == -rec[3]:
            f = self._finding_by_tmp(tmp_of["XR-QTY-OUTSTANDING"])
            f["explanations"].append({"type": "POSSIBLE_EXPLANATION", "rule": "XE-RECEIVED-DRIVES-OUTSTANDING", "related_tmp": tmp_of["XR-QTY-RECEIVED"],
                                      "text": "The outstanding difference (%s) is the negative of the received difference (%s) while PO quantities agree. Consistent, not proven." % (_signed(out[3]), _signed(rec[3]))})
        for status, na, nb, diff, comp in results.values():
            if comp["finding"]:
                f = self._finding_by_tmp(comp["finding"])
                types = {e["type"] for e in f["explanations"]}
                if f["status"] == "MISMATCH" and not types & {"RECORDED_REASON", "POSSIBLE_EXPLANATION"}:
                    f["explanations"].append({"type": "UNKNOWN_REASON", "text": "Neither workbook records a reason for this difference and no deterministic explanation was found."})

    def _finding_by_tmp(self, tmp):
        for f in self.findings:
            if f["_tmp"] == tmp:
                return f
        raise KeyError(tmp)

    # -- returns (XR-RETURN-*)
    def returns_for_item(self, key, ra, rb):
        events = []
        for d, row in ((self.a, ra), (self.b, rb)):
            if row is None:
                continue
            for e in row["events"]:
                if e["kind"] != "RETURN":
                    if e["kind"] in ("RECEIPT", "SCHEDULE", "UNRESOLVED"):
                        self.timeline.append(self._event_entry(key, d, row, e, None))
                    continue
                events.append((d, row, e))
        if not events:
            return
        prim = [d.ref(row["row"], e["col"]["index"]) for d, row, e in events]
        unparsed = [(d, row, e) for d, row, e in events if e["parse_state"] not in ("VALUE",)]
        expl, values = [], {}
        for dk in ("a", "b"):
            evs = [(d, row, e) for d, row, e in events if d.key == dk and e["qty"].ok]
            if evs:
                d, row = evs[0][0], evs[0][1]
                records, consistent = return_records(row)
                cells = [d.ref(row["row"], e["col"]["index"]) for _, _, e in evs]
                if consistent:
                    tot = sum((rec["qty"] for rec in records), Decimal(0))
                    values[dk] = {"state": "VALUE", "raw": None, "normalized": format_decimal(tot), "cells": cells,
                                  "notes": ["total of %d distinct recorded return(s) in %d cell(s); a return written in two columns for the same date is counted once" % (len(records), len(evs))]}
                else:
                    values[dk] = {"state": "AMBIGUOUS", "raw": None, "normalized": None, "cells": cells,
                                  "notes": ["the same date carries different return quantities in two columns, so no total is formed"]}
            else:
                d = self.docs[dk]
                has_cols = any(c.get("event_kind") == "RETURN" for c in d.cols)
                values[dk] = {"state": "EMPTY" if has_cols else "NOT_AVAILABLE", "raw": None, "normalized": None,
                              "notes": ["no return recorded for this item" if has_cols else "no return columns are mapped in this workbook"], "cells": []}
        for d, row, e in events:
            cell = d.ref(row["row"], e["col"]["index"])
            if e["reason_raw"]:
                expl.append({"type": "RECORDED_REASON", "rule": "XR-RETURN-RECORDED", "cells": [cell],
                             "text": "%s records a return of %s on %s with the reason '%s' (%s!%s). Normalized reason category: %s. This is the recorded reason, not a verified root cause." % (
                                 DOC_LABEL[d.key], format_decimal(e["qty"].value), _date_text(e["date"]), e["reason_raw"], d.sheet.name, cell["cell"], e["reason_category"])})
        # the same return recorded twice in one workbook (a number column and a 'qty (reason)' column for the same date)
        by_date = defaultdict(list)
        for d, row, e in events:
            if e["qty"].ok:
                by_date[(d.key, (e["date"] or {}).get("iso") or (e["date"] or {}).get("raw"))].append((d, row, e))
        consistency = []
        for (dk, dt), group in sorted(by_date.items(), key=lambda x: (x[0][0], str(x[0][1]))):
            numbers = [x for x in group if not x[2].get("expression")]
            exprs = [x for x in group if x[2].get("expression")]
            if numbers and exprs:
                n_q, e_q = numbers[0][2]["qty"].value, exprs[0][2]["qty"].value
                d = numbers[0][0]
                c1, c2 = d.ref(numbers[0][1]["row"], numbers[0][2]["col"]["index"]), d.ref(exprs[0][1]["row"], exprs[0][2]["col"]["index"])
                same = n_q == e_q
                consistency.append({"doc": dk, "cells": [c1["cell"], c2["cell"]], "consistent": same})
                expl.append({"type": "OBSERVED_DIFFERENCE", "rule": "XR-RETURN-QTY-CONSISTENCY", "cells": [c1, c2],
                             "text": "%s records this return twice for %s: %s in %s and %s in %s - %s." % (
                                 DOC_LABEL[dk], _date_text(numbers[0][2]["date"]), format_decimal(n_q), c1["cell"], format_decimal(e_q), c2["cell"],
                                 "the quantities agree" if same else "the quantities DIFFER")})
        for d, row, e in unparsed:
            cell = d.ref(row["row"], e["col"]["index"])
            expl.append({"type": "OBSERVED_DIFFERENCE", "rule": "XR-RETURN-UNPARSED", "cells": [cell],
                         "text": "%s!%s in %s reads '%s', which is neither a number nor 'quantity (reason)'. It is kept as raw text." % (d.sheet.name, cell["cell"], DOC_LABEL[d.key], cell["raw"])})
        expl.append({"type": "OBSERVED_DIFFERENCE", "text": "Returns are reported, not netted: no received, outstanding or monetary figure is adjusted for them, because the business rule is unresolved."})
        desc = {}
        rows = {}
        for d, row in ((self.a, ra), (self.b, rb)):
            if row is not None:
                desc[d.key] = d.describe_row(row)
                rows[d.key] = [row["row"]]
        diff = None
        if values["a"]["state"] == "VALUE" and values["b"]["state"] == "VALUE":
            dv = Decimal(values["b"]["normalized"]) - Decimal(values["a"]["normalized"])
            if dv != 0:
                diff = {"value": format_decimal(dv), "signed": _signed(dv), "direction": DIRECTION, "expression": "B - A = %s - %s = %s" % (values["b"]["normalized"], values["a"]["normalized"], _signed(dv))}
        f = self.add(category="RETURN_EXCEPTION", status="REQUIRES_REVIEW", rule_id="XR-RETURN-RECORDED", field="RETURNS", label="Recorded returns",
                     item={"key": key, "description": desc, "rows": rows}, measure=self.measure("QUANTITY"), values=values, difference=diff,
                     evidence={"primary": prim, "supporting": [d.ref(row["row"], d.one("ITEM_CODE")["index"]) for d, row in ((self.a, ra), (self.b, rb)) if row is not None]},
                     explanations=expl, return_consistency=consistency,
                     calculation={"rule": "XR-RETURN-RECORDED", "formula": "returned (per workbook) = sum of the item's recorded return quantities; not netted", "direction": DIRECTION,
                                  "inputs": [{"doc": c["doc"], "cell": c["cell"], "sheet": c["sheet"], "raw": c["raw"], "formula": c["formula"]} for c in prim],
                                  "normalized": {k: v["normalized"] for k, v in values.items()}, "steps": [diff["expression"]] if diff else [], "result": diff["value"] if diff else None,
                                  "assumptions": [], "unsupported": ["Whether returns reduce received or outstanding quantities is not defined by an approved business rule."]})
        for d, row, e in events:
            self.timeline.append(self._event_entry(key, d, row, e, f["_tmp"]))

    def _event_entry(self, key, d, row, e, tmp):
        return {"item_key": key, "doc": d.key, "kind": e["kind"], "date": e["date"], "quantity": e["qty"].text() if e["qty"].ok else None, "state": e["parse_state"],
                "reason_raw": e["reason_raw"], "reason_category": e["reason_category"], "cell": d.ref(row["row"], e["col"]["index"]), "description": d.describe_row(row), "finding_tmp": tmp}

    def field_coverage(self):
        out = []
        for rule_id, label, role, kind, category in FIELD_RULES:
            if role == "RECEIVED*":
                ha = bool(self.a.one("RECEIVED_QUANTITY") or any(c["event_kind"] in ("RECEIPT", "UNRESOLVED") for c in self.a.by_role.get("DATED_QUANTITY", [])))
                hb = bool(self.b.one("RECEIVED_QUANTITY") or any(c["event_kind"] in ("RECEIPT", "UNRESOLVED") for c in self.b.by_role.get("DATED_QUANTITY", [])))
            else:
                ha, hb = bool(self.a.one(role)), bool(self.b.one(role))
            out.append({"rule_id": rule_id, "field": role.rstrip("*"), "label": label, "mapped_in_a": ha, "mapped_in_b": hb, "compared": ha and hb,
                        "note": None if ha and hb else "not compared: mapped in %s" % ("A only" if ha else "B only" if hb else "neither workbook")})
        return out

    # -- final assembly
    def finalize(self):
        order = {c: i for i, c in enumerate(CATEGORIES)}
        self.findings.sort(key=lambda f: (order[f["category"]], (f["item"] or {}).get("key") or "", f["rule_id"], json.dumps(f["values"], sort_keys=True, default=str)))
        ids = {}
        for i, f in enumerate(self.findings, 1):
            f["finding_id"] = "XF-%04d" % i
            ids[f["_tmp"]] = f["finding_id"]
        for f in self.findings:
            for e in f["explanations"]:
                if "related_tmp" in e:
                    e["related_finding"] = ids.get(e.pop("related_tmp"))
            f["related"] = sorted({e["related_finding"] for e in f["explanations"] if e.get("related_finding")})
        for c in self.comparisons:
            c["finding"] = ids.get(c["finding"]) if c["finding"] else None
        for t in self.timeline:
            t["finding"] = ids.get(t.pop("finding_tmp")) if t.get("finding_tmp") else None
            t.pop("finding_tmp", None)
        for f in self.findings:
            del f["_tmp"]
        self.comparisons.sort(key=lambda c: (c["item_key"], c["rule_id"]))
        self.timeline.sort(key=lambda t: (t["item_key"], t["doc"], t["cell"]["col"]))
        return self.findings


def return_records(row):
    """The item's distinct returns in one workbook. Cells of the same date (a number column and a 'qty (reason)' column) are ONE return when their quantities agree.
    -> (records, consistent). consistent is False when one date carries different quantities: then no total is formed."""
    groups = defaultdict(list)
    for e in row["events"]:
        if e["kind"] == "RETURN" and e["qty"].ok:
            d = e["date"] or {}
            groups[d.get("iso") or d.get("raw") or ("col", e["col"]["index"])].append(e)
    records, consistent = [], True
    for key in sorted(groups, key=str):
        g = groups[key]
        if len({e["qty"].value for e in g}) == 1:
            records.append({"qty": g[0]["qty"].value, "events": g})
        else:
            consistent = False
            records.extend({"qty": e["qty"].value, "events": [e], "inconsistent": True} for e in g)
    return records, consistent


def _date_text(d):
    if not d:
        return "an undated column"
    if d.get("iso") and d.get("status") in ("EXCEL_DATE", "ISO_TEXT", "UNIQUE_INTERPRETATION"):
        return d["iso"]
    if d.get("status") == "DECLARED_ORDER":
        return "%s (from '%s' read as %s, the declared date order)" % (d["iso"], d["raw"], d.get("declared_order"))
    if d.get("status") == "USER_SET":
        return "%s (date set by the user)" % d["iso"]
    if d.get("status") == "AMBIGUOUS":
        return "'%s' (date order ambiguous: %s or %s)" % (d["raw"], d["candidates"][0], d["candidates"][1])
    return "'%s'" % d.get("raw", "")


# ------------------------------------------------------------------------------------------------------------------ summary and result
def summarize(engine):
    fs = engine.findings
    by_cat = {c: 0 for c in CATEGORIES}
    by_status = defaultdict(int)
    for f in fs:
        by_cat[f["category"]] += 1
        by_status[f["status"]] += 1
    quantity = sum(1 for f in fs if f["status"] == "MISMATCH" and f["measure"].get("kind") == "QUANTITY" and f["category"] != "RETURN_EXCEPTION")
    monetary = sum(1 for f in fs if f["status"] == "MISMATCH" and f["measure"].get("kind") in ("UNIT_PRICE", "MONETARY_AMOUNT"))
    headline = {"total_discrepancies": len(fs), "quantity_discrepancies": quantity, "monetary_discrepancies": monetary,
                "missing_or_duplicate_items": by_cat["MISSING_ITEM"] + by_cat["DUPLICATE_ITEM"],
                "returns_or_exceptions": by_cat["RETURN_EXCEPTION"] + by_cat["CALCULATION_CHECK"],
                "unresolved_cases": sum(1 for f in fs if f["status"] in ("AMBIGUOUS", "NOT_COMPARABLE") or f["category"] == "DATA_QUALITY")}
    a, b = engine.a, engine.b
    keys_a = {r["key"].value for r in a.rows}
    keys_b = {r["key"].value for r in b.rows}
    items = {"rows_a": len(a.rows), "rows_b": len(b.rows), "distinct_items_a": len(keys_a), "distinct_items_b": len(keys_b),
             "in_both": len(keys_a & keys_b), "only_in_a": sum(1 for f in fs if f["category"] == "MISSING_ITEM" and f["item"]["present_in"] == "a"),
             "only_in_b": sum(1 for f in fs if f["category"] == "MISSING_ITEM" and f["item"]["present_in"] == "b"),
             "duplicate_codes_a": sum(1 for f in fs if f["category"] == "DUPLICATE_ITEM" and "a" in f["values"]),
             "duplicate_codes_b": sum(1 for f in fs if f["category"] == "DUPLICATE_ITEM" and "b" in f["values"]),
             "rows_without_identifier_a": len(a.no_identifier), "rows_without_identifier_b": len(b.no_identifier),
             "fully_matched_items": len(engine.matched_items)}
    comp_status = defaultdict(int)
    for c in engine.comparisons:
        comp_status[c["status"]] += 1
    return {"headline": headline, "findings_by_category": by_cat, "findings_by_status": dict(sorted(by_status.items())), "items": items,
            "comparisons_by_status": dict(sorted(comp_status.items())), "comparisons_total": len(engine.comparisons)}


def financial_summary(engine):
    ca, cb = engine.a.currency, engine.b.currency
    base = {"direction": DIRECTION, "statement": "Observed differences in RECORDED amounts (B - A). Positive and negative differences are shown separately and never netted. Not a settlement or approved amount."}
    if not (ca and cb):
        return {**base, "state": "WITHHELD", "reason": "CURRENCY_UNRESOLVED", "message": "No financial totals: the currency of %s is not declared." % ("A and B" if not (ca or cb) else ("A" if not ca else "B")), "fields": []}
    if ca != cb:
        return {**base, "state": "WITHHELD", "reason": "CURRENCIES_DIFFER", "message": "No financial totals: the declared currencies differ (%s vs %s) and no exchange rate is applied." % (ca, cb), "fields": []}
    out = []
    compared = {c["rule_id"]: c for c in engine.coverage}
    for rule_id, label in (("XR-AMT-PO", "PO amount"), ("XR-AMT-RECEIVED", "Received amount"), ("XR-AMT-OUTSTANDING", "Outstanding amount")):
        if not compared[rule_id]["compared"]:
            out.append({"rule_id": rule_id, "label": label, "compared": False, "note": compared[rule_id]["note"], "positive_total": None, "positive_count": 0,
                        "negative_total": None, "negative_count": 0, "not_compared": 0})
            continue
        diffs = [Decimal(f["difference"]["value"]) for f in engine.findings if f["rule_id"] == rule_id and f["status"] == "MISMATCH"]
        pos, neg = [d for d in diffs if d > 0], [d for d in diffs if d < 0]
        out.append({"rule_id": rule_id, "label": label, "compared": True, "note": None, "positive_total": format_decimal(sum(pos, Decimal(0))), "positive_count": len(pos),
                    "negative_total": format_decimal(sum(neg, Decimal(0))), "negative_count": len(neg),
                    "not_compared": sum(1 for f in engine.findings if f["rule_id"] == rule_id and f["status"] != "MISMATCH")})
    return {**base, "state": "SHOWN", "currency": ca, "currency_basis": "DECLARED_BY_USER_FOR_BOTH_WORKBOOKS", "fields": out}


def canonical_digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":"), default=str).encode("utf-8")).hexdigest()


def _doc_record(d, inspection):
    return {"label": "Document %s" % DOC_LABEL[d.key], "display_name": d.display_name, "sha256": d.parsed.sha256, "size_bytes": d.parsed.size_bytes,
            "sheet": d.sheet.name, "sheets_in_workbook": [s.name for s in d.parsed.sheets], "sheet_choice": inspection["sheet_choice"],
            "header_row": d.header_row, "date_system": d.parsed.date_system, "intake_warnings": d.parsed.warnings,
            "document_type": d.document_type, "identity": d.identity,
            "currency": {"code": d.currency, "status": "DECLARED_BY_USER" if d.currency else "UNRESOLVED"},
            "unit_of_measure": {"code": d.uom, "status": "DECLARED_BY_USER" if d.uom else "UNRESOLVED"},
            "date_order": {"value": d.mapping["date_order"], "status": "DECLARED_BY_USER" if d.mapping["date_order"] else "UNRESOLVED"},
            "mapping": d.cols,
            "rows": {"data_rows": len(d.rows), "rows_without_identifier": len(d.no_identifier), "excluded": d.excluded, "last_row": d.sheet.max_row}}


def reconcile(parsed, names, mappings, inspections):
    """parsed/names/mappings/inspections: dicts keyed 'a' and 'b'. mappings are VALIDATED effective mappings. -> result dict (deterministic, no clock)."""
    docs = {k: Doc(k, names[k], parsed[k], mappings[k], inspections[k]) for k in ("a", "b")}
    engine = Engine(docs)
    engine.run()
    result = {
        "schema": RESULT_SCHEMA,
        "engine": {"name": ENGINE_NAME, "version": ENGINE_VERSION, "ruleset": RULESET_VERSION, "llm_used": False},
        "authority": {"class": "LOCAL_TEST_RUN_NON_AUTHORITATIVE", "backend_record": False, "approval": "NONE", "settlement": "NONE"},
        "direction": {"difference": DIRECTION, "statement": DIRECTION_TEXT},
        "documents": {k: _doc_record(docs[k], inspections[k]) for k in ("a", "b")},
        "summary": summarize(engine),
        "financial_summary": financial_summary(engine),
        "coverage": engine.coverage,
        "findings": engine.findings,
        "comparisons": engine.comparisons,
        "matched_items": engine.matched_items,
        "events_timeline": engine.timeline,
        "formula_checks": engine.formula_checks,
        "rules": {rid: RULES[rid] for rid in sorted(RULES)},
        "limitations": LIMITATIONS,
    }
    result["content_digest"] = canonical_digest(result)
    return result
