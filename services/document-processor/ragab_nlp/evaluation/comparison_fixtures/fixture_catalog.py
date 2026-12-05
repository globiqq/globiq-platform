"""The catalogue of SYNTHETIC comparison fixtures: documents (PDF specifications) and cases (document pairs with a declared relationship and an INTENDED result).

All names, numbers and amounts are invented. The intended result of a case is a DESIGN EXPECTATION written before anything was run; `run_comparison_cases.py` compares it with what the engine
really returned and reports every difference. Nothing here is a measurement of real-world accuracy.

A case may declare only a trusted TEST-FIXTURE assumption ("these synthetic documents form one test transaction"). It never says the contents agree.
"""
import sys

sys.dont_write_bytecode = True

SUPPLIER = {"name": "Northgate Cycle Supply Ltd", "tagline": "Parts that keep you moving", "lines": ["14 Mill Lane", "LS2 8QT Leeds", "United Kingdom", "Phone: +44 20 5550100", "VAT GB500000001"]}
BUYER = {"name": "Harbor Components & Co. Ltd", "name_lines": ["Harbor Components & Co.", "Ltd"], "tagline": "Built for the long haul", "lines": ["77 Dock Road", "L3 4BJ Liverpool", "United Kingdom", "Phone: +44 20 5550200", "contact@harborcomponents.example", "www.harborcomponents.example", "VAT GB500000002"],
         "bank": ["Bank: Mersey Savings Bank", "IBAN: GB25 0000 0000 0000 0000 01", "BIC/SWIFT: HARBGB00"]}
T = {"po": "PO905501", "so": "SO70001", "cust": "HC00012345", "carrier": "Cargo Transport 5", "inv": "INV-70001", "tracking": "TRK-7731-A1"}

TYRES = [{"code": "TI-M101", "desc": "Road Tyre 700x25", "qty": 550, "price": 25.48}, {"code": "TI-M102", "desc": "Mountain Tyre 26in", "qty": 550, "price": 28.88}]
GOODS = [{"code": "BK-R201", "desc": "Road Bike Frame 54cm", "qty": 10, "price": 140.00, "kg": 12.5}, {"code": "HL-K330", "desc": "Helmet Pro, M", "qty": 20, "price": 32.50, "kg": 0.4}]


def money(x, sym="£"):
    return "%s%s" % (sym, format(x, ",.2f"))


def _party(p):
    return [p["name"]] + p["lines"][:3]


def _totals(items, sym="£", freight=25.0, rate=8):
    sub = sum(i["qty"] * i["price"] for i in items)
    tax = round(sub * rate / 100, 2)
    return [["Subtotal", money(sub, sym), False], ["Freight", money(freight, sym), False], ["Tax %d%%" % rate, money(tax, sym), False], ["Total", money(sub + freight + tax, sym), True]]


# Boilerplate every dataset document carries (payment terms, bank details, handling notes, signatures ...). Without it the unchanged classifier refuses the page; the fixtures are made more
# dataset-like, the classifier is NOT touched (disclosed in SYNTHETIC_FIXTURE_GUIDE.md).
G, B, I_ = "grey", "bold", "italic"
EXTRAS_INVOICE = [(40, 459, "PAYMENT TERMS", 7.0, G), (40, 473, "Paid by credit card", 9.0, ""), (40, 485, "Pay invoices via BACS, CHAPS, or corporate card.", 9.0, ""),
                  (40, 515, "BANK DETAILS", 6.5, G), (40, 529, "Bank: Northern Trust Bank", 8.3, ""), (40, 540, "IBAN: GB18 1790 8734 9062 1374 9599", 8.3, ""), (40, 551, "BIC/SWIFT: NGCOGB41", 8.3, ""),
                  (53, 585, "PAID", 9.0, B), (40, 619, "NOTES", 7.0, G), (40, 633, "Payment received by credit card, thank you.", 9.0, ""),
                  (185, 690, "Thank you for trusting Northgate Cycle Supply Ltd for your supply needs.", 7.6, G), (165, 700, "www.northgate.example · billing@northgate.example · +44 20 5550100", 7.6, G)]
