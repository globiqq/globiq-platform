"""A minimal, deterministic SpreadsheetML (.xlsx) writer for SYNTHETIC fixtures and tests.

Why not openpyxl: openpyxl cannot write a formula together with its cached result, and the reconciliation engine must be tested against genuine workbooks that carry both (and against
stale caches, formulas without a cache, error cells and hostile package structures). The output is a standard Office Open XML package that Excel, LibreOffice and openpyxl open.

Deterministic: fixed member order, fixed ZIP timestamps, no document properties with clocks.
"""
import io
import zipfile
from datetime import date, datetime
from decimal import Decimal
from xml.sax.saxutils import escape

ZIP_EPOCH = (1980, 1, 1, 0, 0, 0)
STYLE_GENERAL, STYLE_DATE, STYLE_DEC3, STYLE_INT = 0, 1, 2, 3


def col_letter(index):
    """1 -> A, 27 -> AA."""
    out = ""
    while index:
        index, rem = divmod(index - 1, 26)
        out = chr(65 + rem) + out
    return out


def excel_serial(d):
    """Days since 1899-12-30 (the 1900 date system as Excel stores it for dates after 1900-03-01)."""
    if isinstance(d, datetime):
        d = d.date()
    return (d - date(1899, 12, 30)).days


class Cell:
    """value: int | Decimal | float | str | date | bool | None. formula: text without '='. cached: the stored result (None = no cached value). error: '#N/A' etc."""

    __slots__ = ("value", "formula", "cached", "error", "style", "has_cache")

    def __init__(self, value=None, formula=None, cached=None, error=None, style=None, has_cache=True):
        self.value, self.formula, self.cached, self.error, self.style, self.has_cache = value, formula, cached, error, style, has_cache


class Sheet:
    def __init__(self, name, state="visible"):
        self.name, self.state = name, state
        self.cells = {}
        self.merged = []

    def set(self, row, col, value=None, **kw):
        self.cells[(row, col)] = value if isinstance(value, Cell) else Cell(value, **kw)

    def formula(self, row, col, formula, cached, has_cache=True, style=None):
        self.cells[(row, col)] = Cell(None, formula=formula, cached=cached, has_cache=has_cache, style=style)


def _num(v):
    if isinstance(v, bool):
        return "1" if v else "0"
    if isinstance(v, Decimal):
        s = format(v, "f")
        return s.rstrip("0").rstrip(".") if "." in s else s
    if isinstance(v, float):
        return repr(v)
    return str(v)


def _cell_xml(ref, cell):
    style = cell.style
    if cell.error is not None:
        f = "<f>%s</f>" % escape(cell.formula) if cell.formula is not None else ""
        return '<c r="%s" t="e">%s<v>%s</v></c>' % (ref, f, escape(cell.error))
    if cell.formula is not None:
        f = "<f>%s</f>" % escape(cell.formula)
        cached = cell.cached
        s_attr = ' s="%d"' % style if style else ""
        if not cell.has_cache or cached is None:
            return '<c r="%s"%s>%s</c>' % (ref, s_attr, f)
        if isinstance(cached, str):
            return '<c r="%s"%s t="str">%s<v>%s</v></c>' % (ref, s_attr, f, escape(cached))
        return '<c r="%s"%s>%s<v>%s</v></c>' % (ref, s_attr, f, _num(cached))
    v = cell.value
    if v is None:
        return ""
    if isinstance(v, bool):
        return '<c r="%s" t="b"><v>%d</v></c>' % (ref, 1 if v else 0)
    if isinstance(v, (date, datetime)):
        return '<c r="%s" s="%d"><v>%d</v></c>' % (ref, style or STYLE_DATE, excel_serial(v))
    if isinstance(v, (int, float, Decimal)):
        s_attr = ' s="%d"' % style if style else ""
        return '<c r="%s"%s><v>%s</v></c>' % (ref, s_attr, _num(v))
    text = str(v)
    space = ' xml:space="preserve"' if text != text.strip() or "  " in text else ""
    return '<c r="%s" t="inlineStr"><is><t%s>%s</t></is></c>' % (ref, space, escape(text))


