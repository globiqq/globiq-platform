"""Field dictionary, document types and table column synonyms (spec sections 5 and 6).

Data only. Applicability codes: A = normally present, O = may appear, N = not applicable.
Column order in APPLICABILITY rows: commercial_invoice, packing_list, bill_of_lading, purchase_order.
"""
from __future__ import annotations

from dataclasses import dataclass, field

TIER1 = ["commercial_invoice", "packing_list", "bill_of_lading", "purchase_order"]


@dataclass(frozen=True)
class DocType:
    name: str
    tier: int
    titles: tuple[str, ...]


DOC_TYPES: dict[str, DocType] = {d.name: d for d in [
    DocType("commercial_invoice", 1, ("commercial invoice", "invoice")),
    DocType("packing_list", 1, ("packing list", "packing specification")),
    DocType("bill_of_lading", 1, ("bill of lading", "ocean bill of lading", "sea waybill")),
    DocType("purchase_order", 1, ("purchase order",)),
    DocType("proforma_invoice", 2, ("proforma invoice", "pro forma invoice", "pro-forma invoice")),
    DocType("letter_of_credit", 2, ("letter of credit", "documentary credit")),
    DocType("collection_document", 2, ("documentary collection", "collection instruction", "bill of exchange")),
    DocType("air_waybill", 2, ("air waybill", "airway bill")),
    DocType("certificate_of_origin", 2, ("certificate of origin",)),
    DocType("inspection_certificate", 2, ("inspection certificate", "certificate of conformity",
                                          "inspection report", "conformity certificate")),
    DocType("health_certificate", 2, ("phytosanitary certificate", "health certificate",
                                      "fumigation certificate", "veterinary certificate")),
    DocType("customs_declaration", 2, ("customs declaration", "import permit", "export declaration")),
    DocType("credit_note", 2, ("credit note", "credit memo")),
    DocType("receipt", 2, ("receipt",)),
    DocType("goods_received_note", 2, ("goods received note", "goods receipt note", "grn")),
    DocType("shipping_order", 2, ("shipping order",)),
    DocType("packing_slip", 2, ("packing slip",)),
]}


@dataclass(frozen=True)
class FieldDef:
    name: str
    level: str       # header | line | shipment
    kind: str        # party code amount number weight text date currency incoterm container iban swift
    labels: tuple[str, ...]
    applicability: dict[str, str] = field(default_factory=dict)


def _f(name, level, kind, app, labels):
    a = dict(zip(TIER1, app.split()))
    for t in DOC_TYPES:
        a.setdefault(t, "O")
    return FieldDef(name, level, kind, tuple(labels), a)


