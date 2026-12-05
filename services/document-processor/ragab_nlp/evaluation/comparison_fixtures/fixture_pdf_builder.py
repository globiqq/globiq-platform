"""Render SYNTHETIC trade-document PDFs (text layer) for the controlled Document Comparison fixtures.

Every company, number and amount is invented. The pages imitate the TWO page layouts the dataset generator uses (a "classic" layout with the issuer top-left and a "sidebar" layout with a
dark issuer column on the left), so that the EXISTING seven stages read them like dataset documents. They are NOT dataset documents and say nothing about real-world accuracy.
The footer line of every page says so. Rendering is deterministic: the same specification gives byte-identical PDF files (checked by the fixture tests).

A document specification (plain dict):
    layout        "classic" | "sidebar"
    title         printed title ("Purchase Order", "Goods Received Note", ...)
    issuer        {"name", "tagline", "lines": [..]}      the party that issued the document (top-left block / sidebar)
    meta          [[label, value], ...]                     the number/date block
    parties       [[heading, [line, ...]], ...]             party blocks ("BILL TO", "SHIP TO", "VENDOR", ...)
    columns       [[header, x, align], ...]                 table columns (x = left edge, align "l" | "r")
    rows          [[cell, ...], ...]                        a cell equal to None is NOT drawn (a genuinely empty cell)
    totals        [[label, value, bold], ...]               label/value pairs under the table
    footer_label  "Purchase Order PO001478"
"""
import sys

sys.dont_write_bytecode = True

import pymupdf

SYNTH_NOTE = "SYNTHETIC TEST DOCUMENT - not a real trade document"
GREY = (0.42, 0.45, 0.50)
DARK = (0.07, 0.09, 0.15)
BAR = (0.12, 0.31, 0.47)
STRIPE = (0.93, 0.95, 0.97)
WHITE = (1, 1, 1)


def _w(text, size, bold=False):
    return pymupdf.get_text_length(text, fontname="hebo" if bold else "helv", fontsize=size)


def _t(page, x, y, text, size=8.6, bold=False, color=DARK, italic=False, right=None):
    font = "hebo" if bold else ("heit" if italic else "helv")
    if right is not None:
        x = right - _w(text, size, bold)
    page.insert_text((x, y), text, fontname=font, fontsize=size, color=color)


def _table(page, spec, y_head, x_left, x_right, head_bar, row_step=21.0, size=8.6):
    cols = spec["columns"]
    if head_bar:
        page.draw_rect(pymupdf.Rect(x_left, y_head - 12, x_right, y_head + 7.5), color=None, fill=BAR)
    for head, x, align in cols:
        if align == "r":
            _t(page, 0, y_head, head, 7.7, True, WHITE if head_bar else DARK, right=x)
        else:
            _t(page, x, y_head, head, 7.7 if head_bar else 8.1, True, WHITE if head_bar else DARK)
    y = y_head + 21
    for i, row in enumerate(spec["rows"]):
        if head_bar and i % 2 == 0:
            page.draw_rect(pymupdf.Rect(x_left, y - 11, x_right, y + 9.5), color=None, fill=STRIPE)
        for (head, x, align), cell in zip(cols, row):
            if cell is None or cell == "":
                continue
            if align == "r":
                _t(page, 0, y, str(cell), size, False, DARK, right=x)
            else:
                _t(page, x, y, str(cell), size, False, DARK)
        y += row_step
    return y


def _totals(page, spec, y, x_label, x_right):
    for label, value, bold in spec.get("totals", []):
        _t(page, x_label, y, label, 9.9 if bold else 8.6, bold)
        _t(page, 0, y, value, 9.9 if bold else 8.6, bold, right=x_right)
        y += 21
    return y


