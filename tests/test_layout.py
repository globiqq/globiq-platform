from globiq_ocr.layout import build_lines, find_value_for_label, reading_order
from globiq_ocr.types import Box, Word


def W(t, x, y, w=None, h=40):
    w = w or 22 * len(t)
    return Word(t, Box(x, y, x + w, y + h), 95.0)


def test_build_lines_groups_and_splits():
    words = [W("Invoice", 100, 100), W("No:", 270, 102), W("INV-1", 360, 101),
             W("Date:", 1500, 100), W("2026-03-04", 1630, 100),  # far gap -> separate line
             W("Seller", 100, 200)]
    lines = build_lines(words, page=0)
    texts = sorted(l.text for l in lines)
    assert texts == ["2026-03-04", "Date:", "Invoice No: INV-1", "Seller"] or \
        texts == ["Date: 2026-03-04", "Invoice No: INV-1", "Seller"]
    assert any(l.text == "Invoice No: INV-1" for l in lines)


def test_reading_order_two_columns():
    left = [W("Seller:", 100, 100), W("ACME", 100, 160), W("Cairo", 100, 220)]
    right = [W("Invoice", 1400, 100), W("No:", 1580, 100), W("INV-9", 1680, 100),
             W("Date:", 1400, 160), W("2026-01-02", 1530, 160)]
    below = [W("Description", 100, 600), W("Qty", 1400, 600)]
    lines = build_lines(left + right + below, page=0)
    order = [l.text for l in reading_order(lines)]
    assert order.index("Seller:") < order.index("ACME") < order.index("Cairo") < order.index("Invoice No: INV-9")
    assert order.index("Invoice No: INV-9") < order.index("Date: 2026-01-02") < order.index("Description")


def test_value_same_line_after_colon():
    lines = build_lines([W("Invoice", 100, 100), W("No:", 270, 100), W("INV-1", 360, 100)], 0)
    label = Box(100, 100, 336, 140)
    c = find_value_for_label(label, lines[0], lines)
    assert c[0][0] == "INV-1" and c[0][2] == "same_line"


def test_value_below_label():
    lines = build_lines([W("PO", 100, 100), W("Number", 160, 100), W("PO-7781", 100, 160),
                         W("Other", 900, 300)], 0)
    label_line = [l for l in lines if l.text == "PO Number"][0]
    c = find_value_for_label(label_line.box, label_line, lines)
    assert c[0][0] == "PO-7781" and c[0][2] == "below"


def test_number_between_two_labels():
    lines = build_lines([W("Net", 100, 100), W("Weight", 180, 100), W("2,500", 600, 100),
                         W("Gross", 1000, 100), W("Weight", 1120, 100)], 0)
    for line in lines:
        pass
    net = Box(100, 100, 312, 140)
    gross = Box(1000, 100, 1252, 140)
    line = [l for l in lines if "2,500" in l.text][0]
    net_line = [l for l in lines if l.text == "Net Weight"][0]
    gross_line = [l for l in lines if l.text == "Gross Weight"][0]
    c1 = find_value_for_label(net, net_line, lines, label_boxes=[net, gross])
    c2 = find_value_for_label(gross, gross_line, lines, label_boxes=[net, gross])
    assert c1 and c1[0][0] == "2,500" and c1[0][2] == "between"
    # gross label has nothing to its right; 2,500 lies to its left, so it is only offered to net
    assert c2 == []


def test_blank_value_takes_nothing_from_next_label():
    lines = build_lines([W("PO", 100, 100), W("Number:", 160, 100),
                         W("Incoterms:", 100, 160), W("FOB", 330, 160)], 0)
    label_line = [l for l in lines if l.text.startswith("PO")][0]
    inco = Box(100, 160, 320, 200)
    assert find_value_for_label(label_line.box, label_line, lines, label_boxes=[label_line.box, inco]) == []


def test_reading_order_no_duplicates_with_overlapping_regions():
    lines = build_lines([W("Description", 100, 900), W("Qty", 1000, 900), W("Apples", 100, 980), W("5", 1000, 980),
                         W("Seller:", 100, 100)], 0)
    r1, r2 = Box(90, 890, 1100, 1030), Box(95, 895, 1110, 1035)
    order = reading_order(lines, [r1, r2])
    assert len(order) == len(lines)
    assert [l.text for l in order][0] == "Seller:"


def test_tall_word_does_not_merge_neighbouring_rows():
    words = [W("RECEIPT", 100, 455, h=80),
             W("Rented", 1200, 460), W("on", 1360, 460), W("30", 1600, 460), W("Jul", 1660, 460),
             W("Returned", 1200, 500), W("on", 1400, 500), W("8", 1600, 500), W("Aug", 1640, 500)]
    texts = sorted(l.text for l in build_lines(words, 0))
    assert "Rented on" in texts and "Returned on" in texts
    assert not any("Rented" in t and "Returned" in t for t in texts)
