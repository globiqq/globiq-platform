"""Orchestration: file in, DocumentResult out (spec section 9)."""
from __future__ import annotations

import dataclasses
import datetime as dt
import hashlib
import json
import re
import tempfile
import time
from dataclasses import dataclass, field
from pathlib import Path

import cv2
import numpy as np

from . import __version__
from .config import Limits, Thresholds
from .dictionary import FIELDS, TIER1, FieldDef
from .doctype import detect_doctype
from .engines import OcrEngine, OcrTimeout, TesseractEngine
from .extract import Candidate, extract_header_fields, match_labels
from .intake import IntakeRejected, validate_file
from .layout import build_lines, reading_order
from .preprocess import Transform, prepare
from .quality import PageQuality, assess_page
from .render import PageImage, load_pages
from .safety import Code, install_redacting_logger, private_workdir
from .schema import (Alternative, BoxOut, CellOut, DocumentResult, Evidence, FieldOut, InputOut, LineOut,
                     Normalized, PageOut, PartyOut, QualityOut, RowOut, RunOut, Score, TableOut, TypeOut,
                     WordOut)
from .states import FieldDecision, PageCoverage, decide_state
from .tables import Table, detect_tables, line_item_candidates
from .types import Box, Line, Word

log = install_redacting_logger()

# Issues that mean part of a page may not have been read; absence cannot be claimed there.
COVERAGE_BLOCKING = {"blurry", "low_contrast", "edge_cut", "occlusion"}
EXTRA_LINE_FIELDS = {
    "item_code": FieldDef("item_code", "line", "code", (), {t: "O" for t in TIER1}),
    "amount": FieldDef("amount", "line", "amount", (), {"commercial_invoice": "A", "packing_list": "N",
                                                        "bill_of_lading": "N", "purchase_order": "A"}),
}
LINE_ONLY = ["item_description", "quantity", "uom", "unit_price", "hs_code"]


@dataclass
class PageWork:
    image: PageImage
    route: str = "ocr"
    status: str = "processed"
    reason: str | None = None
    quality: PageQuality | None = None
    issues: list[str] = field(default_factory=list)
    rotation: int = 0
    deskew: float = 0.0
    lines: dict[str, list[Line]] = field(default_factory=dict)  # pass id -> lines (upright, prepared frame)
    transform: Transform = field(default_factory=Transform)   # uploaded page -> prepared frame
    gray: np.ndarray | None = None                               # prepared grayscale page

    @property
    def index(self) -> int:
        return self.image.index

    primary: str = "A"        # A, B or T: the reading preferred for layout, tables and values

    @property
    def secondary(self) -> str | None:
        return {"A": "B", "B": "A"}.get(self.primary) if self.route == "ocr" else None


def _fd(name: str) -> FieldDef:
    return FIELDS.get(name) or EXTRA_LINE_FIELDS[name]


def _read_page(img: PageImage, engine: OcrEngine, limits: Limits, accept_conf: float = 80.0) -> PageWork:
    w = PageWork(img)
    w.quality = assess_page(img.rgb, img.dpi)
    w.issues = list(w.quality.issues)
    if img.text_words is not None:
        w.route = "text_layer"
        w.lines["T"] = build_lines(img.text_words, img.index)
        w.gray = cv2.cvtColor(img.rgb, cv2.COLOR_RGB2GRAY)
        w.primary = "T"
        return w
    if w.quality.blank:
        w.route = "none"
        return w
    prep = prepare(img.rgb, w.quality, img.dpi)
    w.issues += prep.issues
    w.rotation, w.deskew = prep.rotation_deg, prep.deskew_deg
    w.transform, w.gray = prep.transform, prep.gray_oriented
    deadline = time.monotonic() + limits.page_timeout_s
    try:
        for pass_id, image in (("A", prep.gray_oriented), ("B", prep.cleaned)):
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise OcrTimeout()
            # layout runs in the upright frame; boxes are mapped back to the upload only for output
            w.lines[pass_id] = build_lines(engine.recognize(image, timeout_s=remaining), img.index)
    except OcrTimeout:
        w.status, w.reason, w.lines = "not_processed", "time_limit", {}
        return w
    # prefer the pass with more confidently read text (e.g. the cleaned pass on shadowed pages)
    def strength(pid: str) -> float:
        return sum(len(x.text) for l in w.lines.get(pid, []) for x in l.words
                   if x.conf is not None and x.conf >= accept_conf)
    if strength("B") > 1.1 * strength("A"):
        w.primary = "B"
    return w


