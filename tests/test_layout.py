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


def test_table_cells_a_cell_gap_apart_are_separate_lines():
    # table cells are printed about 1.25 line heights apart: ~1.5 word heights between the word boxes
    words = [W("PCS", 100, 100), W("57.09", 226, 100), W("Ball", 500, 100), W("Bearings", 603, 100)]
    assert sorted(l.text for l in build_lines(words, 0)) == ["57.09", "Ball Bearings", "PCS"]


def test_ordinary_word_spaces_keep_a_phrase_together():
    # 0.75 word heights between words: wider than any word space measured inside one printed string (max 0.97)
    words = [W("Frozen", 100, 100), W("Strawberries", 262, 100), W("IQF", 556, 100)]
    assert [l.text for l in build_lines(words, 0)] == ["Frozen Strawberries IQF"]


def test_gap_split_can_be_set_per_call():
    words = [W("PCS", 100, 100), W("57.09", 226, 100)]
    assert [l.text for l in build_lines(words, 0, gap_split=2.5)] == ["PCS 57.09"]


def _spaced(texts, x, y, gap, h=40):
    out = []
    for t in texts:
        out.append(W(t, x, y, h=h))
        x += 22 * len(t) + gap
    return out


def test_widely_spaced_font_is_not_split_into_words():
    # regression (v0.8 test split, layout family 5): a font with word spaces of ~1.25 word heights was cut into
    # single words by a fixed gap of 1.2 heights. The threshold now also scales with the page's own word spacing.
    words = []
    for i in range(6):
        words += _spaced(["Port", "Said,", "Egypt"], 100, 100 + 80 * i, gap=50)
        words += _spaced(["TOTAL", "PACKAGES:"], 900, 100 + 80 * i, gap=50)
    texts = {l.text for l in build_lines(words, 0)}
    assert texts == {"Port Said, Egypt", "TOTAL PACKAGES:"}


def test_page_word_spacing_does_not_merge_cells_of_a_normally_spaced_page():
    words = []
    for i in range(6):
        words += _spaced(["Ball", "Bearings"], 100, 100 + 80 * i, gap=15)
        words += _spaced(["PCS"], 440, 100 + 80 * i, gap=15)  # 61 px = ~1.5 word heights after "Bearings"
    texts = {l.text for l in build_lines(words, 0)}
    assert texts == {"Ball Bearings", "PCS"}