def render_classic(spec, path):
    doc = pymupdf.open()
    page = doc.new_page(width=595.2756, height=841.8898)
    iss = spec["issuer"]
    _t(page, 40, 95, iss["name"], 9.5, True)
    y = 108
    if iss.get("tagline"):
        _t(page, 40, y, iss["tagline"], 8.6, italic=True)
        y += 15
    for line in iss.get("lines", []):
        _t(page, 40, y, line, 8.6)
        y += 12
    title = spec["title"].upper()
    _t(page, 0, 68, title, 22, True, DARK, right=555.6)
    y = 86
    for label, value in spec["meta"]:
        _t(page, 374, y, label, 8.6, color=GREY)
        _t(page, 374 + _w(label, 8.6) + 12, y, value, 8.6, True)
        y += 15
    x_cols = [40, 306]
    for (heading, lines), x in zip(spec["parties"], x_cols):
        _t(page, x, 236, lines[0], 9.5, True)
        yy = 248
        for line in lines[1:]:
            _t(page, x, yy, line, 8.6)
            yy += 12
        _t(page, x, 222, heading, 6.7, color=GREY)  # drawn AFTER the body so the heading stays a block of its own, as in the dataset PDFs
    y_end = _table(page, spec, 315, 39.7, 555.6, True)
    _totals(page, spec, max(y_end + 20, 394), 345, 555.6)
    _extras(page, spec)
    _t(page, 40, 816, spec["footer_label"], 7.5, color=GREY)
    _t(page, 518, 816, "Page 1 / 1", 7.5, color=GREY)
    _t(page, 40, 828, SYNTH_NOTE, 6.5, color=GREY)
    return _save(doc, path)


def render_sidebar(spec, path):
    doc = pymupdf.open()
    page = doc.new_page(width=595.2756, height=841.8898)
    page.draw_rect(pymupdf.Rect(0, 0, 170, 841.8898), color=None, fill=(0.12, 0.23, 0.54))
    iss = spec["issuer"]
    _t(page, 21.6, 65.2, "".join(w[0] for w in iss["name"].split()[:2]).upper(), 12, True, WHITE)
    y = 93.8
    name_lines = iss.get("name_lines") or [iss["name"]]
    for nl in name_lines:
        _t(page, 17, y, nl, 9.5, True, WHITE)
        y += 13.4
    y += 6
    if iss.get("tagline"):
        _t(page, 17, y, iss["tagline"], 8.3, WHITE, italic=True)
        y += 14.4
    for line in iss.get("lines", []):
        _t(page, 17, y, line, 8.3, False, WHITE)
        y += 11.6
    if iss.get("bank"):
        _t(page, 17, 234.8, "BANK DETAILS", 5.9, False, WHITE)
        for i, line in enumerate(iss["bank"]):
            _t(page, 17, 247.4 + i * 10.3, line, 7.6, False, WHITE)
    _t(page, 192.8, 67.8, spec["title"], 22, True, (0.12, 0.23, 0.54))
    y = 94.5
    for label, value in spec["meta"]:
        _t(page, 192.8, y, label, 9.0, color=GREY)
        _t(page, 192.8 + _w(label, 9.0) + 14, y, value, 9.0, True)
        y += 15.55
    y_party = y + 13
    x_cols = [192.8, 382.7]
    for (heading, lines), x in zip(spec["parties"], x_cols):
        _t(page, x, y_party + 15.3, lines[0], 9.9, True)
        yy = y_party + 27.7
        for line in lines[1:]:
            _t(page, x, yy, line, 9.0)
            yy += 12.2
        _t(page, x, y_party, heading, 7.0, color=GREY)  # drawn after the body (see render_classic)
    y_head = spec.get("table_y") or (y_party + 76)
    y_end = _table(page, spec, y_head, 192.8, 555.6, False, row_step=21.4, size=9.0)
    _totals(page, spec, y_end + 20, 408.9, 555.6)
    _extras(page, spec)
    _t(page, 192.8, 816.1, spec["footer_label"], 7.5, color=GREY)
    _t(page, 521.4, 816.1, "Page 1 / 1", 7.5, color=GREY)
    _t(page, 192.8, 828, SYNTH_NOTE, 6.5, color=GREY)
    return _save(doc, path)


def _extras(page, spec):
    for x, y, text, size, tone in spec.get("extras", []):
        _t(page, x, y, text, size, tone == "bold", GREY if tone == "grey" else DARK, italic=(tone == "italic"))


def _save(doc, path):
    doc.set_metadata({})  # no creation date / producer string: the bytes depend only on the specification
    data = doc.tobytes(garbage=4, deflate=True, no_new_id=True)
    doc.close()
    with open(path, "wb") as fh:
        fh.write(data)
    return path


def render(spec, path):
    return {"classic": render_classic, "sidebar": render_sidebar}[spec["layout"]](spec, path)
