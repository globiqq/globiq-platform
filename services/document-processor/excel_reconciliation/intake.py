"""Workbook intake: safe .xlsx validation and read-only parsing.

Order of checks (each refusal has a stable code and a message that never contains document content):
  1. size and emptiness                       EMPTY_FILE, FILE_TOO_LARGE
  2. legacy / encrypted container (OLE CFB)   LEGACY_OR_ENCRYPTED_WORKBOOK
  3. ZIP package integrity                    NOT_XLSX, CORRUPT_PACKAGE
  4. package bounds (members, sizes, ratio)   PACKAGE_TOO_COMPLEX, ZIP_BOMB_SUSPECTED, UNSAFE_MEMBER_NAME
  5. required parts                           NOT_XLSX
  6. macros / ActiveX                         MACROS_PRESENT
  7. XML DTD / entity declarations            XML_DTD_REFUSED (blocks XXE and entity expansion before any XML parser runs)
  8. parse twice with openpyxl (formulas, cached values), read-only use only; nothing is executed or recalculated
  9. workbook bounds (sheets, rows, columns, cells)   WORKBOOK_TOO_COMPLEX
Ignored with a warning, never followed: external links, data connections, embedded objects.

Nothing is written to disk here: the bytes are parsed from memory.
"""
import hashlib
import io
import re
import zipfile
from dataclasses import dataclass, field
from datetime import date, datetime, time
from decimal import Decimal

LIMITS = {
    "max_bytes": 5 * 1024 * 1024,
    "max_members": 400,
    "max_member_uncompressed": 40 * 1024 * 1024,
    "max_total_uncompressed": 80 * 1024 * 1024,
    "max_ratio": 150,
    "max_sheets": 20,
    "max_rows": 5000,
    "max_cols": 120,
    "max_cells": 250_000,
}
OLE_MAGIC = b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1"
DTD_RE = re.compile(rb"<!\s*(DOCTYPE|ENTITY)", re.IGNORECASE)
ERROR_VALUES = ("#NULL!", "#DIV/0!", "#VALUE!", "#REF!", "#NAME?", "#NUM!", "#N/A", "#GETTING_DATA", "#SPILL!", "#CALC!")


class IntakeError(Exception):
    def __init__(self, code, message):
        super().__init__(message)
        self.code, self.message = code, message


@dataclass
class RawCell:
    """One cell as stored. `formula` is the formula text (with '='), `value` is the stored/cached value (None when absent). Nothing is recalculated."""
    row: int
    col: int
    coord: str
    formula: object = None        # str | None
    value: object = None          # int | float | str | bool | datetime | None
    kind: str = "empty"           # number | text | date | bool | error | empty
    number_format: str = "General"

    @property
    def is_formula(self):
        return self.formula is not None


@dataclass
class SheetData:
    name: str
    state: str
    max_row: int
    max_col: int
    cells: dict = field(default_factory=dict)      # (row, col) -> RawCell
    merged: list = field(default_factory=list)

    def get(self, row, col):
        return self.cells.get((row, col))


@dataclass
class ParsedWorkbook:
    sha256: str
    size_bytes: int
    sheets: list
    date_system: str
    warnings: list

    def sheet(self, name):
        for s in self.sheets:
            if s.name == name:
                return s
        return None


def sha256_hex(data):
    return hashlib.sha256(data).hexdigest()


def display(value):
    """The deterministic display text of a stored value (used for evidence comparison and the grid)."""
    if value is None:
        return ""
    if isinstance(value, bool):
        return "TRUE" if value else "FALSE"
    if isinstance(value, datetime):
        return value.date().isoformat() if value.time() == time(0, 0) else value.isoformat(timespec="seconds")
    if isinstance(value, (date, time)):
        return value.isoformat()
    if isinstance(value, float):
        return repr(value)
    if isinstance(value, Decimal):
        return format(value, "f")
    return str(value)[:500]


