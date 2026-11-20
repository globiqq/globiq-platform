from globiq_ocr.layout import build_lines
from globiq_ocr.tables import detect_tables, line_item_candidates
from globiq_ocr.types import Box, Word

COLS = {"Description": 100, "Qty": 1100, "Unit": 1350, "Net Weight": 1600, "Amount": 2000}


def W(t, x, y, h=40):
    return Word(t, Box(x, y, x + 22 * len(t), y + h), 95.0)


def row(y, cells):
    words = []
    for x, text in cells:
        cx = x
        for t in text.split():
            words.append(W(t, cx, y))
            cx += 22 * len(t) + 18
    return words


def header(y):
    return row(y, [(x, name) for name, x in COLS.items()])


def page_lines(words, page=0):
    return build_lines(words, page)


ITEMS = [
    row(300, [(100, "Fresh Oranges Grade A"), (1100, "100"), (1350, "CTN"), (1600, "1,500"), (2000, "4,500.00")]),
    row(370, [(100, "Fresh Lemons"), (1100, "60"), (1350, "CTN"), (1600, "900"), (2000, "2,100.00")]),
    row(440, [(100, "Fresh Lemons"), (1100, "40"), (1350, "CTN"), (1600, "600"), (2000, "1,400.00")]),
]


def test_basic_table_rows_and_columns():
    words = header(200) + sum(ITEMS, []) + row(520, [(100, "Total"), (1100, "200"), (2000, "8,000.00")])
    t = detect_tables([page_lines(words)])
    assert len(t) == 1
    rows = t[0].rows
    items = [r for r in rows if r.role == "item"]
    assert len(items) == 3  # identical descriptions stay separate rows
    assert items[0].cells["item_description"].raw_text == "Fresh Oranges Grade A"
    assert items[0].cells["quantity"].raw_text == "100"
    assert items[0].cells["uom"].raw_text == "CTN"
    assert items[0].cells["net_weight"].raw_text == "1,500"
    assert rows[-1].role == "total"


def test_wrapped_description_joined():
    words = header(200) + row(300, [(100, "Fresh Oranges Grade A"), (1100, "100"), (1350, "CTN"),
                                    (1600, "1,500"), (2000, "4,500.00")]) + row(350, [(100, "Valencia late season")])
    items = detect_tables([page_lines(words)])[0].rows
    assert len(items) == 1
    assert items[0].cells["item_description"].raw_text == "Fresh Oranges Grade A Valencia late season"


def test_table_continues_on_next_page_with_repeated_header():
    p1 = page_lines(header(200) + sum(ITEMS[:2], []), 0)
    p2 = page_lines(header(150) + row(250, [(100, "Fresh Lemons"), (1100, "40"), (1350, "CTN"), (1600, "600"),
                                            (2000, "1,400.00")]) + row(320, [(100, "Total"), (1100, "200")]), 1)
    t = detect_tables([p1, p2])
    assert len(t) == 1 and t[0].pages == [0, 1]
    items = [r for r in t[0].rows if r.role == "item"]
    assert [r.index for r in items] == [0, 1, 2]
    assert all(r.cells["item_description"].raw_text != "Description" for r in t[0].rows)


def test_stops_at_footer_label():
    words = header(200) + ITEMS[0] + row(400, [(100, "Total Gross Weight: 2,600 kg")])
    t = detect_tables([page_lines(words)])
    assert len(t[0].rows) == 1


def test_line_item_candidates():
    t = detect_tables([page_lines(header(200) + ITEMS[0])])
    cands = line_item_candidates(t, "A")
    fields = {c.field: c for c in cands}
    assert fields["quantity"].raw_text == "100" and fields["quantity"].row_ref == 0
    assert fields["quantity"].label_text == "Qty" and fields["quantity"].link == "table_cell"


def test_no_table_without_header():
    assert detect_tables([page_lines(sum(ITEMS, []))]) == []


def test_header_cells_close_together_are_split_by_synonym():
    # "Unit" and "Cartons" so close they form one segment; "Net Weight (kg)" has a unit suffix
    words = row(200, [(100, "Description"), (1100, "Qty"), (1300, "Unit"), (1420, "Cartons"),
                      (1650, "Net Weight (kg)")])
    words += row(300, [(100, "Dried Dates"), (1100, "1,270"), (1300, "CTN"), (1420, "211"), (1650, "13,276.90")])
    t = detect_tables([page_lines(words)])
    assert [c.column for c in t[0].header] == ["item_description", "quantity", "uom", "package_count",
                                                 "net_weight"]
    cells = t[0].rows[0].cells
    assert cells["uom"].raw_text == "CTN" and cells["package_count"].raw_text == "211"


def test_cell_word_order_with_uneven_word_tops():
    words = header(200) + [Word("Steel", Box(100, 300, 210, 340), 95.0), Word("Bolts", Box(230, 312, 340, 340), 95.0),
                           Word("M12", Box(360, 296, 440, 340), 95.0), Word("x", Box(460, 318, 480, 340), 95.0),
                           Word("80", Box(500, 300, 540, 340), 95.0), Word("100", Box(1100, 300, 1170, 340), 95.0),
                           Word("PCS", Box(1350, 300, 1430, 340), 95.0)]
    t = detect_tables([page_lines(words)])
    assert t[0].rows[0].cells["item_description"].raw_text == "Steel Bolts M12 x 80"


