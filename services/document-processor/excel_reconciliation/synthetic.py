"""Deterministic SYNTHETIC trade workbooks for the Excel reconciliation path.

Every code, name and figure is invented. The workbooks reproduce only STRUCTURAL patterns observed during discovery (no values were copied):

  Workbook A ("PO outstanding details" style): item columns, PO quantity, unit cost, Amount = qty x cost (formula), six date-cell headers (dated quantities),
  two text headers "dd/mm/yyyy return" with numbers, TOTAL = SUM over the dated AND return columns, a balance = PO qty - TOTAL, an amount = TOTAL x cost,
  two "dd/mm/yyyy return" columns holding "48 (wrong barcode)"-style text, a totals row and a merged note below the data, and a second, older-looking sheet.

  Workbook B ("pending received" style): one sheet per PO named like a PO number, a totals row ABOVE the header, Item Code / Description / EAN Code /
  Unit Retail Price / Unit Cost / PO Quantity / Cost / Received QTY / Cost / Out-Standing Qty. / Cost, and a labelled supplier cell (synthetic).

The injected cases are recorded in a manifest so tests can check that the ENGINE finds them; the manifest is never used by the engine.
"""
import json
import random
from datetime import date
from decimal import Decimal
from pathlib import Path

from .xlsx_writer import STYLE_DATE, STYLE_DEC3, Cell, Sheet, build_xlsx, col_letter

SEED = 20261210
N_COMMON, N_ONLY_A, N_ONLY_B = 300, 12, 8
CODE = "SYN-%08d"
NAMES = ["AURORA", "BASALT", "CEDAR", "DUNE", "EMBER", "FJORD", "GROVE", "HALCYON", "IRIS", "JUNIPER", "KESTREL", "LUMEN", "MERIDIAN", "NOVA", "ORCHID", "PRISM",
         "QUARTZ", "RIVIERA", "SAFFRON", "TUNDRA", "UMBRA", "VELVET", "WILLOW", "XENIA", "YARROW", "ZEPHYR"]
SIZES = ["30ML", "50ML", "75ML", "100ML", "150ML"]
GROUPS = ["EDP", "EDT", "BODY MIST", "GIFT SET", "HAIR MIST"]
COSTS = [Decimal(x) for x in ("4.5", "7.125", "9", "10.725", "12.375", "15", "18.25", "22", "27.5", "31.875", "45", "60.6")]
PO_QTYS = [24, 36, 48, 60, 72, 96, 120, 144, 240]
RECEIPT_DATES = [date(2026, 1, 5), date(2026, 2, 2), date(2026, 3, 2), date(2026, 4, 6)]
SCHEDULE_DATES = [date(2027, 1, 11), date(2027, 2, 8)]
RETURN_HEADERS = ["05/03/2026 return", "14/04/2026 return"]

# Injected cases: index into the common item list.
PO_QTY_CHANGED = {10: 12, 20: -24, 30: 24, 40: -12, 50: 48, 60: -36}
UNIT_COST_CHANGED = {15: Decimal("0.25"), 25: Decimal("-1.5"), 35: Decimal("2"), 45: Decimal("-0.125"), 55: Decimal("5")}
RETURN_DEDUCTED_IN_B = {70: (0, 48, "wrong barcode"), 71: (0, 58, "different package"), 72: (1, 24, "wrong barcode"), 73: (1, 12, "damaged in transit")}
RETURN_NOT_DEDUCTED = {80: (0, 6, "wrong barcode"), 81: (1, 10, "different package")}
RETURN_INCONSISTENT = {74: (0, 30, 36, "different package")}            # number column 30, expression column says 36
RECEIVED_CHANGED_NO_REASON = {90: 6, 91: -10, 92: 3}
SCHEDULED = list(range(100, 120))
DUP_IN_A, DUP_IN_B = 130, 140
STALE_CACHE_A, NO_CACHE_A = 150, 151
ERROR_UNIT_COST_B = 160
TEXT_NUMBER_B, AMBIGUOUS_TEXT_B = 165, 166
TYPED_AMOUNT_WRONG_B = 170
UNPARSED_RETURN_A = 175
CASE_SPACE_KEY_B = 180
FLOAT_PRECISION = 185
KEY_VARIANT_A_ONLY = N_COMMON + 5                                        # an A-only item whose code appears in B with a space instead of the hyphen