def _kind(value, data_type):
    if value is None:
        return "empty"
    if data_type == "e" or (isinstance(value, str) and value in ERROR_VALUES and data_type in ("e", None)):
        return "error"
    if isinstance(value, bool):
        return "bool"
    if isinstance(value, (datetime, date, time)):
        return "date"
    if isinstance(value, (int, float, Decimal)):
        return "number"
    return "text"


def check_package(data):
    """Steps 1-7. Returns the list of warnings. Raises IntakeError on refusal."""
    if not data:
        raise IntakeError("EMPTY_FILE", "the file has 0 bytes")
    if len(data) > LIMITS["max_bytes"]:
        raise IntakeError("FILE_TOO_LARGE", "the file exceeds the local limit of %d MB" % (LIMITS["max_bytes"] // (1024 * 1024)))
    if data[:8] == OLE_MAGIC:
        raise IntakeError("LEGACY_OR_ENCRYPTED_WORKBOOK", "this is a legacy .xls or a password-protected workbook; only unencrypted .xlsx is accepted")
    buf = io.BytesIO(data)
    if not zipfile.is_zipfile(buf):
        raise IntakeError("NOT_XLSX", "the file is not an .xlsx workbook (not an Office Open XML package)")
    try:
        zf = zipfile.ZipFile(buf)
        infos = zf.infolist()
    except (zipfile.BadZipFile, OSError, ValueError):
        raise IntakeError("CORRUPT_PACKAGE", "the workbook package is damaged and cannot be read")
    warnings = []
    with zf:
        if len(infos) > LIMITS["max_members"]:
            raise IntakeError("PACKAGE_TOO_COMPLEX", "the workbook package has too many parts")
        total = 0
        names = set()
        for info in infos:
            name = info.filename
            if name.startswith(("/", "\\")) or ".." in name.replace("\\", "/").split("/") or ":" in name:
                raise IntakeError("UNSAFE_MEMBER_NAME", "the workbook package contains an unsafe part name")
            if info.flag_bits & 0x1:
                raise IntakeError("LEGACY_OR_ENCRYPTED_WORKBOOK", "the workbook package contains encrypted parts")
            if info.file_size > LIMITS["max_member_uncompressed"]:
                raise IntakeError("ZIP_BOMB_SUSPECTED", "a part of the workbook expands beyond the local limit")
            if info.compress_size and info.file_size / max(info.compress_size, 1) > LIMITS["max_ratio"] and info.file_size > 1024 * 1024:
                raise IntakeError("ZIP_BOMB_SUSPECTED", "a part of the workbook has an implausible compression ratio")
            total += info.file_size
            names.add(name)
        if total > LIMITS["max_total_uncompressed"]:
            raise IntakeError("ZIP_BOMB_SUSPECTED", "the workbook expands beyond the local limit")
        if "[Content_Types].xml" not in names or "xl/workbook.xml" not in names:
            raise IntakeError("NOT_XLSX", "the package has no SpreadsheetML workbook part")
        lowered = {n.lower() for n in names}
        if any(n.endswith("vbaproject.bin") for n in lowered) or any(n.startswith("xl/activex/") for n in lowered):
            raise IntakeError("MACROS_PRESENT", "the workbook contains macros or ActiveX controls; only macro-free .xlsx is accepted")
        try:
            ctypes = zf.read("[Content_Types].xml")
        except (zipfile.BadZipFile, OSError, KeyError, RuntimeError):
            raise IntakeError("CORRUPT_PACKAGE", "the workbook package is damaged and cannot be read")
        if b"macroEnabled" in ctypes or b"vbaProject" in ctypes:
            raise IntakeError("MACROS_PRESENT", "the workbook declares macro content; only macro-free .xlsx is accepted")
        for info in infos:
            if info.filename.lower().endswith((".xml", ".rels", ".vml")):
                try:
                    with zf.open(info) as fh:
                        head = fh.read(min(info.file_size, LIMITS["max_member_uncompressed"]))
                except (zipfile.BadZipFile, OSError, RuntimeError, EOFError, ValueError):
                    raise IntakeError("CORRUPT_PACKAGE", "the workbook package is damaged and cannot be read")
                if DTD_RE.search(head):
                    raise IntakeError("XML_DTD_REFUSED", "the workbook contains XML document type or entity declarations, which are refused")
        if any(n.startswith("xl/externallinks/") for n in lowered):
            warnings.append({"code": "EXTERNAL_LINKS_IGNORED", "message": "the workbook refers to other workbooks; those links are never followed and their values are not used"})
        if "xl/connections.xml" in lowered:
            warnings.append({"code": "DATA_CONNECTIONS_IGNORED", "message": "the workbook defines data connections; they are never opened or refreshed"})
        if any(n.startswith("xl/embeddings/") for n in lowered):
            warnings.append({"code": "EMBEDDED_OBJECTS_IGNORED", "message": "the workbook contains embedded objects; they are never opened"})
    return warnings


def parse_workbook(data):
    """Validate and parse. -> ParsedWorkbook. Raises IntakeError."""
    warnings = check_package(data)
    try:
        import openpyxl  # noqa: WPS433 - imported lazily so the package checks above never depend on it
        import warnings as _w
        with _w.catch_warnings():
            _w.simplefilter("ignore")
            wb_f = openpyxl.load_workbook(io.BytesIO(data), data_only=False, read_only=False, keep_links=False, keep_vba=False)
            wb_v = openpyxl.load_workbook(io.BytesIO(data), data_only=True, read_only=False, keep_links=False, keep_vba=False)
    except IntakeError:
        raise
    except Exception:                         # noqa: BLE001 - any parser failure is one honest refusal, never a crash with document content
        raise IntakeError("CORRUPT_WORKBOOK", "the workbook could not be read as a SpreadsheetML workbook")
    worksheets = wb_f.worksheets
    if not worksheets:
        raise IntakeError("NO_WORKSHEETS", "the workbook has no worksheets")
    if len(worksheets) > LIMITS["max_sheets"]:
        raise IntakeError("WORKBOOK_TOO_COMPLEX", "the workbook has more than %d worksheets" % LIMITS["max_sheets"])
    total_cells = 0
    sheets = []
    for ws in worksheets:
        wv = wb_v[ws.title]
        max_row, max_col = ws.max_row or 0, ws.max_column or 0
        if max_row > LIMITS["max_rows"] or max_col > LIMITS["max_cols"]:
            raise IntakeError("WORKBOOK_TOO_COMPLEX", "a worksheet exceeds %d rows or %d columns" % (LIMITS["max_rows"], LIMITS["max_cols"]))
        sd = SheetData(name=ws.title, state=ws.sheet_state, max_row=max_row, max_col=max_col, merged=sorted(str(m) for m in ws.merged_cells.ranges))
        for row in ws.iter_rows(min_row=1, max_row=max_row, max_col=max_col):
            for c in row:
                raw = c.value
                if raw is None:
                    continue
                total_cells += 1
                if total_cells > LIMITS["max_cells"]:
                    raise IntakeError("WORKBOOK_TOO_COMPLEX", "the workbook has more than %d non-empty cells" % LIMITS["max_cells"])
                formula = None
                if c.data_type == "f":
                    formula = raw if isinstance(raw, str) else "{%s}" % type(raw).__name__      # array / data-table formulas: kept as unsupported markers
                    value = wv.cell(row=c.row, column=c.column).value
                    vtype = wv.cell(row=c.row, column=c.column).data_type
                else:
                    value, vtype = raw, c.data_type
                if isinstance(value, str) and len(value) > 2000:
                    value = value[:2000]
                sd.cells[(c.row, c.column)] = RawCell(row=c.row, col=c.column, coord=c.coordinate, formula=formula, value=value, kind=_kind(value, vtype),
                                                      number_format=str(c.number_format or "General")[:80])
        sheets.append(sd)
    epoch = "1904" if getattr(wb_f, "epoch", None) is not None and getattr(wb_f.epoch, "year", 1899) == 1904 else "1900"
    return ParsedWorkbook(sha256=sha256_hex(data), size_bytes=len(data), sheets=sheets, date_system=epoch, warnings=warnings)
