from globiq_ocr.extract import extract_header_fields, match_labels
from globiq_ocr.layout import build_lines
from globiq_ocr.types import Box, Word


def W(t, x, y, h=40):
    return Word(t, Box(x, y, x + 22 * len(t), y + h), 95.0)


def lines_of(rows):
    words = []
    for x, y, text in rows:
        cx = x
        for t in text.split():
            words.append(W(t, cx, y))
            cx += 22 * len(t) + 18
    return build_lines(words, 0)


def by_field(cands):
    out = {}
    for c in cands:
        out.setdefault(c.field, []).append(c)
    return out


def test_header_fields_same_line_and_below():
    lines = lines_of([(100, 100, "Seller:"), (100, 160, "ACME Trading LLC"),
                      (1400, 100, "Invoice No: INV-00427"), (1400, 160, "Date: 2026-03-04"),
                      (100, 400, "Buyer:"), (100, 460, "Rotterdam Fresh BV"),
                      (1400, 400, "Incoterms: CIF Rotterdam")])
    f = by_field(extract_header_fields({"A": lines}, 0)[0])
    assert f["invoice_number"][0].raw_text == "INV-00427"
    assert f["supplier_name"][0].raw_text == "ACME Trading LLC"
    assert f["buyer_name"][0].raw_text == "Rotterdam Fresh BV"
    assert f["incoterms"][0].raw_text == "CIF Rotterdam"


def test_blank_value_yields_no_candidate():
    lines = lines_of([(100, 100, "PO Number:"), (100, 160, "Incoterms: FOB Shanghai")])
    cands, hits = extract_header_fields({"A": lines}, 0)
    f = by_field(cands)
    assert "po_number" not in f
    assert "po_number" in hits["A"]  # the label was seen


def test_shipper_is_not_supplier():
    lines = lines_of([(100, 100, "Shipper:"), (100, 160, "Ningbo Export Co"), (1400, 100, "Consignee:"),
                      (1400, 160, "Rotterdam Fresh BV")])
    cands, _ = extract_header_fields({"A": lines}, 0)
    f = by_field(cands)
    assert "supplier_name" not in f
    assert f["consignee"][0].raw_text == "Rotterdam Fresh BV"
    assert f["role:shipper"][0].raw_text == "Ningbo Export Co"


def test_amount_value_shaped_and_currency_taken():
    lines = lines_of([(100, 100, "Total Amount: USD 12,450.00")])
    f = by_field(extract_header_fields({"A": lines}, 0)[0])
    assert f["total_value"][0].raw_text == "USD 12,450.00"
    assert f["currency"][0].raw_text == "USD" and f["currency"][0].link == "from_total"


def test_fuzzy_label_match():
    lines = lines_of([(100, 100, "lnvoice No: INV-1")])  # OCR read I as l
    assert [h.field for h in match_labels(lines)] == ["invoice_number"]


def test_generic_tax_id_attributed_to_party_block():
    lines = lines_of([(100, 100, "Seller:"), (100, 160, "ACME Trading LLC"), (100, 220, "Tax ID: 123-456-789")])
    f = by_field(extract_header_fields({"A": lines}, 0)[0])
    assert f["supplier_tax_id"][0].raw_text == "123-456-789"


def test_date_values_shaped():
    for text, want in [("Shipped on Board: 16 Feb 2026", "16 Feb 2026"),
                       ("Shipped on Board: Feb 16 2026", "Feb 16 2026"),
                       ("Shipped on Board: 2026-02-16 at Alexandria", "2026-02-16")]:
        f = by_field(extract_header_fields({"A": lines_of([(100, 100, text)])}, 0)[0])
        assert f["shipped_on_board_date"][0].raw_text == want, text