def _unread_ink(gray: np.ndarray, label: Box, words: list[Word]) -> bool:
    """Dark pixels next to a label that no OCR word explains."""
    H, W = gray.shape
    h = max(label.height, 10)
    regions = [(label.x1 + 5, label.y0, min(W, label.x1 + 0.3 * W), label.y1),
               (label.x0, label.y1 + 3, min(W, label.x0 + 0.3 * W), min(H, label.y1 + 1.8 * h))]
    for x0, y0, x1, y1 in regions:
        x0, y0, x1, y1 = (int(max(0, v)) for v in (x0, y0, x1, y1))
        if x1 <= x0 or y1 <= y0:
            continue
        dark = (gray[y0:y1, x0:x1] < 128).astype(np.uint8)
        for wd in words:
            b = wd.box
            if b.x1 < x0 or b.x0 > x1 or b.y1 < y0 or b.y0 > y1:
                continue
            dark[int(max(0, b.y0 - 3 - y0)):int(max(0, b.y1 + 3 - y0)),
                 int(max(0, b.x0 - 3 - x0)):int(max(0, b.x1 + 3 - x0))] = 0
        if dark.mean() > 0.004:
            return True
    return False


_TRANSFORMS: dict[int, Transform] = {}


def _box_out(b: Box, page: PageImage, prepared_frame: bool = True) -> BoxOut:
    """Box in the uploaded page's pixel frame. Boxes from layout are in the prepared frame and are mapped back."""
    t = _TRANSFORMS.get(page.index)
    if prepared_frame and t is not None:
        b = t.to_original(b)
    H, W = page.rgb.shape[:2]
    px = [round(b.x0, 1), round(b.y0, 1), round(b.x1, 1), round(b.y1, 1)]
    return BoxOut(px=px, rel=[round(px[0] / W, 5), round(px[1] / H, 5), round(px[2] / W, 5), round(px[3] / H, 5)])


def _evidence(c: Candidate, pages: dict[int, PageImage]) -> Evidence:
    src = "text_layer" if c.pass_id.startswith("T") else "ocr"
    return Evidence(page=c.page, box=_box_out(c.box, pages[c.page]), source=src, pass_id=c.pass_id)