def _sheet_xml(sheet):
    rows = {}
    for (r, c), cell in sheet.cells.items():
        rows.setdefault(r, []).append((c, cell))
    max_r = max(rows) if rows else 1
    max_c = max((c for (_, c) in sheet.cells), default=1)
    parts = ['<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n',
             '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">',
             '<dimension ref="A1:%s%d"/>' % (col_letter(max_c), max_r), "<sheetData>"]
    for r in sorted(rows):
        cells = "".join(_cell_xml("%s%d" % (col_letter(c), r), cell) for c, cell in sorted(rows[r], key=lambda x: x[0]))
        parts.append('<row r="%d">%s</row>' % (r, cells))
    parts.append("</sheetData>")
    if sheet.merged:
        parts.append('<mergeCells count="%d">%s</mergeCells>' % (len(sheet.merged), "".join('<mergeCell ref="%s"/>' % m for m in sheet.merged)))
    parts.append("</worksheet>")
    return "".join(parts)


STYLES = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
          '<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
          '<numFmts count="2"><numFmt numFmtId="164" formatCode="mm-dd-yy"/><numFmt numFmtId="165" formatCode="#,##0.000"/></numFmts>'
          '<fonts count="1"><font><sz val="11"/><name val="Calibri"/></font></fonts>'
          '<fills count="2"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill></fills>'
          '<borders count="1"><border><left/><right/><top/><bottom/><diagonal/></border></borders>'
          '<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>'
          '<cellXfs count="4"><xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>'
          '<xf numFmtId="164" fontId="0" fillId="0" borderId="0" xfId="0" applyNumberFormat="1"/>'
          '<xf numFmtId="165" fontId="0" fillId="0" borderId="0" xfId="0" applyNumberFormat="1"/>'
          '<xf numFmtId="3" fontId="0" fillId="0" borderId="0" xfId="0" applyNumberFormat="1"/></cellXfs>'
          '<cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles>'
          '</styleSheet>')


def build_xlsx(sheets, extra_members=None, extra_content_types=""):
    """-> bytes of a .xlsx package. extra_members: {name: bytes} added verbatim (tests use it to build hostile packages)."""
    sheet_overrides = "".join('<Override PartName="/xl/worksheets/sheet%d.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>' % (i + 1)
                              for i in range(len(sheets)))
    content_types = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
                     '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
                     '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
                     '<Default Extension="xml" ContentType="application/xml"/>'
                     '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
                     '<Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>'
                     + sheet_overrides + extra_content_types + "</Types>")
    rels = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>'
            '</Relationships>')
    sheet_entries = "".join('<sheet name="%s" sheetId="%d"%s r:id="rId%d"/>' % (escape(s.name, {'"': "&quot;"}), i + 1, ' state="%s"' % s.state if s.state != "visible" else "", i + 1)
                            for i, s in enumerate(sheets))
    workbook = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
                '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
                '<workbookPr/><sheets>' + sheet_entries + "</sheets></workbook>")
    wb_rels = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
               '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
               + "".join('<Relationship Id="rId%d" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet%d.xml"/>' % (i + 1, i + 1)
                         for i in range(len(sheets)))
               + '<Relationship Id="rId%d" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>' % (len(sheets) + 1)
               + "</Relationships>")
    members = [("[Content_Types].xml", content_types), ("_rels/.rels", rels), ("xl/workbook.xml", workbook), ("xl/_rels/workbook.xml.rels", wb_rels), ("xl/styles.xml", STYLES)]
    members += [("xl/worksheets/sheet%d.xml" % (i + 1), _sheet_xml(s)) for i, s in enumerate(sheets)]
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for name, text in members:
            info = zipfile.ZipInfo(name, ZIP_EPOCH)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o600 << 16
            zf.writestr(info, text.encode("utf-8"))
        for name, data in sorted((extra_members or {}).items()):
            info = zipfile.ZipInfo(name, ZIP_EPOCH)
            info.compress_type = zipfile.ZIP_DEFLATED
            zf.writestr(info, data)
    return buf.getvalue()