EXTRAS_CREDIT = [(40, 459, "NOTES", 7.0, G), (40, 473, "This credit will be applied to your account or refunded on request.", 9.0, ""), (40, 515, "BANK DETAILS", 6.5, G), (40, 529, "Bank: Northern Trust Bank", 8.3, ""),
                 (40, 540, "IBAN: GB18 1790 8734 9062 1374 9599", 8.3, ""), (185, 690, "Thank you for trusting Northgate Cycle Supply Ltd for your supply needs.", 7.6, G)]
EXTRAS_PACKING = [(40, 514, "Packed by", 8.6, G), (306, 514, "Received by", 8.6, G), (230, 564, "Thank you for choosing Northgate Cycle Supply.", 7.3, G),
                  (134, 574, "Northgate Cycle Supply Ltd · 14 Mill Lane · LS2 8QT Leeds · United Kingdom · VAT GB500000001", 7.3, G)]
EXTRAS_SHIPPING = [(40, 521, "HANDLING INSTRUCTIONS", 6.7, G), (40, 535, "Handle with care. Keep dry. Do not stack more than 3 high.", 8.6, ""), (40, 688, "Shipper signature", 8.6, G), (306, 688, "Carrier signature", 8.6, G),
                   (230, 739, "Thank you for choosing Northgate Cycle Supply.", 7.3, G), (134, 749, "Northgate Cycle Supply Ltd · 14 Mill Lane · LS2 8QT Leeds · United Kingdom · VAT GB500000001", 7.3, G)]
EXTRAS_PO = [(192.8, 372.5, "PAYMENT TERMS", 7.0, G), (192.8, 386.9, "Net 60 days", 9.0, ""), (192.8, 408.0, "Please confirm this order and quote our PO", 9.0, G), (192.8, 420.2, "number on all invoices and delivery notes.", 9.0, G),
             (192.8, 542.1, "Approved by", 9.0, G), (192.8, 593.3, "Ride safe, stay sharp, Harbor Components.", 7.6, G)]
EXTRAS_GRN = [(192.8, 514.4, "Received by", 9.0, G), (390.0, 517.3, "Linda Meisner", 9.0, B), (390.0, 529.4, "Inspected by", 9.0, G), (192.8, 580.6, "Ride safe, stay sharp, Harbor Components.", 7.6, G)]


# ------------------------------------------------------------------------------------------------------------------ document builders
def purchase_order(layout="sidebar", items=None, po=None, sym="£"):
    items = items or TYRES
    cols = {"sidebar": [["Item", 198.4, "l"], ["Description", 245.6, "l"], ["Qty", 432, "r"], ["Unit price", 486, "r"], ["Amount", 555, "r"]],
            "classic": [["Item", 45, "l"], ["Description", 118, "l"], ["Qty", 400, "r"], ["Unit price", 480, "r"], ["Amount", 552, "r"]]}[layout]
    return {"layout": layout, "title": "Purchase Order", "issuer": BUYER,
            "meta": [["Number", po or T["po"]], ["Date", "2024-12-18"], ["Delivery date", "2024-12-27"], ["Account no.", T["cust"]], ["Requested by", "Linda Meisner"], ["Carrier", T["carrier"]]],
            "parties": [["VENDOR", _party(SUPPLIER)], ["DELIVER TO", _party(BUYER)]], "columns": cols,
            "rows": [[i["code"], i["desc"], str(i["qty"]), money(i["price"], sym), money(i["qty"] * i["price"], sym)] for i in items], "totals": _totals(items, sym, 747.41),
            "footer_label": "Purchase Order %s" % (po or T["po"]), "table_y": 298, "extras": EXTRAS_PO}