FIELDS: dict[str, FieldDef] = {f.name: f for f in [
    # Party roles: only these labels map to supplier / buyer (spec section 6).
    _f("supplier_name", "header", "party", "A O O A", ["seller", "supplier", "vendor", "exporter"]),
    _f("buyer_name", "header", "party", "A O O A", ["buyer", "importer", "sold to", "customer"]),
    _f("invoice_number", "header", "code", "A O O N",
       ["invoice no", "invoice number", "invoice #", "invoice no.", "inv no", "invoice ref"]),
    _f("po_number", "header", "code", "O O O A",
       ["po no", "po number", "p.o. no", "purchase order no", "purchase order number", "order no", "po #",
        "order number", "po ref"]),
    _f("total_value", "shipment", "amount", "A N N A",
       ["total amount", "grand total", "invoice total", "total value", "total due", "order total", "total"]),
    _f("currency", "header", "currency", "A N O A", ["currency"]),
    _f("incoterms", "header", "incoterm", "A O O A",
       ["incoterms", "incoterm", "terms of delivery", "delivery terms", "trade terms"]),
    _f("item_description", "line", "text", "A A O A", []),
    _f("quantity", "line", "number", "A A O A", []),
    _f("uom", "line", "text", "A A O A", []),
    _f("net_weight", "shipment", "weight", "O A O O", ["total net weight", "net weight", "n.w.", "net wt"]),
    _f("gross_weight", "shipment", "weight", "O A A O",
       ["total gross weight", "gross weight", "g.w.", "gross wt"]),
    _f("unit_price", "line", "amount", "A N N A", []),
    _f("supplier_tax_id", "header", "code", "O N N O",
       ["seller tax id", "seller vat no", "supplier tax id", "exporter tax id", "seller vat number"]),
    _f("buyer_tax_id", "header", "code", "O N N O",
       ["buyer tax id", "buyer vat no", "importer tax id", "buyer vat number"]),
    _f("iban", "header", "iban", "O N N O", ["iban"]),
    _f("swift", "header", "swift", "O N N O", ["swift", "swift code", "bic", "swift/bic"]),
    _f("discount", "shipment", "amount", "O N N O", ["discount"]),
    _f("payment_terms", "header", "text", "O N N A", ["payment terms", "terms of payment", "payment"]),
    _f("hs_code", "line", "code", "O O O A", []),
    _f("package_count", "shipment", "number", "O A A N",
       ["total packages", "no. of packages", "number of packages", "total cartons", "packages"]),
    _f("package_type", "shipment", "text", "O A A N", ["package type", "kind of packages", "type of packing"]),
    _f("cbm", "shipment", "number", "N A O N", ["total cbm", "measurement", "volume", "cbm", "total volume"]),
    _f("bl_number", "header", "code", "O O A N", ["b/l no", "b/l number", "bill of lading no", "bl no", "b/l #"]),
    _f("carrier", "header", "text", "N N A N", ["carrier", "shipping line", "ocean carrier"]),
    _f("vessel", "header", "text", "N N A N", ["vessel", "vessel name", "ocean vessel", "vessel / voyage",
                                               "vessel/voyage"]),
    _f("container_number", "shipment", "container", "O O A N",
       ["container no", "container number", "container #", "cntr no"]),
    _f("seal_number", "shipment", "code", "O O A N", ["seal no", "seal number", "seal #"]),
    _f("port_of_loading", "header", "text", "O O A O", ["port of loading", "pol", "loading port"]),
    _f("port_of_discharge", "header", "text", "O O A O", ["port of discharge", "pod", "discharge port"]),
    _f("shipped_on_board_date", "header", "date", "N N A N",
       ["shipped on board", "on board date", "shipped on board date", "date of shipment on board"]),
    _f("consignee", "header", "party", "O O A O", ["consignee"]),
    _f("destination", "header", "text", "O O O O", ["final destination", "destination", "place of delivery"]),
]}

# Labels that name a party role which must NOT be converted into supplier or buyer.
OTHER_PARTY_ROLES = {"shipper": ["shipper"], "notify_party": ["notify party", "notify"],
                     "ship_to": ["ship to", "deliver to"], "manufacturer": ["manufacturer"]}

# Generic tax labels attributed to the party block they sit under.
GENERIC_TAX_LABELS = ["tax id", "vat no", "vat number", "tax no", "tin"]

TABLE_COLUMNS: dict[str, list[str]] = {
    "item_no": ["no", "no.", "#", "item", "line", "s/n", "sr"],
    "item_code": ["item code", "code", "sku", "part no", "article", "ref"],
    "item_description": ["description", "description of goods", "goods description", "product", "commodity",
                         "item description", "goods"],
    "hs_code": ["hs code", "hs", "h.s. code", "tariff code", "hts"],
    "quantity": ["qty", "quantity", "qty.", "quantities"],
    "uom": ["unit", "uom", "unit of measure", "units"],
    "unit_price": ["unit price", "price", "rate", "price/unit"],
    "amount": ["amount", "total", "line total", "value", "total price", "extended"],
    "package_count": ["cartons", "ctns", "packages", "pkgs", "no. of ctns"],
    "package_type": ["package type", "packing"],
    "net_weight": ["net weight", "net wt", "n.w.", "n.w. (kg)", "net weight (kg)", "nw"],
    "gross_weight": ["gross weight", "gross wt", "g.w.", "g.w. (kg)", "gross weight (kg)", "gw"],
    "cbm": ["cbm", "volume", "measurement", "m3"],
}
# Line-level fields reported from table columns.
LINE_FIELDS_FROM_COLUMNS = {"item_description": "item_description", "quantity": "quantity", "uom": "uom",
                            "unit_price": "unit_price", "hs_code": "hs_code", "net_weight": "net_weight",
                            "gross_weight": "gross_weight", "item_code": "item_code", "amount": "amount",
                            "package_count": "package_count", "cbm": "cbm"}