def test_long_description_stays_in_its_column():
    # boxes taken from a real page: "60x60" starts past the midpoint between the two header centres
    B = lambda t, x0, x1, y: Word(t, Box(x0, y, x1, y + 40), 95.0)
    hdr = [B("Description", 220, 470, 1000), B("Qty", 785, 861, 1000), B("Unit", 950, 1039, 1000),
           B("Cartons", 1092, 1261, 1000)]
    body = [B("Ceramic", 219, 380, 1100), B("Floor", 395, 500, 1100), B("Tiles", 515, 595, 1100),
            B("60x60", 611, 735, 1100), B("8,293", 786, 900, 1100), B("SQM", 949, 1040, 1100),
            B("360", 1093, 1160, 1100),
            B("Dried", 220, 320, 1180), B("Dates", 335, 450, 1180), B("6,581", 786, 900, 1180),
            B("CTN", 949, 1030, 1180), B("313", 1093, 1160, 1180)]
    cells = detect_tables([page_lines(hdr + body)])[0].rows[0].cells
    assert cells["item_description"].raw_text == "Ceramic Floor Tiles 60x60"
    assert cells["quantity"].raw_text == "8,293"


def test_right_aligned_numbers_assigned_by_gutters():
    hdr = row(200, [(100, "Description"), (900, "Qty"), (1300, "Amount")])
    # amounts right-aligned under a short header: they start left of the header's left edge
    body = row(300, [(100, "Apples"), (900, "5"), (1200, "12,450.00")]) + row(370, [(100, "Pears"), (900, "7"),
                                                                                     (1290, "90.00")])
    rows_ = detect_tables([page_lines(hdr + body)])[0].rows
    assert rows_[0].cells["amount"].raw_text == "12,450.00"
    assert "amount" not in rows_[0].cells["quantity"].raw_text


def test_misread_header_in_confirmed_row_is_fuzzy_matched():
    hdr = row(200, [(100, "Description"), (1100, "Oty"), (1350, "Unit"), (1600, "Net Weight"), (2000, "Amount")])
    t = detect_tables([page_lines(hdr + ITEMS[0])])
    assert [c.column for c in t[0].header][:2] == ["item_description", "quantity"]


def test_unlabelled_column_kept_separate():
    # the "Qty" header was not read at all (blurred page)
    hdr = row(200, [(100, "Description"), (1350, "Unit"), (1600, "Net Weight"), (2000, "Amount")])
    cells = detect_tables([page_lines(hdr + ITEMS[0])])[0].rows[0].cells
    assert cells["uom"].raw_text == "CTN"
    assert "100" not in cells["uom"].raw_text


def test_header_words_split_at_body_gutter():
    # "Unit" (uom) and "Price" (unit price) printed close together read as one "Unit Price" header
    hdr = row(200, [(100, "Description"), (1100, "Qty"), (1350, "Unit"), (1460, "Price"), (1800, "Amount")])
    body = row(300, [(100, "Steel Bolts"), (1100, "40"), (1350, "PCS"), (1460, "35.82"), (1800, "1,432.80")])
    body += row(370, [(100, "Copper Wire"), (1100, "12"), (1350, "M"), (1460, "79.10"), (1800, "949.20")])
    t = detect_tables([page_lines(hdr + body)])[0]
    cols = [c.column for c in t.header]
    assert "uom" in cols and "unit_price" in cols
    assert t.rows[0].cells["uom"].raw_text == "PCS" and t.rows[0].cells["unit_price"].raw_text == "35.82"


def test_header_not_split_when_parts_duplicate_existing_columns():
    hdr = row(200, [(100, "Description"), (900, "Qty"), (1050, "UOM"), (1200, "UNIT PRICE"), (1650, "Amount")])
    body = row(300, [(100, "Steel Bolts"), (900, "40"), (1050, "PCS"), (1200, "35.82"), (1650, "1,432.80")])
    t = detect_tables([page_lines(hdr + body)])[0]
    assert [c.column for c in t.header] == ["item_description", "quantity", "uom", "unit_price", "amount"]
    assert t.rows[0].cells["unit_price"].raw_text == "35.82"


def test_footer_total_without_numeric_cell_ends_table():
    words = header(200) + ITEMS[0] + row(400, [(100, "TOTAL DUE AED 1,027,263.55")])
    t = detect_tables([page_lines(words)])
    assert [r.role for r in t[0].rows] == ["item"]


def test_narrow_gap_inside_cell_is_not_a_column():
    # a monospaced HS code read as two words with a gap of ~0.9 word heights
    hdr = row(200, [(100, "Description"), (700, "HS Code"), (1100, "Qty"), (1350, "Unit")])
    body = [Word("Bolts", Box(100, 300, 210, 340), 95.0), Word("3096.22.", Box(700, 300, 880, 340), 95.0),
            Word("64", Box(916, 300, 960, 340), 95.0), Word("40", Box(1100, 300, 1150, 340), 95.0),
            Word("PCS", Box(1350, 300, 1430, 340), 95.0)]
    cells = detect_tables([page_lines(hdr + body)])[0].rows[0].cells
    assert cells["hs_code"].raw_text == "3096.22. 64"