def goods_received_note(items=None, rows=None, po="default", date="30 Dec 2024", order_date="18 Dec 2024", number="MC-REC-1478"):
    """items: [{code, desc, ordered, received, rejected}] ; rows may override the printed cells completely (None = cell not drawn)."""
    items = items or [{"code": i["code"], "desc": i["desc"], "ordered": i["qty"], "received": i["qty"], "rejected": 0} for i in TYRES]
    meta = [["Number", number], ["Date", date], ["Order date", order_date]]
    if po is not None:
        meta.append(["PO reference", T["po"] if po == "default" else po])
    meta.append(["Carrier", T["carrier"]])
    body = rows or [[i["code"], i["desc"], str(i["ordered"]), str(i["received"]), str(i["rejected"]), str(i["received"] - i["rejected"])] for i in items]
    tot = [["Total ordered", format(sum(i["ordered"] for i in items), ","), False], ["Total received", format(sum(i["received"] for i in items), ","), False],
           ["Total rejected", format(sum(i["rejected"] for i in items), ","), False], ["Total accepted", format(sum(i["received"] - i["rejected"] for i in items), ","), True]]
    return {"layout": "sidebar", "title": "Goods Received Note", "issuer": BUYER, "meta": meta, "parties": [["SUPPLIER", _party(SUPPLIER)]],
            "columns": [["Item", 198.4, "l"], ["Description", 249.2, "l"], ["Ordered", 408, "r"], ["Received", 455, "r"], ["Rejected", 500, "r"], ["Accepted", 553, "r"]], "rows": body, "totals": tot,
            "footer_label": "Goods Received Note %s" % number, "table_y": 270.3, "extras": EXTRAS_GRN}


def invoice(layout="classic", items=None, uom=None, sym="£", number=None, so=True, po=True, freight=25.0):
    items = items or GOODS
    cols = [["Item", 45, "l"], ["Description", 118, "l"], ["Qty", 380, "r"], ["Unit price", 470, "r"], ["Amount", 552, "r"]]
    body = [[i["code"], i["desc"], str(i["qty"]), money(i["price"], sym), money(i["qty"] * i["price"], sym)] for i in items]
    if uom:
        cols = [["Item", 45, "l"], ["Description", 118, "l"], ["Qty", 340, "r"], ["Unit", 395, "l"], ["Unit price", 480, "r"], ["Amount", 552, "r"]]
        body = [[i["code"], i["desc"], str(i["qty"]), uom, money(i["price"], sym), money(i["qty"] * i["price"], sym)] for i in items]
    num = number or T["inv"]
    meta = [["Number", num], ["Date", "03/15/2025"], ["Order date", "03/03/2025"]]
    if so:
        meta.append(["Order no.", T["so"]])
    meta.append(["Customer ID", T["cust"]])
    if po:
        meta.append(["PO number", T["po"]])
    return {"layout": layout, "title": "Invoice", "issuer": SUPPLIER, "meta": meta, "parties": [["BILL TO", _party(BUYER)], ["SHIP TO", _party(BUYER)]], "columns": cols, "rows": body,
            "totals": _totals(items, sym, freight), "footer_label": "Invoice %s" % num, "extras": EXTRAS_INVOICE}


def packing_slip(layout="classic", lines=None, uom=None, so=True, po=True, number="NC-PS-50241", weight=None, packages="1"):
    """lines: [{code, desc, ordered, shipped, backordered}]"""
    lines = lines or [{"code": i["code"], "desc": i["desc"], "ordered": i["qty"], "shipped": i["qty"], "backordered": 0} for i in GOODS]
    cols = [["Item", 45, "l"], ["Description", 118, "l"], ["Ordered", 436, "r"], ["Shipped", 488, "r"], ["Backordered", 552, "r"]]
    body = [[l["code"], l["desc"], str(l["ordered"]), str(l["shipped"]), str(l["backordered"])] for l in lines]
    if uom:
        cols = [["Item", 45, "l"], ["Description", 118, "l"], ["Unit", 340, "l"], ["Ordered", 405, "r"], ["Shipped", 470, "r"], ["Backordered", 552, "r"]]
        body = [[l["code"], l["desc"], uom, str(l["ordered"]), str(l["shipped"]), str(l["backordered"])] for l in lines]
    if layout == "sidebar":
        cols = [["Item", 198.4, "l"], ["Description", 249.2, "l"], ["Ordered", 440, "r"], ["Shipped", 494, "r"], ["Backordered", 553, "r"]]
    meta = [["Number", number], ["Date", "03/15/2025"]]
    if so:
        meta.append(["Order no.", T["so"]])
    meta.append(["Customer ID", T["cust"]])
    if po:
        meta.append(["PO number", T["po"]])
    meta += [["Carrier", T["carrier"]], ["Tracking no.", T["tracking"]]]
    totals = [["Packages", packages, False]]
    if weight:
        totals.append(["Total weight", weight, False])
    return {"layout": layout, "title": "Packing Slip", "issuer": SUPPLIER, "meta": meta, "parties": [["BILL TO", _party(BUYER)], ["SHIP TO", _party(BUYER)]], "columns": cols, "rows": body,
            "totals": totals, "footer_label": "Packing Slip %s" % number, "extras": EXTRAS_PACKING}


