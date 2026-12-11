"""Workbook intake safety, parsing of formulas / cached values / errors, and deterministic normalization."""
import io
import unittest
import zipfile
from datetime import date
from decimal import Decimal

from excel_reconciliation import formulas as F
from excel_reconciliation.intake import LIMITS, IntakeError, RawCell, parse_workbook
from excel_reconciliation.normalize import header_date, parse_return_expression, reason_category, to_decimal, to_item_key
from excel_reconciliation.xlsx_writer import Cell, Sheet, build_xlsx


def simple_sheet(name="S"):
    s = Sheet(name)
    s.set(1, 1, "Item Code")
    s.set(1, 2, "PO Quantity")
    s.set(2, 1, "X-1")
    s.set(2, 2, 10)
    return s


def code_of(data):
    try:
        parse_workbook(data)
    except IntakeError as err:
        return err.code
    return None


def zip_bytes(members):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for name, data in members.items():
            zf.writestr(name, data)
    return buf.getvalue()


class IntakeRefusals(unittest.TestCase):
    def test_empty_and_too_large(self):
        self.assertEqual(code_of(b""), "EMPTY_FILE")
        self.assertEqual(code_of(b"x" * (LIMITS["max_bytes"] + 1)), "FILE_TOO_LARGE")

    def test_legacy_or_encrypted_container(self):
        self.assertEqual(code_of(b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1" + b"\0" * 600), "LEGACY_OR_ENCRYPTED_WORKBOOK")

    def test_not_a_zip_and_a_pdf(self):
        self.assertEqual(code_of(b"%PDF-1.7 not a workbook"), "NOT_XLSX")
        self.assertEqual(code_of(b"Item Code,PO Quantity\nX-1,10\n"), "NOT_XLSX")

    def test_truncated_package(self):
        data = build_xlsx([simple_sheet()])
        self.assertIn(code_of(data[: len(data) // 2]), ("NOT_XLSX", "CORRUPT_PACKAGE"))

    def test_zip_without_workbook_part(self):
        self.assertEqual(code_of(zip_bytes({"hello.txt": b"hi"})), "NOT_XLSX")

    def test_unsafe_member_name(self):
        data = build_xlsx([simple_sheet()], extra_members={"../evil.xml": b"<x/>"})
        self.assertEqual(code_of(data), "UNSAFE_MEMBER_NAME")

    def test_macros_refused(self):
        data = build_xlsx([simple_sheet()], extra_members={"xl/vbaProject.bin": b"\0" * 64})
        self.assertEqual(code_of(data), "MACROS_PRESENT")
        data = build_xlsx([simple_sheet()], extra_content_types='<Override PartName="/xl/x.bin" ContentType="application/vnd.ms-excel.sheet.macroEnabled.main+xml"/>')
        self.assertEqual(code_of(data), "MACROS_PRESENT")

    def test_dtd_and_entities_refused_before_parsing(self):
        evil = b'<?xml version="1.0"?><!DOCTYPE x [<!ENTITY a "aaaa"><!ENTITY b "&a;&a;&a;">]><x>&b;</x>'
        data = build_xlsx([simple_sheet()], extra_members={"xl/custom.xml": evil})
        self.assertEqual(code_of(data), "XML_DTD_REFUSED")
        xxe = b'<?xml version="1.0"?><!DOCTYPE r [<!ENTITY x SYSTEM "file:///c:/windows/win.ini">]><r>&x;</r>'
        self.assertEqual(code_of(build_xlsx([simple_sheet()], extra_members={"docProps/app.xml": xxe})), "XML_DTD_REFUSED")

    def test_zip_bomb_refused(self):
        data = build_xlsx([simple_sheet()], extra_members={"xl/media/zeros.xml": b"\0" * (LIMITS["max_member_uncompressed"] + 1)})
        self.assertEqual(code_of(data), "ZIP_BOMB_SUSPECTED")
        ratio = build_xlsx([simple_sheet()], extra_members={"xl/media/zeros.bin": b"\0" * (3 * 1024 * 1024)})
        self.assertEqual(code_of(ratio), "ZIP_BOMB_SUSPECTED")

    def test_too_many_sheets_and_rows(self):
        self.assertEqual(code_of(build_xlsx([simple_sheet("S%d" % i) for i in range(LIMITS["max_sheets"] + 1)])), "WORKBOOK_TOO_COMPLEX")
        big = simple_sheet()
        big.set(LIMITS["max_rows"] + 1, 1, "far away")
        self.assertEqual(code_of(build_xlsx([big])), "WORKBOOK_TOO_COMPLEX")

    def test_external_links_are_ignored_with_a_warning(self):
        data = build_xlsx([simple_sheet()], extra_members={"xl/externalLinks/externalLink1.xml": b"<externalLink/>"})
        self.assertIn("EXTERNAL_LINKS_IGNORED", [w["code"] for w in parse_workbook(data).warnings])

    def test_refusal_messages_carry_no_content(self):
        secret = "CONFIDENTIAL-VALUE-123"
        data = build_xlsx([simple_sheet()], extra_members={"xl/vbaProject.bin": secret.encode()})
        with self.assertRaises(IntakeError) as ctx:
            parse_workbook(data)
        self.assertNotIn(secret, ctx.exception.message)


class Parsing(unittest.TestCase):
    def test_formula_cached_value_error_and_missing_cache(self):
        s = Sheet("S")
        s.set(1, 1, "Item Code")
        s.set(2, 1, 4)
        s.set(2, 2, Decimal("2.5"))
        s.formula(2, 3, "A2*B2", Decimal("10"))
        s.formula(2, 4, "A2*B2", None, has_cache=False)
        s.set(2, 5, Cell(error="#N/A"))
        s.set(2, 6, date(2026, 3, 2))
        p = parse_workbook(build_xlsx([s]))
        sh = p.sheet("S")
        self.assertEqual(sh.get(2, 3).formula, "=A2*B2")
        self.assertEqual(sh.get(2, 3).value, 10)
        self.assertEqual(to_decimal(sh.get(2, 3)).state, "VALUE")
        self.assertEqual(to_decimal(sh.get(2, 4)).state, "FORMULA_NO_CACHE")
        self.assertEqual(sh.get(2, 5).kind, "error")
        self.assertEqual(to_decimal(sh.get(2, 5)).state, "ERROR")
        self.assertEqual(sh.get(2, 6).kind, "date")
        self.assertEqual(len(p.sha256), 64)


def cell(value, kind):
    return RawCell(row=1, col=1, coord="A1", value=value, kind=kind)


class Normalization(unittest.TestCase):
    def test_decimals_are_exact(self):
        self.assertEqual(to_decimal(cell(12.375, "number")).value, Decimal("12.375"))
        self.assertEqual(to_decimal(cell(0.1, "number")).value * 3, Decimal("0.3"))
        self.assertEqual(to_decimal(cell(None, "empty")).state, "EMPTY")

    def test_text_numbers(self):
        nv = to_decimal(cell("120", "text"))
        self.assertEqual((nv.state, nv.value, nv.notes), ("VALUE", Decimal(120), ["NUMBER_STORED_AS_TEXT"]))
        self.assertEqual(to_decimal(cell("1,020", "text")).state, "AMBIGUOUS")
        self.assertEqual(to_decimal(cell("twelve", "text")).state, "INVALID")

    def test_item_keys(self):
        self.assertEqual(to_item_key(cell("  syn-0001 ", "text")).value, "SYN-0001")
        self.assertEqual(to_item_key(cell("ORL  0007", "text")).value, "ORL 0007")
        self.assertEqual(to_item_key(cell(1234.0, "number")).value, "1234")
        self.assertEqual(to_item_key(cell(12.5, "number")).state, "INVALID")
        self.assertEqual(to_item_key(cell("00042", "text")).value, "00042")

    def test_return_expressions_keep_the_recorded_reason(self):
        for text, q, reason, cat in (("48 (wrong barcode)", 48, "wrong barcode", "BARCODE_ISSUE_RECORDED"),
                                     ("58  (different package)", 58, "different package", "PACKAGING_DIFFERENCE_RECORDED"),
                                     ("24   (wrong barcode)", 24, "wrong barcode", "BARCODE_ISSUE_RECORDED")):
            r = parse_return_expression(cell(text, "text"))
            self.assertEqual((r["state"], r["quantity"], r["reason_raw"], r["reason_category"], r["raw"]), ("VALUE", Decimal(q), reason, cat, text))
        self.assertEqual(parse_return_expression(cell("see note", "text"))["state"], "UNPARSED")
        self.assertEqual(reason_category("arrived late"), "OTHER_RECORDED_REASON")

    def test_header_dates_are_never_silently_interpreted(self):
        amb = header_date(cell("05/03/2026 return", "text"))
        self.assertEqual((amb["status"], amb["iso"], amb["candidates"]), ("AMBIGUOUS", None, ["2026-03-05", "2026-05-03"]))
        self.assertEqual(header_date(cell("05/03/2026 return", "text"), "MDY")["iso"], "2026-05-03")
        self.assertEqual(header_date(cell("14/04/2026 return", "text"))["status"], "UNIQUE_INTERPRETATION")
        from datetime import datetime
        self.assertEqual(header_date(cell(datetime(2026, 1, 5), "date"))["status"], "EXCEL_DATE")
        self.assertEqual(header_date(cell("TOTAL", "text"))["status"], "NONE")


class Formulas(unittest.TestCase):
    def test_recognised_shapes_only(self):
        self.assertEqual(F.parse("=E9*F9")["op"], "mul")
        self.assertEqual(F.parse("=$E$9-P9")["op"], "sub")
        self.assertEqual(F.parse("=SUM(H9:O9)")["axis"], "row")
        self.assertEqual(F.parse("=SUM(E2:E98)")["axis"], "column")
        for unsupported in ("=VLOOKUP(A1,B:C,2,0)", "=E9*1.15", "=Sheet2!A1", "=[other.xlsx]S!A1", "=SUM(A1:C3)", "=A1*B1*C1"):
            self.assertIsNone(F.parse(unsupported), unsupported)


if __name__ == "__main__":
    unittest.main()
