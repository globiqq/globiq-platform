"""Column mapping: PROPOSALS from evidence in the workbook, and validation of the mapping the user confirms.

A proposal is never a decision. Sources of a proposal, in order:
    XM-HDR-DATE      the header cell is a true date        -> DATED_QUANTITY, event kind UNRESOLVED (receipt or schedule is never decided from a date)
    XM-HDR-RETURN    the header text carries a date and the word "return"  -> RETURN_EXPRESSION (if the cells read like "48 (wrong barcode)") or DATED_QUANTITY kind RETURN
    XM-HDR-DATED     the header text carries a date only   -> DATED_QUANTITY, event kind UNRESOLVED
    XM-HDR-SYN       the header text equals a catalogued synonym (exact, after lower-casing and removing punctuation)
    XM-FORMULA-*     the column's own formulas, e.g. Cost = Unit Cost x PO Quantity
Everything else stays UNRESOLVED until the user sets it.
"""
import re
from collections import Counter

from . import formulas as F
from .normalize import header_date, header_key, header_text, looks_like_return_expression
from .xlsx_writer import col_letter

ROLES = (
    "ITEM_CODE", "DESCRIPTION", "SECONDARY_IDENTIFIER", "PRODUCT_CATEGORY",
    "PO_QUANTITY", "UNIT_COST", "UNIT_RETAIL_PRICE", "PO_AMOUNT",
    "RECEIVED_QUANTITY", "RECEIVED_AMOUNT", "OUTSTANDING_QUANTITY", "OUTSTANDING_AMOUNT",
    "RECORDED_TOTAL_QUANTITY", "MONETARY_AMOUNT_UNRESOLVED",
    "DATED_QUANTITY", "RETURN_EXPRESSION", "RETURN_REASON",
    "CURRENCY", "UNIT_OF_MEASURE", "IGNORE", "UNRESOLVED",
)
EVENT_KINDS = ("RECEIPT", "SCHEDULE", "RETURN", "UNRESOLVED")
SINGLE_ROLES = ("ITEM_CODE", "DESCRIPTION", "PO_QUANTITY", "UNIT_COST", "UNIT_RETAIL_PRICE", "PO_AMOUNT", "RECEIVED_QUANTITY", "RECEIVED_AMOUNT",
                "OUTSTANDING_QUANTITY", "OUTSTANDING_AMOUNT", "RECORDED_TOTAL_QUANTITY", "CURRENCY", "UNIT_OF_MEASURE")
QUANTITY_ROLES = ("PO_QUANTITY", "RECEIVED_QUANTITY", "OUTSTANDING_QUANTITY", "RECORDED_TOTAL_QUANTITY")
MONEY_ROLES = ("PO_AMOUNT", "RECEIVED_AMOUNT", "OUTSTANDING_AMOUNT", "MONETARY_AMOUNT_UNRESOLVED")
PRICE_ROLES = ("UNIT_COST", "UNIT_RETAIL_PRICE")

ROLE_LABELS = {
    "ITEM_CODE": "Item code (match key)", "DESCRIPTION": "Description", "SECONDARY_IDENTIFIER": "Secondary identifier (EAN, internal id)", "PRODUCT_CATEGORY": "Product category",
    "PO_QUANTITY": "PO quantity", "UNIT_COST": "Unit cost", "UNIT_RETAIL_PRICE": "Unit retail price", "PO_AMOUNT": "PO amount (monetary)",
    "RECEIVED_QUANTITY": "Received quantity", "RECEIVED_AMOUNT": "Received amount (monetary)", "OUTSTANDING_QUANTITY": "Outstanding quantity",
    "OUTSTANDING_AMOUNT": "Outstanding amount (monetary)", "RECORDED_TOTAL_QUANTITY": "Recorded total quantity (meaning unresolved)",
    "MONETARY_AMOUNT_UNRESOLVED": "Monetary amount (basis unresolved)", "DATED_QUANTITY": "Dated quantity event", "RETURN_EXPRESSION": "Return (quantity + recorded reason)",
    "RETURN_REASON": "Return reason (text)", "CURRENCY": "Currency code (per row)", "UNIT_OF_MEASURE": "Unit of measure (per row)", "IGNORE": "Ignore", "UNRESOLVED": "Unresolved",
}