def shipping_order(lines=None, rows=None, weight="245.00 kg", packages="1", number="NC-EXP-53496"):
    lines = lines or [{"code": i["code"], "desc": i["desc"], "qty": i["qty"], "kg": i["kg"] * i["qty"]} for i in GOODS]
    body = rows or [[l["code"], l["desc"], str(l["qty"]), format(l["kg"], ".2f")] for l in lines]
    return {"layout": "classic", "title": "Shipping Order", "issuer": SUPPLIER,
            "meta": [["Number", number], ["Date", "03/15/2025"], ["Pickup date", "03/15/2025"], ["Deliver by", "03/20/2025"], ["Order no.", T["so"]], ["Tracking no.", T["tracking"]]],
            "parties": [["CONSIGNEE", _party(BUYER)], ["CARRIER", [T["carrier"]]]],
            "columns": [["Item", 45, "l"], ["Description", 118, "l"], ["Qty", 482, "r"], ["Weight (kg)", 552, "r"]], "rows": body,
            "totals": [["Packages", packages, False], ["Total weight", weight, False], ["Freight terms", "Prepaid", False], ["Freight", money(25.0), True]], "footer_label": "Shipping Order %s" % number, "extras": EXTRAS_SHIPPING}


def credit_note(items=None, orig=None, sym="£", number="CN-80001", reason="Returned goods", freight=25.0):
    items = items or GOODS
    body = [[i["code"], i["desc"], str(i["qty"]), money(i["price"], sym), money(i["qty"] * i["price"], sym)] for i in items]
    return {"layout": "classic", "title": "Credit Note", "issuer": SUPPLIER,
            "meta": [["Number", number], ["Date", "03/20/2025"], ["Customer ID", T["cust"]], ["Original invoice", orig or T["inv"]], ["Reason", reason]],
            "parties": [["BILL TO", _party(BUYER)]], "columns": [["Item", 45, "l"], ["Description", 118, "l"], ["Qty", 380, "r"], ["Unit price", 470, "r"], ["Amount", 552, "r"]], "rows": body,
            "totals": _totals(items, sym, freight), "footer_label": "Credit Note %s" % number, "extras": EXTRAS_CREDIT}


# ------------------------------------------------------------------------------------------------------------------ documents
def _g(**kw):
    return goods_received_note(**kw)


def _tyre(received=None, ordered=None, rejected=0, code="TI-M101"):
    base = TYRES[0]
    return {"code": code, "desc": base["desc"], "ordered": ordered if ordered is not None else base["qty"], "received": received if received is not None else base["qty"], "rejected": rejected}


def _second(code="TI-M102"):
    b = TYRES[1]
    return {"code": code, "desc": b["desc"], "ordered": b["qty"], "received": b["qty"], "rejected": 0}


