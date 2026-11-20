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