SYNONYMS = {
    "ITEM_CODE": {"item code", "item no", "item number", "sku", "article code", "product code", "item cd"},
    "DESCRIPTION": {"description", "item name", "item description", "product name", "product description"},
    "SECONDARY_IDENTIFIER": {"ean code", "ean", "barcode", "gtin", "upc"},
    "PRODUCT_CATEGORY": {"product group", "category", "product category"},
    "PO_QUANTITY": {"po quantity", "po qty", "ordered quantity", "order quantity", "order qty", "quantity ordered", "qty ordered"},
    "UNIT_COST": {"unit cost", "cost per unit", "unit purchase price"},
    "UNIT_RETAIL_PRICE": {"unit retail price", "retail price", "unit rsp"},
    "RECEIVED_QUANTITY": {"received qty", "qty received", "received quantity", "quantity received", "delivered qty", "qty delivered"},
    "OUTSTANDING_QUANTITY": {"outstanding qty", "out standing qty", "outstanding quantity", "pending qty", "pending quantity", "remaining qty", "remaining quantity"},
    "CURRENCY": {"currency", "currency code", "ccy"},
    "UNIT_OF_MEASURE": {"uom", "unit of measure", "unit"},
}
HEADER_SCAN_ROWS = 10


def _formula_shapes(sheet, col, header_row, limit=40):
    """The dominant same-row formula shape of a column in the data area, and how many formula cells agree."""
    shapes = Counter()
    seen = 0
    for (r, c), cell in sorted(sheet.cells.items()):
        if c != col or r <= header_row or not cell.is_formula:
            continue
        seen += 1
        shape = F.same_row_shape(F.parse(cell.formula), r)
        shapes[shape] += 1
        if seen >= limit:
            break
    if not shapes:
        return None, 0, 0
    shape, n = shapes.most_common(1)[0]
    return shape, n, seen


def _column_has_return_expressions(sheet, col, header_row):
    hits = total = 0
    for (r, c), cell in sheet.cells.items():
        if c == col and r > header_row and cell.kind != "empty":
            total += 1
            hits += looks_like_return_expression(cell)
    return total > 0 and hits / total >= 0.5


def detect_header_row(sheet):
    """The row among the first HEADER_SCAN_ROWS with the most recognisable header cells (synonyms, dates). -> (row | None, score)."""
    best, best_score = None, 0
    for r in range(1, min(sheet.max_row, HEADER_SCAN_ROWS) + 1):
        score = 0
        for c in range(1, sheet.max_col + 1):
            cell = sheet.get(r, c)
            if cell is None or cell.kind == "empty" or cell.is_formula:
                continue
            key = header_key(header_text(cell))
            if any(key in syn for syn in SYNONYMS.values()):
                score += 2
            elif cell.kind == "date" or header_date(cell)["status"] != "NONE":
                score += 1
        if score > best_score:
            best, best_score = r, score
    return best, best_score


