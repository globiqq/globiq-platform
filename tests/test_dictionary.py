from globiq_ocr.dictionary import DOC_TYPES, FIELDS, TABLE_COLUMNS, TIER1

SPEC_FIELDS = ["supplier_name", "buyer_name", "invoice_number", "po_number", "total_value", "currency",
               "incoterms", "item_description", "quantity", "uom", "net_weight", "gross_weight", "unit_price",
               "supplier_tax_id", "buyer_tax_id", "iban", "swift", "discount", "payment_terms", "hs_code",
               "package_count", "package_type", "cbm", "bl_number", "carrier", "vessel", "container_number",
               "seal_number", "port_of_loading", "port_of_discharge", "shipped_on_board_date", "consignee",
               "destination"]


def test_all_spec_fields_defined():
    assert set(SPEC_FIELDS) <= set(FIELDS)


def test_applicability_from_spec_table():
    a = lambda f, t: FIELDS[f].applicability[t]
    assert a("vessel", "commercial_invoice") == "N"
    assert a("vessel", "bill_of_lading") == "A"
    assert a("invoice_number", "purchase_order") == "N"
    assert a("total_value", "packing_list") == "N"
    assert a("cbm", "packing_list") == "A"
    assert a("po_number", "purchase_order") == "A"
    assert a("consignee", "bill_of_lading") == "A"
    for f in FIELDS.values():
        assert set(f.applicability) >= set(TIER1)
        assert set(f.applicability.values()) <= {"A", "O", "N"}


def test_party_labels_restricted():
    assert "shipper" not in [l.lower() for l in FIELDS["supplier_name"].labels]
    assert "consignee" not in [l.lower() for l in FIELDS["buyer_name"].labels]
    assert "seller" in [l.lower() for l in FIELDS["supplier_name"].labels]


def test_doc_types_tiers():
    assert TIER1 == ["commercial_invoice", "packing_list", "bill_of_lading", "purchase_order"]
    assert len(DOC_TYPES) == 17
    assert DOC_TYPES["receipt"].tier == 2


def test_table_columns():
    for c in ["item_description", "quantity", "uom", "unit_price", "amount", "net_weight", "gross_weight"]:
        assert TABLE_COLUMNS[c]


def test_tier2_fields_from_guide():
    tier2 = {"lc_number": "letter_of_credit", "expiry_date": "letter_of_credit", "presentation_days": "letter_of_credit",
             "country_of_origin": "certificate_of_origin", "certificate_number": "certificate_of_origin",
             "report_number": "inspection_certificate", "inspection_result": "inspection_certificate",
             "acid_number": "customs_declaration", "credit_note_number": "credit_note",
             "original_invoice_reference": "credit_note", "receipt_number": "receipt", "grn_number": "goods_received_note",
             "awb_number": "air_waybill", "shipping_order_number": "shipping_order"}
    for name, dtype in tier2.items():
        f = FIELDS[name]
        assert f.applicability[dtype] == "O"
        assert f.applicability["commercial_invoice"] == "N"
    # an ordinary invoice label must not be captured by a Tier 2 field
    assert "invoice reference" not in FIELDS["original_invoice_reference"].labels
