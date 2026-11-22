from globiq_ocr.layout import build_lines, row_order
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


def test_tall_word_does_not_merge_neighbouring_rows():
    words = [W("RECEIPT", 100, 455, h=80),
             W("Rented", 1200, 460), W("on", 1360, 460), W("30", 1600, 460), W("Jul", 1660, 460),
             W("Returned", 1200, 500), W("on", 1400, 500), W("8", 1600, 500), W("Aug", 1640, 500)]
    texts = sorted(l.text for l in build_lines(words, 0))
    assert "Rented on" in texts and "Returned on" in texts
    assert not any("Rented" in t and "Returned" in t for t in texts)


def test_row_order_reads_rows_top_to_bottom_left_to_right():
    lines = build_lines([W("Total", 1200, 300), W("Seller", 100, 100), W("Date:", 1200, 102), W("Buyer", 100, 300)], 0)
    assert [l.text for l in row_order(lines)] == ["Seller", "Date:", "Buyer", "Total"]