DOCUMENTS = {
    # --- GRN / PO
    "po_base": ("purchase_order", lambda: purchase_order()),
    "po_classic": ("purchase_order", lambda: purchase_order(layout="classic")),
    "grn_base": ("goods_received_note", lambda: _g()),
    "grn_ordered_differs": ("goods_received_note", lambda: _g(items=[_tyre(ordered=500, received=500), _second()])),
    "grn_partial": ("goods_received_note", lambda: _g(items=[_tyre(received=468), _second()])),
    "grn_over": ("goods_received_note", lambda: _g(items=[_tyre(received=600), _second()])),
    "grn_no_po_ref": ("goods_received_note", lambda: _g(po=None)),
    "grn_other_po_ref": ("goods_received_note", lambda: _g(po="PO905502")),
    "grn_extra_item": ("goods_received_note", lambda: _g(items=[_tyre(), _tyre(code="TI-M199")])),
    "grn_ambiguous_dates": ("goods_received_note", lambda: _g(date="04/05/2024", order_date="03/04/2024")),
    "grn_missing_cell": ("goods_received_note", lambda: _g(rows=[["TI-M101", "Road Tyre 700x25", "550", "550", "0", "550"], ["TI-M102", "Mountain Tyre 26in", "550", None, "0", "550"]])),
    # --- invoice / packing slip / shipping order
    "inv_base": ("invoice", lambda: invoice()),
    "inv_uom_ea": ("invoice", lambda: invoice(uom="EA")),
    "ps_base": ("packing_slip", lambda: packing_slip()),
    "ps_sidebar": ("packing_slip", lambda: packing_slip(layout="sidebar")),
    "ps_short9": ("packing_slip", lambda: packing_slip(lines=[{"code": "BK-R201", "desc": "Road Bike Frame 54cm", "ordered": 9, "shipped": 9, "backordered": 0},
                                                                {"code": "HL-K330", "desc": "Helmet Pro, M", "ordered": 20, "shipped": 20, "backordered": 0}])),
    "ps_short_unexplained": ("packing_slip", lambda: packing_slip(number="NC-PS-50244", lines=[{"code": "BK-R201", "desc": "Road Bike Frame 54cm", "ordered": 10, "shipped": 9, "backordered": 0},
                                                                                              {"code": "HL-K330", "desc": "Helmet Pro, M", "ordered": 20, "shipped": 20, "backordered": 0}])),
    "ps_partial": ("packing_slip", lambda: packing_slip(number="NC-PS-50242", lines=[{"code": "BK-R201", "desc": "Road Bike Frame 54cm", "ordered": 10, "shipped": 6, "backordered": 4},
                                                                                      {"code": "HL-K330", "desc": "Helmet Pro, M", "ordered": 20, "shipped": 20, "backordered": 0}])),
    "ps_second_shipment": ("packing_slip", lambda: packing_slip(number="NC-PS-50243", lines=[{"code": "BK-R201", "desc": "Road Bike Frame 54cm", "ordered": 10, "shipped": 4, "backordered": 0}])),
    "ps_uom_box": ("packing_slip", lambda: packing_slip(uom="BOX")),
    "ps_no_link_refs": ("packing_slip", lambda: packing_slip(so=False, po=False)),
    "ps_weight": ("packing_slip", lambda: packing_slip(weight="245.00 kg")),
    "ps_weight_two_packages": ("packing_slip", lambda: packing_slip(weight="260.00 kg", packages="2")),
    "so_base": ("shipping_order", lambda: shipping_order()),
    "so_qty12": ("shipping_order", lambda: shipping_order(lines=[{"code": "BK-R201", "desc": "Road Bike Frame 54cm", "qty": 12, "kg": 150.0}, {"code": "HL-K330", "desc": "Helmet Pro, M", "qty": 20, "kg": 8.0}])),
    "so_missing_cell": ("shipping_order", lambda: shipping_order(rows=[["BK-R201", "Road Bike Frame 54cm", "10", "125.00"], ["HL-K330", "Helmet Pro, M", "20", None]])),
    # --- credit notes
    "cn_full": ("credit_note", lambda: credit_note()),
    "cn_partial": ("credit_note", lambda: credit_note(items=[{"code": "BK-R201", "desc": "Road Bike Frame 54cm", "qty": 4, "price": 140.00}], freight=0.0)),
    "cn_over": ("credit_note", lambda: credit_note(items=[{"code": "BK-R201", "desc": "Road Bike Frame 54cm", "qty": 12, "price": 140.00}, GOODS[1]])),
    "cn_other_invoice": ("credit_note", lambda: credit_note(orig="INV-70009")),
    "cn_dollar": ("credit_note", lambda: credit_note(sym="$")),
}

# ------------------------------------------------------------------------------------------------------------------ cases
# expected: category (overall result category or None when refused) · eligibility · refusal codes · finding outcomes (finding_id -> outcome).  An INTENDED result, not a measurement.
M = "matched_within_checked_scope"
PM = "potential_mismatch"
ID = "insufficient_data"
NC = "not_comparable"