def _text_layer_check(dec: FieldDecision, pages: dict[int, PageImage], engine: OcrEngine) -> None:
    c = dec.chosen
    if c is None or not c.pass_id.startswith("T") or dec.state not in ("extracted", "ambiguous"):
        return
    rgb = pages[c.page].rgb
    b = c.box
    pad = max(6, int(b.height * 0.4))
    y0, y1 = int(max(0, b.y0 - pad)), int(min(rgb.shape[0], b.y1 + pad))
    x0, x1 = int(max(0, b.x0 - pad)), int(min(rgb.shape[1], b.x1 + pad))
    crop = cv2.cvtColor(rgb[y0:y1, x0:x1], cv2.COLOR_RGB2GRAY)
    crop = cv2.resize(crop, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
    crop = cv2.copyMakeBorder(crop, 30, 30, 30, 30, cv2.BORDER_CONSTANT, value=255)
    checker = TesseractEngine(lang=engine.lang, psm=7) if isinstance(engine, TesseractEngine) else engine
    try:
        words = checker.recognize(crop, timeout_s=10)
    except OcrTimeout:
        return
    words = [Word(w.text, Box(w.box.x0 / 2, w.box.y0 / 2, w.box.x1 / 2, w.box.y1 / 2), w.conf) for w in words]
    seen = " ".join(w.text for w in sorted(words, key=lambda w: w.box.x0))
    if re.sub(r"\s", "", seen) != re.sub(r"\s", "", c.raw_text):
        if dec.state == "extracted":
            dec.state = "ambiguous"
        dec.reasons.append("text_layer_mismatch")
        dec.normalized = None
        alt_words = [Word(w.text, Box(w.box.x0 - 15 + x0, w.box.y0 - 15 + y0, w.box.x1 - 15 + x0,
                                      w.box.y1 - 15 + y0), w.conf) for w in words] or c.words
        dec.alternatives.append(Candidate(c.field, seen, c.label_text, alt_words, c.page, c.link, "OCR",
                                          c.row_ref))


def _field_out(fd: FieldDef, dec: FieldDecision, pages: dict[int, PageImage], level: str,
               row_ref: int | None, engine_name: str) -> FieldOut:
    c = dec.chosen
    out = FieldOut(name=fd.name, level=level, row_ref=row_ref, state=dec.state, reasons=dec.reasons)
    if c is not None:
        out.raw_text = c.raw_text
        out.label_text = c.label_text
        out.evidence = [_evidence(c, pages)]
        mc = c.min_conf
        if mc is not None:
            out.score = Score(engine=engine_name, value=round(mc, 2), kind="tesseract_word_conf_min")
    if dec.normalized:
        out.normalized = Normalized(**dec.normalized)
    seen = {out.raw_text}
    for a in dec.alternatives:
        if a.raw_text in seen:
            continue
        seen.add(a.raw_text)
        reason = ("lookalike" if a.pass_id.endswith(":lookalike") else
                  "text_layer_ocr" if a.pass_id == "OCR" else "other_pass_or_location")
        out.alternatives.append(Alternative(raw_text=a.raw_text, reason=reason, evidence=[_evidence(a, pages)]))
    return out


def _rejected(path: Path, reason: str, started: float, engine: OcrEngine, cfg: str,
              given: str | None) -> DocumentResult:
    fields = [FieldOut(name=f.name, level=f.level, state="not_processed", reasons=[reason])
              for f in FIELDS.values()]
    size = path.stat().st_size if path.exists() else 0
    return DocumentResult(
        status="rejected", reason=reason,
        input=InputOut(file_name=path.name, sha256=None, n_bytes=size, format=None, n_pages=0,
                       caller_metadata={"doctype": given} if given else {}),
        run=_run(engine, cfg, started), type=TypeOut(value=given, method="given_by_caller" if given else
                                                     "undetermined", evidence=None),
        fields=fields, uncertainties=[f"file rejected: {reason}"])


def _run(engine: OcrEngine, cfg: str, started: float) -> RunOut:
    return RunOut(component_version=__version__, engine=engine.name, engine_version=engine.version,
                  model_sha256=engine.model_digest, config_sha256=cfg,
                  started_at=dt.datetime.fromtimestamp(started, dt.timezone.utc).isoformat(),
                  duration_s=round(time.time() - started, 3))


def process_file(path: Path, doctype: str | None = None, limits: Limits = Limits(),
                 th: Thresholds = Thresholds(), engine: OcrEngine | None = None) -> DocumentResult:
    path = Path(path)
    started = time.time()
    engine = engine or TesseractEngine()
    cfg = hashlib.sha256(json.dumps({"limits": dataclasses.asdict(limits), "thresholds": dataclasses.asdict(th),
                                     "engine": getattr(engine, "config", "")}, sort_keys=True).encode()).hexdigest()
    try:
        intake = validate_file(path, limits)
    except IntakeRejected as e:
        log.info("file_rejected reason=%s", Code(e.reason))
        return _rejected(path, e.reason, started, engine, cfg, doctype)
    log.info("file_accepted sha256=%s pages=%s", intake.sha256, intake.n_pages)

    old_tmp = tempfile.tempdir
    with private_workdir() as wd:
        tempfile.tempdir = str(wd)  # engine temp files stay in the private directory
        try:
            return _process(path, intake, doctype, limits, th, engine, cfg, started)
        finally:
            tempfile.tempdir = old_tmp


def _process(path, intake, given, limits, th, engine, cfg, started) -> DocumentResult:
    images = load_pages(path, intake, limits)
    pages = {im.index: im for im in images}
    work: list[PageWork] = []
    _TRANSFORMS.clear()
    for im in images:
        t0 = time.monotonic()
        w = _read_page(im, engine, limits, th.accept_word_conf)
        work.append(w)
        _TRANSFORMS[im.index] = w.transform
        log.info("page_done page=%s route=%s status=%s seconds=%s", im.index, Code(w.route), Code(w.status),
                 round(time.monotonic() - t0, 2))

    # tables: primary pass (T or A per page) and secondary pass B
    primary_lines = [w.lines.get(w.primary, []) for w in work]
    secondary_lines = [w.lines.get(w.secondary, []) if w.secondary else [] for w in work]
    tables = detect_tables(primary_lines)
    tables_b = detect_tables(secondary_lines)
    regions: dict[int, list[Box]] = {}
    for t in tables + tables_b:
        for p, r in t.regions.items():
            regions.setdefault(p, []).append(r)

    def in_table(c: Candidate) -> bool:
        return any(c.box.coverage_by(r) > 0.5 for r in regions.get(c.page, []))

    # header / shipment candidates
    header: list[Candidate] = []
    hits_by_page: dict[int, dict[str, Box]] = {}
    for w in work:
        if not w.lines:
            continue
        cands, seen = extract_header_fields(w.lines, w.index)
        header += [c for c in cands if not in_table(c)]
        merged: dict[str, Box] = {}
        for pid in [w.primary] + [p for p in ("T", "A", "B") if p != w.primary]:
            for f, b in seen.get(pid, {}).items():
                if not any(b.coverage_by(r) > 0.5 for r in regions.get(w.index, [])):
                    merged.setdefault(f, b)
        hits_by_page[w.index] = merged
    # totals rows of tables
    for tbl, secondary in ((tables, False), (tables_b, True)):
        for t in tbl:
            for r in t.rows:
                if r.role != "total":
                    continue
                pid = (work[r.page].secondary if secondary else work[r.page].primary) or "B"
                for col, fname in (("amount", "total_value"), ("net_weight", "net_weight"),
                                   ("gross_weight", "gross_weight"), ("package_count", "package_count"),
                                   ("cbm", "cbm")):
                    if col in r.cells:
                        cell = r.cells[col]
                        header.append(Candidate(fname, cell.raw_text, "Total", cell.words, r.page, "table_total",
                                                pid))

    label_fields = {f for hits in hits_by_page.values() for f in hits}
    all_primary = [l for ls in primary_lines for l in ls]
    page_h = images[0].rgb.shape[0] if images else None
    dtype = detect_doctype(all_primary, given, label_fields, page_h)

    coverage: list[PageCoverage] = []
    for w in work:
        full = w.status == "processed" and not (set(w.issues) & COVERAGE_BLOCKING)
        occl = [w.transform.to_prepared(b) for b in w.quality.occlusions] if w.quality else []
        cov = PageCoverage(w.index, w.status == "processed", full, occl, hits_by_page.get(w.index, {}),
                           primary_pass=w.primary)
        coverage.append(cov)

    decisions: list[tuple[FieldDef, FieldDecision, str, int | None]] = []
    found = {c.field for c in header}
    for fd in FIELDS.values():
        if fd.level == "line" and fd.name in LINE_ONLY:
            continue
        cands = [c for c in header if c.field == fd.name]
        if not cands:
            for cov in coverage:
                lb = cov.label_hits.get(fd.name)
                if lb is not None and work[cov.page].lines and work[cov.page].gray is not None:
                    g = work[cov.page].gray
                    words = [x for l in work[cov.page].lines.get(work[cov.page].primary, []) for x in l.words]
                    cov.label_value_ink[fd.name] = _unread_ink(g, lb, words)
        decisions.append((fd, decide_state(fd, dtype.type, cands, coverage, th), fd.level, None))

    # line items
    prim_cands = line_item_candidates(tables, "A")
    for c in prim_cands:
        c.pass_id = work[c.page].primary
    sec_cands = line_item_candidates(tables_b, "B")
    for c in sec_cands:
        c.pass_id = work[c.page].secondary or "B"
    for c in prim_cands:
        group = [c] + [s for s in sec_cands if s.field == c.field and s.page == c.page and s.box.iou(c.box) > 0.2]
        fd = _fd(c.field)
        decisions.append((fd, decide_state(fd, dtype.type, group, coverage, th), "line", c.row_ref))
    present_line = {c.field for c in prim_cands}
    for name in LINE_ONLY:
        if name not in present_line:
            fd = FIELDS[name]
            decisions.append((fd, decide_state(fd, dtype.type, [], coverage, th), "line", None))

    for fd, dec, _, _ in decisions:
        _text_layer_check(dec, pages, engine)

    fields_out = [_field_out(fd, dec, pages, level, row, engine.name) for fd, dec, level, row in decisions]

    parties = []
    for c in header:
        if c.field.startswith("role:") and c.pass_id == work[c.page].primary:
            parties.append(PartyOut(role=c.field[5:], raw_text=c.raw_text, label_text=c.label_text,
                                    evidence=[_evidence(c, pages)]))

    pages_out, order_ids = [], []
    for w in work:
        im = w.image
        H, W = im.rgb.shape[:2]
        lines = reading_order(w.lines.get(w.primary, []), regions.get(w.index, []))
        line_out = []
        for i, l in enumerate(lines):
            lid = f"p{w.index}-l{i}"
            order_ids.append(lid)
            line_out.append(LineOut(id=lid, page=w.index, text=l.text, box=_box_out(l.box, im),
                                    words=[WordOut(text=x.text, box=_box_out(x.box, im),
                                                   score=x.conf) for x in l.words]))
        q = w.quality
        pages_out.append(PageOut(
            index=w.index, width=W, height=H, dpi=im.dpi, dpi_source=im.dpi_source, exif_rotation=im.exif_rotation,
            route=w.route, rotation_applied=w.rotation, deskew_deg=round(w.deskew, 2), status=w.status,
            reason=w.reason, issues=w.issues, lines=line_out,
            quality=QualityOut(sharpness=round(q.sharpness, 3), contrast=round(q.contrast, 1),
                               effective_dpi=q.effective_dpi, skew_deg=q.skew_deg, edge_cut=q.edge_cut,
                               blank=q.blank, occlusions=[_box_out(b, im, prepared_frame=False)
                                                          for b in q.occlusions]) if q else None))

    tables_out = []
    for t in tables:
        tables_out.append(TableOut(
            id=t.id, pages=t.pages,
            header=[{"column": c.column, "raw_text": c.raw_text, "box": _box_out(c.box, pages[t.pages[0]]).model_dump()}
                    for c in t.header],
            rows=[RowOut(index=r.index, role=r.role, page=r.page,
                         cells={k: CellOut(raw_text=v.raw_text, box=_box_out(v.box, pages[r.page]))
                                for k, v in r.cells.items()}) for r in t.rows]))

    unc = []
    for w in work:
        if w.status != "processed":
            unc.append(f"page {w.index + 1} not processed ({w.reason})")
        elif w.issues:
            unc.append(f"page {w.index + 1} quality issues: {', '.join(w.issues)}")
    for f in fields_out:
        if f.state in ("ambiguous", "unreadable", "not_processed"):
            where = f" row {f.row_ref + 1}" if f.row_ref is not None else ""
            unc.append(f"{f.name}{where}: {f.state} ({', '.join(f.reasons)})")
    if dtype.type is None:
        unc.append("document type undetermined; applicability not applied")

    status = "processed" if all(w.status == "processed" for w in work) else "partial"
    return DocumentResult(
        status=status,
        input=InputOut(file_name=path.name, sha256=intake.sha256, n_bytes=intake.n_bytes, format=intake.fmt,
                       n_pages=intake.n_pages, caller_metadata={"doctype": given} if given else {}),
        run=_run(engine, cfg, started), type=TypeOut(value=dtype.type, method=dtype.method, evidence=dtype.evidence),
        pages=pages_out, reading_order=order_ids, tables=tables_out, fields=fields_out, parties=parties,
        uncertainties=unc)