def _items(rng):
    items = []
    for i in range(N_COMMON + N_ONLY_A):
        po = rng.choice(PO_QTYS)
        cost = rng.choice(COSTS)
        if i == FLOAT_PRECISION:
            po, cost = 3, Decimal("10.725")
        k = rng.choice([0, 1, 1, 2, 2, 3])
        received_total = (po * rng.choice([0, 1, 2, 3, 4])) // 4 if k else 0
        parts = [0, 0, 0, 0]
        slots = sorted(rng.sample(range(4), k)) if k else []
        remaining = received_total
        for j, s in enumerate(slots):
            q = remaining if j == len(slots) - 1 else remaining // 2
            parts[s] = q
            remaining -= q
        sched = [0, 0]
        if i in SCHEDULED:
            left = po - received_total
            sched = [left // 2, left - left // 2] if left > 1 else [left, 0]
            if sched == [0, 0]:
                sched = [12, 0]
        items.append({"i": i, "code": CODE % (10010000 + i), "fn": "FNX-%06d" % (500000 + i), "name": "%s-%s" % (NAMES[i % len(NAMES)], SIZES[(i // len(NAMES)) % len(SIZES)]),
                      "group": GROUPS[i % len(GROUPS)], "ean": "629%010d" % (7340000 + i * 7), "po": po, "cost": cost, "retail": (cost * Decimal("1.8")).quantize(Decimal("0.01")),
                      "receipts": parts, "sched": sched, "ret_num": [0, 0], "ret_expr": [None, None]})
    for i in list(RETURN_DEDUCTED_IN_B) + list(RETURN_NOT_DEDUCTED) + list(RETURN_INCONSISTENT) + list(RECEIVED_CHANGED_NO_REASON):
        items[i]["po"], items[i]["receipts"], items[i]["sched"] = 240, [120, 0, 60, 0], [0, 0]     # enough receipts for a return or a reduction to be subtracted
    for i, (slot, q, reason) in {**RETURN_DEDUCTED_IN_B, **RETURN_NOT_DEDUCTED}.items():
        items[i]["ret_num"][slot] = q
        items[i]["ret_expr"][slot] = "%d (%s)" % (q, reason)
    for i, (slot, qn, qe, reason) in RETURN_INCONSISTENT.items():
        items[i]["ret_num"][slot] = qn
        items[i]["ret_expr"][slot] = "%d  (%s)" % (qe, reason)
    items[UNPARSED_RETURN_A]["ret_expr"][1] = "see note"
    return items


def _received(it):
    return sum(it["receipts"])


def build_workbook_a(items):
    sh = Sheet("PO Outstanding")
    headers = ["Item ID FN", "Item Name", "Product Group", "Item Code", "PO Quantity", "Unit Cost", "Amount"]
    for c, h in enumerate(headers, 1):
        sh.set(1, c, h)
    for j, d in enumerate(RECEIPT_DATES + SCHEDULE_DATES):
        sh.set(1, 8 + j, d, style=STYLE_DATE)
    sh.set(1, 14, RETURN_HEADERS[0])
    sh.set(1, 15, RETURN_HEADERS[1])
    sh.set(1, 16, "TOTAL")
    sh.set(1, 17, "Bal. Qty")
    sh.set(1, 18, "Amount delivered")
    sh.set(1, 21, RETURN_HEADERS[0])
    sh.set(1, 22, RETURN_HEADERS[1])
    rows = [it for it in items]
    dup = dict(items[DUP_IN_A])
    dup["po"] = dup["po"] + 12
    rows.insert(DUP_IN_A + 40, dup)
    r = 1
    for it in rows:
        r += 1
        sh.set(r, 1, it["fn"])
        sh.set(r, 2, it["name"])
        sh.set(r, 3, it["group"])
        sh.set(r, 4, it["code"])
        sh.set(r, 5, it["po"])
        sh.set(r, 6, it["cost"], style=STYLE_DEC3 if it["cost"] != it["cost"].to_integral_value() else None)
        amount = it["po"] * it["cost"]
        if it["i"] == STALE_CACHE_A and it is not dup:
            sh.formula(r, 7, "E%d*F%d" % (r, r), amount + 10)
        elif it["i"] == NO_CACHE_A:
            sh.formula(r, 7, "E%d*F%d" % (r, r), None, has_cache=False)
        else:
            sh.formula(r, 7, "E%d*F%d" % (r, r), amount)
        vals = it["receipts"] + it["sched"] + it["ret_num"]
        for j, v in enumerate(vals):
            if v:
                sh.set(r, 8 + j, v)
        total = sum(vals)
        sh.formula(r, 16, "SUM(H%d:O%d)" % (r, r), total)
        sh.formula(r, 17, "E%d-P%d" % (r, r), it["po"] - total)
        sh.formula(r, 18, "P%d*F%d" % (r, r), total * it["cost"])
        for j, text in enumerate(it["ret_expr"]):
            if text:
                sh.set(r, 21 + j, text)
    last = r
    r += 1
    for c in list(range(5, 6)) + [7] + list(range(8, 19)):
        if c == 6:
            continue
        col = col_letter(c)
        total = Decimal(0)
        for rr in range(2, last + 1):
            cell = sh.cells.get((rr, c))
            if cell is None:
                continue
            v = cell.cached if cell.formula else cell.value
            if isinstance(v, (int, Decimal)):
                total += Decimal(v)
        sh.formula(r, c, "SUM(%s2:%s%d)" % (col, col, last), total)
    r += 2
    sh.set(r, 1, "Notes: SYNTHETIC test data generated for the Globiq Excel reconciliation tests. Not company data.")
    sh.merged.append("A%d:D%d" % (r, r))
    # An older-looking copy without the Unit Cost header (the user must choose the sheet; the proposal prefers the better-labelled one).
    old = Sheet("Earlier copy")
    for (rr, cc), cell in sh.cells.items():
        if rr <= 40 and not (rr == 1 and cc == 6):
            old.cells[(rr, cc)] = cell
    return build_xlsx([sh, old]), {"data_rows": len(rows), "last_data_row": last}


def build_workbook_b(items, rng):
    def sheet_for(name, its, label):
        sh = Sheet(name)
        hdr = ["Item Code", "Description", "EAN Code", "Unit Retail Price", "Unit Cost", "PO Quantity", "Cost", "Received QTY", "Cost", "Out-Standing Qty.", "Cost"]
        for c, h in enumerate(hdr, 1):
            sh.set(2, c, h)
        if label:
            sh.set(1, 1, label)
        r = 2
        for it in its:
            r += 1
            code = it["code_b"]
            if code is not None:
                sh.set(r, 1, code)
            sh.set(r, 2, "%s %s - %s" % (it["name"].split("-")[0], it["name"].split("-")[1], it["group"]))
            sh.set(r, 3, it["ean"])
            sh.set(r, 4, it["retail"])
            if it.get("error_cost"):
                sh.set(r, 5, Cell(error="#N/A"))
            else:
                sh.set(r, 5, it["cost_b"], style=STYLE_DEC3 if it["cost_b"] != it["cost_b"].to_integral_value() else None)
            sh.set(r, 6, str(it["po_b"]) if it.get("po_as_text") else it["po_b"])
            amount = it["po_b"] * it["cost_b"]
            if it.get("error_cost"):
                sh.set(r, 7, Cell(error="#N/A", formula="E%d*F%d" % (r, r)))
            elif it.get("float_cache"):
                sh.formula(r, 7, "E%d*F%d" % (r, r), 32.175000000000004)
            else:
                sh.formula(r, 7, "E%d*F%d" % (r, r), amount)
            sh.set(r, 8, it["recv_b"] if not it.get("recv_text") else it["recv_text"])
            recv_num = it["recv_b"]
            if it.get("error_cost"):
                sh.set(r, 9, Cell(error="#N/A", formula="H%d*E%d" % (r, r)))
            elif it.get("typed_wrong_amount"):
                sh.set(r, 9, recv_num * it["cost_b"] + Decimal("7.5"))
            else:
                sh.formula(r, 9, "H%d*E%d" % (r, r), recv_num * it["cost_b"])
            out = it["po_b"] - recv_num
            sh.set(r, 10, out)
            if it.get("error_cost"):
                sh.set(r, 11, Cell(error="#N/A", formula="J%d*E%d" % (r, r)))
            else:
                sh.formula(r, 11, "J%d*E%d" % (r, r), out * it["cost_b"])
        last = r
        for c in range(6, 12):
            col = col_letter(c)
            total = Decimal(0)
            for rr in range(3, last + 1):
                cell = sh.cells.get((rr, c))
                if cell is None or cell.error is not None:
                    continue
                v = cell.cached if cell.formula else cell.value
                if isinstance(v, float):
                    v = Decimal(repr(v))
                if isinstance(v, (int, Decimal)):
                    total += Decimal(v)
            sh.formula(1, c, "SUM(%s3:%s%d)" % (col, col, last), total)
        return sh, last

    rows = []
    for it in items[:N_COMMON]:
        b = dict(it)
        i = it["i"]
        b["code_b"] = it["code"]
        b["po_b"] = it["po"] + PO_QTY_CHANGED.get(i, 0)
        b["cost_b"] = it["cost"] + UNIT_COST_CHANGED.get(i, Decimal(0))
        recv = _received(it)
        if i in RETURN_DEDUCTED_IN_B:
            recv -= RETURN_DEDUCTED_IN_B[i][1]
        recv += RECEIVED_CHANGED_NO_REASON.get(i, 0)
        b["recv_b"] = recv
        if i == ERROR_UNIT_COST_B:
            b["error_cost"] = True
        if i == TEXT_NUMBER_B:
            b["po_as_text"] = True
        if i == AMBIGUOUS_TEXT_B:
            b["recv_text"] = "1,020"
        if i == TYPED_AMOUNT_WRONG_B:
            b["typed_wrong_amount"] = True
        if i == CASE_SPACE_KEY_B:
            b["code_b"] = "  " + it["code"].lower() + " "
        if i == FLOAT_PRECISION:
            b["float_cache"] = True
        rows.append(b)
    for i in RETURN_DEDUCTED_IN_B:
        assert rows[i]["recv_b"] >= 0, "synthetic return larger than receipts"
    variant = dict(items[KEY_VARIANT_A_ONLY])
    variant.update(code_b=variant["code"].replace("-", " "), po_b=variant["po"], cost_b=variant["cost"], recv_b=_received(variant))
    rows.append(variant)
    for k in range(N_ONLY_B):
        cost = rng.choice(COSTS)
        po = rng.choice(PO_QTYS)
        rows.append({"i": None, "code_b": CODE % (10020000 + k), "name": "%s-%s" % (NAMES[(k * 3) % len(NAMES)], SIZES[k % len(SIZES)]), "group": GROUPS[k % len(GROUPS)],
                     "ean": "629%010d" % (9100000 + k), "retail": (cost * Decimal("1.8")).quantize(Decimal("0.01")), "po_b": po, "cost_b": cost, "recv_b": po // 2})
    dup = dict(rows[DUP_IN_B])
    dup["recv_b"] = 0
    rows.append(dup)
    orphan = dict(rows[200])
    orphan.update(code_b=None, po_b=36, recv_b=12)
    rows.append(orphan)
    rng.shuffle(rows)
    main, last = sheet_for("SYN-PO-2526-0001", rows, "Supplier: SYNTHETIC SUPPLIER TRADING CO (TEST DATA)")
    other_items = []
    for k in range(20):
        cost = rng.choice(COSTS)
        po = rng.choice(PO_QTYS)
        other_items.append({"code_b": CODE % (10030000 + k), "name": "%s-%s" % (NAMES[k % len(NAMES)], SIZES[k % len(SIZES)]), "group": GROUPS[k % len(GROUPS)],
                            "ean": "629%010d" % (9200000 + k), "retail": (cost * Decimal("1.8")).quantize(Decimal("0.01")), "po_b": po, "cost_b": cost, "recv_b": 0})
    other, _ = sheet_for("SYN-PO-2627-0002", other_items, "Supplier: SYNTHETIC SUPPLIER TRADING CO (TEST DATA)")
    return build_xlsx([main, other]), {"data_rows": len(rows), "last_data_row": last}


def manifest(items, info_a, info_b):
    code = lambda i: items[i]["code"]  # noqa: E731
    return {
        "schema": "xl-synthetic-manifest/0.1", "seed": SEED, "synthetic": True,
        "statement": "Every value in these workbooks is invented. The cases below were injected by the generator; the engine never reads this manifest.",
        "workbook_a": {"file": "SYN-A_po_outstanding_details.xlsx", **info_a, "sheet": "PO Outstanding", "items": N_COMMON + N_ONLY_A},
        "workbook_b": {"file": "SYN-B_pending_received.xlsx", **info_b, "sheet": "SYN-PO-2526-0001"},
        "cases": {
            "po_quantity_changed": {code(i): d for i, d in PO_QTY_CHANGED.items()},
            "unit_cost_changed": {code(i): str(d) for i, d in UNIT_COST_CHANGED.items()},
            "received_reduced_by_recorded_return_in_b": {code(i): {"return": q, "reason": reason} for i, (_, q, reason) in RETURN_DEDUCTED_IN_B.items()},
            "return_recorded_not_deducted": {code(i): {"return": q, "reason": reason} for i, (_, q, reason) in RETURN_NOT_DEDUCTED.items()},
            "return_recorded_twice_inconsistently_in_a": {code(i): {"number": qn, "expression": qe} for i, (_, qn, qe, _) in RETURN_INCONSISTENT.items()},
            "received_changed_without_reason": {code(i): d for i, d in RECEIVED_CHANGED_NO_REASON.items()},
            "scheduled_quantities_in_a": [code(i) for i in SCHEDULED],
            "duplicate_in_a": code(DUP_IN_A), "duplicate_in_b": code(DUP_IN_B),
            "stale_cached_amount_in_a": code(STALE_CACHE_A), "formula_without_cache_in_a": code(NO_CACHE_A),
            "error_unit_cost_in_b": code(ERROR_UNIT_COST_B), "po_quantity_as_text_in_b": code(TEXT_NUMBER_B), "ambiguous_number_text_in_b": code(AMBIGUOUS_TEXT_B),
            "typed_received_amount_wrong_in_b": code(TYPED_AMOUNT_WRONG_B), "unparsed_return_in_a": code(UNPARSED_RETURN_A),
            "case_and_space_variant_key_in_b": code(CASE_SPACE_KEY_B), "float_precision_only": code(FLOAT_PRECISION),
            "only_in_a": [code(i) for i in range(N_COMMON, N_COMMON + N_ONLY_A)], "only_in_b_count": N_ONLY_B,
            "key_variant": {"a": code(KEY_VARIANT_A_ONLY), "b": code(KEY_VARIANT_A_ONLY).replace("-", " ")},
            "row_without_item_code_in_b": 1,
        },
    }


def generate():
    rng = random.Random(SEED)
    items = _items(rng)
    a, info_a = build_workbook_a(items)
    b, info_b = build_workbook_b(items, rng)
    return {"SYN-A_po_outstanding_details.xlsx": a, "SYN-B_pending_received.xlsx": b}, manifest(items, info_a, info_b)


GOLDEN_MAPPING = {
    "a": {"sheet": "PO Outstanding", "mapping_confirmed": True, "date_order": None, "currency": "XTS", "unit_of_measure": None,
          "identity": {"organization_label": "Synthetic Buyer Co. (test label)", "role": "BUYER"},
          "columns": {"A": {"role": "SECONDARY_IDENTIFIER"}, "B": {"role": "DESCRIPTION"}, "C": {"role": "PRODUCT_CATEGORY"}, "D": {"role": "ITEM_CODE"}, "E": {"role": "PO_QUANTITY"},
                      "F": {"role": "UNIT_COST"}, "G": {"role": "PO_AMOUNT"},
                      "H": {"role": "DATED_QUANTITY", "event_kind": "RECEIPT"}, "I": {"role": "DATED_QUANTITY", "event_kind": "RECEIPT"},
                      "J": {"role": "DATED_QUANTITY", "event_kind": "RECEIPT"}, "K": {"role": "DATED_QUANTITY", "event_kind": "RECEIPT"},
                      "L": {"role": "DATED_QUANTITY", "event_kind": "SCHEDULE"}, "M": {"role": "DATED_QUANTITY", "event_kind": "SCHEDULE"},
                      "N": {"role": "DATED_QUANTITY", "event_kind": "RETURN"}, "O": {"role": "DATED_QUANTITY", "event_kind": "RETURN"},
                      "P": {"role": "RECORDED_TOTAL_QUANTITY"}, "Q": {"role": "OUTSTANDING_QUANTITY"}, "R": {"role": "MONETARY_AMOUNT_UNRESOLVED"},
                      "U": {"role": "RETURN_EXPRESSION"}, "V": {"role": "RETURN_EXPRESSION"}}},
    "b": {"sheet": "SYN-PO-2526-0001", "mapping_confirmed": True, "date_order": None, "currency": "XTS", "unit_of_measure": None,
          "identity": {"confirm_source_candidate": True, "role": "SUPPLIER"},
          "columns": {"A": {"role": "ITEM_CODE"}, "B": {"role": "DESCRIPTION"}, "C": {"role": "SECONDARY_IDENTIFIER"}, "D": {"role": "UNIT_RETAIL_PRICE"}, "E": {"role": "UNIT_COST"},
                      "F": {"role": "PO_QUANTITY"}, "G": {"role": "PO_AMOUNT"}, "H": {"role": "RECEIVED_QUANTITY"}, "I": {"role": "RECEIVED_AMOUNT"},
                      "J": {"role": "OUTSTANDING_QUANTITY"}, "K": {"role": "OUTSTANDING_AMOUNT"}}},
}
GOLDEN_NOTE = ("The tester's confirmations for the synthetic golden path: dated columns H-K are declared receipts and L-M schedules; XTS is the ISO 4217 code reserved for testing, "
               "declared for both workbooks so that financial totals can be shown; units and the A date order are left unresolved on purpose.")


def write_fixtures(out_dir):
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    files, man = generate()
    import hashlib
    for name, data in files.items():
        (out / name).write_bytes(data)
        man["workbook_a" if name.startswith("SYN-A") else "workbook_b"]["sha256"] = hashlib.sha256(data).hexdigest()
    (out / "manifest.json").write_text(json.dumps(man, indent=2) + "\n", encoding="utf-8")
    (out / "golden_mapping.json").write_text(json.dumps({"note": GOLDEN_NOTE, **GOLDEN_MAPPING}, indent=2) + "\n", encoding="utf-8")
    return man