def case(cid, pair, a, b, intent, category, finding=None, refusal=None, synthetic_layout_note=None, relationship="fixture", tags=()):
    return {"case_id": cid, "pair_id": pair, "A": a, "B": b, "intent": intent, "relationship": relationship, "tags": list(tags),
            "expected": {"eligibility": "refused" if refusal else "eligible", "refusal_codes": refusal or [], "category": category, "finding_outcomes": finding or {}}}


CASES = [
    # ---- GRN <-> PO (first implementation and validation target)
    case("G01_grn_po_matched", "grn_po", "grn_base", "po_base", "Correctly matching GRN and PO (same sidebar template).", M,
         {"GP-01": "MATCH", "GP-12:TI-M101": "MATCH", "GP-13:TI-M101": "MATCH", "GP-12:TI-M102": "MATCH", "GP-13:TI-M102": "MATCH", "GP-03": "MISSING_VALUE"}, tags=["matching", "same_template"]),
    case("G02_grn_po_different_layouts", "grn_po", "grn_base", "po_classic", "Matching GRN and PO printed with DIFFERENT layouts (sidebar GRN, classic PO).", M,
         {"GP-01": "MATCH", "GP-12:TI-M101": "MATCH", "GP-13:TI-M101": "MATCH"}, tags=["matching", "different_layouts"]),
    case("G03_grn_ordered_quantity_differs", "grn_po", "grn_ordered_differs", "po_base", "The GRN prints ordered 500 while the PO says 550: a genuine discrepancy under an assumed relationship.", PM,
         {"GP-12:TI-M101": "MISMATCH", "GP-13:TI-M101": "REQUIRES_REVIEW"}, tags=["quantity_discrepancy"]),
    case("G04_grn_partial_receipt", "grn_po", "grn_partial", "po_base", "Partial receipt: 468 of 550 received. Documented partial receipts are for a human, not an automatic error.", PM,
         {"GP-12:TI-M101": "MATCH", "GP-13:TI-M101": "REQUIRES_REVIEW", "GP-13:TI-M102": "MATCH"}, tags=["partial_receipt"]),
    case("G05_grn_over_receipt", "grn_po", "grn_over", "po_base", "Over-receipt alert: 600 received against 550 ordered.", PM, {"GP-13:TI-M101": "REQUIRES_REVIEW"}, tags=["over_receipt"]),
    case("G06_grn_missing_po_reference", "grn_po", "grn_no_po_ref", "po_base", "The GRN does not print a PO reference: the link reference is MISSING, nothing else may rescue the match.", ID,
         {"GP-01": "MISSING_VALUE"}, tags=["missing_field"]),
    case("G07_grn_other_po_reference", "grn_po", "grn_other_po_ref", "po_base", "The fixture ASSUMES the pair, yet the GRN cites PO905502: the engine must report the difference, not trust the assumption.", PM,
         {"GP-01": "MISMATCH"}, tags=["assumption_is_not_proof"]),
    case("G08_grn_item_not_on_po", "grn_po", "grn_extra_item", "po_base", "The GRN lists an item the PO does not and omits one the PO has.", PM,
         {"GP-10:TI-M199": "REQUIRES_REVIEW", "GP-10:TI-M102": "REQUIRES_REVIEW"}, tags=["item_coverage"]),
    case("G09_grn_ambiguous_dates", "grn_po", "grn_ambiguous_dates", "po_base", "The GRN dates (04/05/2024, 03/04/2024) are day/month ambiguous: supporting date checks must say AMBIGUOUS.", M,
         {"GP-04": "AMBIGUOUS", "GP-05": "AMBIGUOUS", "GP-01": "MATCH"}, tags=["ambiguous_values"]),
    case("G10_grn_suspicious_table_row", "grn_po", "grn_missing_cell", "po_base", "A GRN row lacks its Received cell: the table row is suspicious and must not be called matched.", ID, {}, tags=["suspicious_table_row"]),
    case("G11_refused_document", "grn_po", "REFUSED_DEMO_D", "po_base", "The classifier safely refuses a non-trade document: the refusal is preserved and nothing is compared.", None, refusal=["DOCUMENT_NOT_PROCESSED"], tags=["classifier_refusal"]),
    case("G12_unsupported_combination", None, "po_base", "inv_base", "Purchase order <-> invoice is NOT a configured pair: refused, never added silently.", None, refusal=["PAIR_NOT_CONFIGURED"], tags=["unsupported_pair"]),
    case("G13_unresolved_relationship", "grn_po", "grn_base", "po_base", "Same clean documents but NO declared relationship: an authoritative comparison is refused.", None, refusal=["RELATIONSHIP_UNRESOLVED"], relationship="none", tags=["unresolved_relationship"]),
    # ---- Invoice <-> Packing Slip (linked synthetic fixture set)
    case("IP01_invoice_packing_same_template", "invoice_packing_slip", "inv_base", "ps_base", "Matching invoice and packing slip printed with the SAME visual template.", M,
         {"IP-01": "MATCH", "IP-02": "MATCH", "IP-12:BK-R201": "MATCH", "IP-12:HL-K330": "MATCH"}, tags=["matching", "same_template"]),
    case("IP02_invoice_packing_different_layouts", "invoice_packing_slip", "inv_base", "ps_sidebar", "Matching invoice (classic) and packing slip (sidebar): equality never depends on the template.", M,
         {"IP-01": "MATCH", "IP-12:BK-R201": "MATCH"}, tags=["matching", "different_layouts"]),
    case("IP03_invoice_packing_quantity_discrepancy", "invoice_packing_slip", "inv_base", "ps_short9", "Invoice 10, but the packing slip says 9 ordered and 9 shipped (no shortfall): an undocumented quantity difference.", PM,
         {"IP-12:BK-R201": "MISMATCH", "IP-12:HL-K330": "MATCH"}, tags=["quantity_discrepancy"]),
    case("IP03b_invoice_packing_short_shipment_no_backorder", "invoice_packing_slip", "inv_base", "ps_short_unexplained", "Packing slip: 10 ordered, 9 shipped, 0 backordered. A short shipment nobody explains is for a human, not a verdict.", PM,
         {"IP-12:BK-R201": "REQUIRES_REVIEW"}, tags=["short_shipment"]),
    case("IP04_invoice_packing_partial_shipment", "invoice_packing_slip", "inv_base", "ps_partial", "Invoice 10; packing slip shipped 6, backordered 4: a documented partial shipment, for a human.", PM,
         {"IP-12:BK-R201": "REQUIRES_REVIEW", "IP-12:HL-K330": "MATCH"}, tags=["partial_shipment"]),
    case("IP05_invoice_packing_different_uom", "invoice_packing_slip", "inv_uom_ea", "ps_uom_box", "Invoice in EA, packing slip in BOX: different units are never converted.", NC,
         {"IP-12:BK-R201": "NOT_COMPARABLE"}, tags=["different_uom"]),
    case("IP06_invoice_packing_missing_link_references", "invoice_packing_slip", "inv_base", "ps_no_link_refs", "The packing slip prints neither the order number nor the PO number: no link reference exists.", ID,
         {"IP-01": "MISSING_VALUE", "IP-02": "MISSING_VALUE"}, tags=["missing_field"]),
    case("IP07a_invoice_with_first_packing_slip", "invoice_packing_slip", "inv_base", "ps_partial", "ONE invoice, FIRST of two packing slips (6 shipped, 4 backordered). Each pair is compared separately.", PM,
         {"IP-12:BK-R201": "REQUIRES_REVIEW"}, tags=["one_to_many"]),
    case("IP07b_invoice_with_second_packing_slip", "invoice_packing_slip", "inv_base", "ps_second_shipment", "The SAME invoice, SECOND packing slip (4 shipped). The engine does not sum shipments.", PM,
         {"IP-12:BK-R201": "REQUIRES_REVIEW", "IP-10:HL-K330": "REQUIRES_REVIEW"}, tags=["one_to_many"]),
    # ---- Invoice <-> Shipping Order
    case("IS01_invoice_shipping_order_matched", "invoice_shipping_order", "inv_base", "so_base", "Matching invoice and shipping order (the shipping-order issuer is not carried by Stage 07).", M,
         {"IS-01": "MATCH", "IS-12:BK-R201": "MATCH", "IS-12:HL-K330": "MATCH", "IS-02": "MISSING_VALUE", "IS-03": "NOT_COMPARABLE"}, tags=["matching"]),
    case("IS02_invoice_shipping_order_quantity", "invoice_shipping_order", "inv_base", "so_qty12", "The shipping order carries 12 against 10 invoiced.", PM, {"IS-12:BK-R201": "MISMATCH"}, tags=["quantity_discrepancy"]),
    case("IS03_invoice_shipping_order_suspicious_row", "invoice_shipping_order", "inv_base", "so_missing_cell", "A shipping-order row lacks its weight cell: table alignment is suspicious, so the row must not be trusted.", ID, {}, tags=["suspicious_table_row"]),
    # ---- Packing Slip <-> Shipping Order
    case("PS01_packing_shipping_order_matched", "packing_slip_shipping_order", "ps_weight", "so_base", "Matching packing slip and shipping order including package count and total weight.", M,
         {"PS-01": "MATCH", "PS-12:BK-R201": "MATCH", "PS-03": "MATCH", "PS-04": "MATCH"}, tags=["matching"]),
    case("PS02_packing_shipping_order_packages_and_weight", "packing_slip_shipping_order", "ps_weight_two_packages", "so_base", "Package count (2 vs 1) and total weight (260 vs 245 kg) differ: meaning may differ, so a human decides.", PM,
         {"PS-03": "REQUIRES_REVIEW", "PS-04": "REQUIRES_REVIEW", "PS-12:BK-R201": "MATCH"}, tags=["package_data"]),
    case("PS03_packing_shipping_order_partial", "packing_slip_shipping_order", "ps_partial", "so_base", "The packing slip documents a partial shipment (6 of 10) while the shipping order lists 10.", PM,
         {"PS-12:BK-R201": "REQUIRES_REVIEW"}, tags=["partial_shipment"]),
    # ---- Credit Note <-> Invoice
    case("CI01_credit_note_full", "credit_note_invoice", "cn_full", "inv_base", "A credit note that repeats the whole invoice (same reference, quantities, prices, total).", M,
         {"CI-01": "MATCH", "CI-04": "MATCH", "CI-05": "MATCH", "CI-12:BK-R201": "MATCH", "CI-12:HL-K330": "MATCH"}, tags=["matching"]),
    case("CI02_credit_note_partial", "credit_note_invoice", "cn_partial", "inv_base", "A partial credit (4 of 10 frames): legitimate, but never confirmed automatically.", PM,
         {"CI-12:BK-R201": "REQUIRES_REVIEW", "CI-05": "REQUIRES_REVIEW"}, tags=["partial_credit"]),
    case("CI03_credit_note_exceeds_invoice", "credit_note_invoice", "cn_over", "inv_base", "The credit note credits 12 against 10 invoiced: needs context, not a financial action.", PM,
         {"CI-12:BK-R201": "REQUIRES_REVIEW", "CI-05": "REQUIRES_REVIEW"}, tags=["credit_exceeds_invoice"]),
    case("CI04_credit_note_other_invoice_reference", "credit_note_invoice", "cn_other_invoice", "inv_base", "The credit note cites INV-70009 while the declared invoice is INV-70001.", PM, {"CI-01": "MISMATCH"}, tags=["assumption_is_not_proof"]),
    case("CI05_credit_note_currency_symbol_differs", "credit_note_invoice", "cn_dollar", "inv_base", "Credit note amounts use '$', the invoice '£': different currencies are never converted.", NC,
         {"CI-04": "NOT_COMPARABLE", "CI-05": "NOT_COMPARABLE"}, tags=["currency_differs"]),
    # ---- more unsupported / refused
    case("U02_unsupported_credit_note_po", None, "cn_full", "po_base", "Credit note <-> purchase order is not a configured pair.", None, refusal=["PAIR_NOT_CONFIGURED"], tags=["unsupported_pair"]),
]