def propose_columns(sheet, header_row):
    cols = []
    for c in range(1, sheet.max_col + 1):
        cell = sheet.get(header_row, c)
        text = header_text(cell)
        entry = {"letter": col_letter(c), "index": c, "header_cell": "%s%d" % (col_letter(c), header_row), "header_raw": text,
                 "header_kind": "date" if cell is not None and cell.kind == "date" else ("text" if text else "empty"),
                 "role": "UNRESOLVED", "event_kind": None, "event_date": None, "status": "UNRESOLVED", "rule": None, "reason": None, "formula_shape": None}
        hdate = header_date(cell)
        key = header_key(text)
        if hdate["status"] == "EXCEL_DATE":
            entry.update(role="DATED_QUANTITY", event_kind="UNRESOLVED", event_date=hdate, status="PROPOSED", rule="XM-HDR-DATE",
                         reason="the header is a date cell; whether the quantities are receipts or schedules is not decided from the date")
        elif hdate["status"] != "NONE" and "return" in key.split():
            if _column_has_return_expressions(sheet, c, header_row):
                entry.update(role="RETURN_EXPRESSION", event_kind="RETURN", event_date=hdate, status="PROPOSED", rule="XM-HDR-RETURN",
                             reason="the header carries a date and the word 'return'; most cells read as 'quantity (reason)'")
            else:
                entry.update(role="DATED_QUANTITY", event_kind="RETURN", event_date=hdate, status="PROPOSED", rule="XM-HDR-RETURN",
                             reason="the header carries a date and the word 'return'")
        elif hdate["status"] != "NONE":
            entry.update(role="DATED_QUANTITY", event_kind="UNRESOLVED", event_date=hdate, status="PROPOSED", rule="XM-HDR-DATED",
                         reason="the header text carries a date; the event kind is not decided from the date")
        else:
            for role, syn in SYNONYMS.items():
                if key in syn:
                    entry.update(role=role, status="PROPOSED", rule="XM-HDR-SYN", reason="the header text matches the catalogued name '%s'" % key)
                    break
        cols.append(entry)
    # Formula pass: repeated until nothing changes, so a proposal can build on another (e.g. Cost = Received QTY x Unit Cost).
    by_index = {e["index"]: e for e in cols}
    for _ in range(3):
        changed = False
        for e in cols:
            shape, agree, seen = _formula_shapes(sheet, e["index"], header_row)
            if shape is None:
                continue
            e["formula_shape"] = {"shape": F.describe(shape), "agreeing_cells": agree, "formula_cells_seen": seen}
            if e["role"] != "UNRESOLVED" or agree < max(1, seen // 2):
                continue
            role_of = lambda idx: by_index[idx]["role"] if idx in by_index else None  # noqa: E731
            new = None
            if shape[0] == "mul":
                pair = {role_of(shape[1]), role_of(shape[2])}
                for qty_role, money_role in (("PO_QUANTITY", "PO_AMOUNT"), ("RECEIVED_QUANTITY", "RECEIVED_AMOUNT"), ("OUTSTANDING_QUANTITY", "OUTSTANDING_AMOUNT")):
                    if pair == {qty_role, "UNIT_COST"}:
                        new = (money_role, "XM-FORMULA-PRODUCT", "the column's formulas compute %s x %s" % (ROLE_LABELS[qty_role], ROLE_LABELS["UNIT_COST"]))
                if new is None and "UNIT_COST" in pair and pair - {"UNIT_COST"} and (pair - {"UNIT_COST"}).pop() in ("RECORDED_TOTAL_QUANTITY",):
                    new = ("MONETARY_AMOUNT_UNRESOLVED", "XM-FORMULA-PRODUCT", "the column's formulas compute a recorded total quantity x unit cost; the business meaning is unresolved")
            elif shape[0] == "sum":
                new = ("RECORDED_TOTAL_QUANTITY", "XM-FORMULA-SUM", "the column's formulas add the row's columns %s; what the total means is unresolved" % F.describe(shape))
            elif shape[0] == "sub" and role_of(shape[1]) == "PO_QUANTITY" and role_of(shape[2]) in ("RECEIVED_QUANTITY", "RECORDED_TOTAL_QUANTITY"):
                new = ("OUTSTANDING_QUANTITY", "XM-FORMULA-BALANCE", "the column's formulas compute PO quantity minus %s" % ROLE_LABELS[role_of(shape[2])].lower())
            if new:
                e.update(role=new[0], status="PROPOSED", rule=new[1], reason=new[2])
                changed = True
        if not changed:
            break
    # A recorded total whose SUM range spans return columns is flagged for review (its meaning cannot be assumed).
    for e in cols:
        fs = e["formula_shape"]
        if e["role"] == "RECORDED_TOTAL_QUANTITY" and fs:
            m = re.match(r"SUM\(([A-Z]+):([A-Z]+)\)", fs["shape"] or "")
            if m:
                lo, hi = F.col_index(m.group(1)), F.col_index(m.group(2))
                spanned = [by_index[i] for i in range(lo, hi + 1) if i in by_index]
                returns = [s["letter"] for s in spanned if s["event_kind"] == "RETURN"]
                e["sum_range_includes_return_columns"] = returns
    return cols


def score_columns(cols):
    roles = {c["role"] for c in cols if c["status"] == "PROPOSED"}
    score = sum(1 for c in cols if c["status"] == "PROPOSED")
    return score + (10 if "ITEM_CODE" in roles else 0)


def propose_sheet_mappings(parsed):
    """For each worksheet: detected header row and column proposals; and the proposed sheet (highest score). A tie leaves the sheet choice to the user."""
    sheets = []
    for s in parsed.sheets:
        header_row, hscore = detect_header_row(s)
        cols = propose_columns(s, header_row) if header_row else []
        sheets.append({"name": s.name, "state": s.state, "max_row": s.max_row, "max_col": s.max_col, "header_row": header_row, "header_score": hscore,
                       "score": score_columns(cols) if cols else 0, "columns": cols, "merged_ranges": s.merged[:50]})
    ranked = sorted((x for x in sheets if x["header_row"] and x["state"] == "visible"), key=lambda x: -x["score"])
    proposed, status = None, "UNRESOLVED"
    if ranked:
        if len(ranked) > 1 and ranked[0]["score"] == ranked[1]["score"]:
            status = "TIE_USER_MUST_CHOOSE"
        else:
            proposed, status = ranked[0]["name"], "PROPOSED"
    return sheets, {"sheet": proposed, "status": status, "rule": "XM-SHEET-SCORE",
                    "reason": "the visible sheet with the most recognised header columns and an item-code column" if proposed else "no single sheet is clearly the best candidate"}


# ---------------------------------------------------------------------------------------------------------------- user mapping
CURRENCY_RE = re.compile(r"^[A-Z]{3}$")
UOM_RE = re.compile(r"^[A-Z0-9]{1,10}$")
ISO_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


class MappingError(Exception):
    def __init__(self, code, message):
        super().__init__(message)
        self.code, self.message = code, message


def _clean_label(v, limit=80):
    if v is None:
        return None
    if not isinstance(v, str):
        raise MappingError("BAD_MAPPING", "labels must be text")
    v = re.sub(r"[\x00-\x1f\x7f<>]", "", v).strip()
    return v[:limit] or None


def validate_mapping(m, parsed, sheets_proposal):
    """The user's confirmed mapping for ONE document -> a clean, effective mapping. Raises MappingError. Nothing in it is a path or code."""
    if not isinstance(m, dict):
        raise MappingError("BAD_MAPPING", "each document mapping must be an object")
    if m.get("mapping_confirmed") is not True:
        raise MappingError("MAPPING_NOT_CONFIRMED", "the column mapping of each document must be reviewed and confirmed by the user")
    sheet_name = m.get("sheet")
    sheet = parsed.sheet(sheet_name) if isinstance(sheet_name, str) else None
    prop = next((s for s in sheets_proposal if s["name"] == sheet_name), None)
    if sheet is None or prop is None:
        raise MappingError("UNKNOWN_SHEET", "the chosen worksheet does not exist in the workbook")
    header_row = prop["header_row"]
    if not header_row:
        raise MappingError("NO_HEADER_ROW", "no header row was recognised on the chosen worksheet")
    columns = m.get("columns")
    if not isinstance(columns, dict):
        raise MappingError("BAD_MAPPING", "columns must be an object keyed by column letter")
    known = {c["letter"]: c for c in prop["columns"]}
    date_order = m.get("date_order")
    if date_order not in (None, "DMY", "MDY"):
        raise MappingError("BAD_MAPPING", "date_order must be DMY, MDY or null")
    effective, counts = [], Counter()
    for letter, spec in columns.items():
        if letter not in known:
            raise MappingError("UNKNOWN_COLUMN", "a mapped column does not exist on the chosen worksheet")
        if not isinstance(spec, dict) or spec.get("role") not in ROLES:
            raise MappingError("BAD_ROLE", "unknown column role")
        role = spec["role"]
        if role in ("IGNORE", "UNRESOLVED"):
            continue
        counts[role] += 1
        base = known[letter]
        kind = spec.get("event_kind")
        ev_date = None
        if role in ("DATED_QUANTITY", "RETURN_EXPRESSION"):
            if role == "RETURN_EXPRESSION":
                kind = "RETURN"
            if kind not in EVENT_KINDS:
                raise MappingError("BAD_EVENT_KIND", "a dated column needs an event kind: RECEIPT, SCHEDULE, RETURN or UNRESOLVED")
            override = spec.get("event_date")
            cell = sheet.get(header_row, base["index"])
            hd = header_date(cell, date_order)
            if override is not None:
                if not isinstance(override, str) or not ISO_RE.match(override):
                    raise MappingError("BAD_EVENT_DATE", "an event date must be yyyy-mm-dd")
                ev_date = {"status": "USER_SET", "iso": override, "candidates": hd.get("candidates", []), "raw": hd.get("raw", "")}
            else:
                ev_date = hd
        elif kind is not None:
            raise MappingError("BAD_EVENT_KIND", "only dated columns carry an event kind")
        user_changed = base["role"] != role or (role == "DATED_QUANTITY" and base["event_kind"] != kind)
        effective.append({"letter": letter, "index": base["index"], "header_cell": base["header_cell"], "header_raw": base["header_raw"], "role": role,
                          "event_kind": kind, "event_date": ev_date, "proposal": {"role": base["role"], "event_kind": base["event_kind"], "rule": base["rule"], "status": base["status"]},
                          "decision": "USER_SET" if user_changed else ("USER_CONFIRMED_PROPOSAL" if base["status"] == "PROPOSED" else "USER_SET")})
    for role in SINGLE_ROLES:
        if counts[role] > 1:
            raise MappingError("DUPLICATE_ROLE", "the role %s is mapped to more than one column" % role)
    if counts["ITEM_CODE"] != 1:
        raise MappingError("ITEM_CODE_REQUIRED", "exactly one column must be mapped as the item code")
    currency = _clean_label(m.get("currency"), 200)              # validated whole: a longer text is refused, never truncated into a code
    if currency is not None and not CURRENCY_RE.match(currency.upper()):
        raise MappingError("BAD_CURRENCY", "a currency must be a three-letter code such as USD, or left unresolved")
    uom = _clean_label(m.get("unit_of_measure"), 200)
    if uom is not None and not UOM_RE.match(uom.upper()):
        raise MappingError("BAD_UNIT", "a unit of measure must be a short code such as PCS, or left unresolved")
    ident = m.get("identity") or {}
    if not isinstance(ident, dict):
        raise MappingError("BAD_MAPPING", "identity must be an object")
    role = ident.get("role", "UNRESOLVED")
    if role not in ("BUYER", "SUPPLIER", "UNRESOLVED"):
        raise MappingError("BAD_IDENTITY", "the company role must be BUYER, SUPPLIER or UNRESOLVED")
    return {"sheet": sheet_name, "header_row": header_row, "columns": sorted(effective, key=lambda e: e["index"]), "date_order": date_order,
            "currency": currency.upper() if currency else None, "unit_of_measure": uom.upper() if uom else None,
            "identity": {"organization_label": _clean_label(ident.get("organization_label")), "role": role,
                         "issuer_label": _clean_label(ident.get("issuer_label")), "confirm_source_candidate": ident.get("confirm_source_candidate") is True},
            "mapping_confirmed": True}


def default_mapping_from_proposal(sheet_prop, **extra):
    """The proposal turned into a mapping request (what the UI pre-fills). Unresolved columns stay unresolved."""
    cols = {c["letter"]: {"role": c["role"], **({"event_kind": c["event_kind"]} if c["role"] == "DATED_QUANTITY" else {})} for c in sheet_prop["columns"] if c["role"] != "UNRESOLVED"}
    return {"sheet": sheet_prop["name"], "columns": cols, "mapping_confirmed": True, **extra}
