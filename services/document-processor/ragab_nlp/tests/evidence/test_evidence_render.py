"""Stage 06 visual inspection: annotated PDF COPIES and the HTML report. Real PDF -> real Reading -> evidence; the output files are inspected with PyMuPDF.
The visual output is a review aid: these tests check that it never misleads (nothing drawn for invalid / missing / rotated / other-file cases) and never touches the original.

Run (from the project root):
    python -m pytest ragab_nlp/tests/evidence/test_evidence_render.py -q -p no:cacheprovider
"""
import sys

sys.dont_write_bytecode = True

import copy
from pathlib import Path

import pymupdf
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import evidence_fixtures as F  # noqa: E402

sys.path.insert(0, str(F.ROOT / "evidence"))
import evidence_render as RN  # noqa: E402

EV = F.EV


@pytest.fixture()
def d(tmp_path):
    return F.build_docs(tmp_path)


def _drawings(pdf, page_index):
    with pymupdf.open(pdf) as doc:
        return doc[page_index].get_drawings()


def test_annotated_copy_is_written_and_the_original_is_untouched(d, tmp_path):
    res = F.evidence(d)
    before = F.sha(d["pdf"])
    out = tmp_path / "out" / "doc_annotated.pdf"
    info = RN.write_annotated_pdf(res, d["reading"], d["pdf"], out)
    assert info["status"] == "written" and out.exists() and out != d["pdf"]
    assert F.sha(d["pdf"]) == before                                                 # original byte-identical
    boxes = RN.evidence_boxes(res)
    assert info["boxes_drawn"] == len(boxes) and len(boxes) > 0
    with pymupdf.open(d["pdf"]) as orig, pymupdf.open(out) as copy_:
        assert copy_.page_count == orig.page_count + 1                               # + one legend page
        assert "BLOCK-level" in copy_[copy_.page_count - 1].get_text() and "COPY" in copy_[copy_.page_count - 1].get_text()
    assert len(_drawings(d["pdf"], 0)) == 0 and len(_drawings(out, 0)) >= len([b for b in boxes if b["page"] == 1])      # the drawing exists only in the copy


def test_boxes_come_from_runtime_references_only(d):
    res = F.evidence(d)
    given = {tuple(round(v, 2) for v in x["as_given"]["bbox"]) for r in res["records"] for x in r["references"] if isinstance(x["as_given"], dict) and x["as_given"].get("bbox")}
    drawn = {tuple(round(v, 2) for v in b["bbox"]) for b in RN.evidence_boxes(res)}
    assert drawn and drawn <= given
    blocks = {tuple(round(v, 2) for v in b["bbox"]) for p in d["reading"]["pages"] for b in p["blocks"]}
    assert drawn <= blocks                                                           # and every drawn box is a real Reading block


def test_invalid_and_missing_references_get_no_highlight(d):
    def mut(hdr, items, _w):
        F.evs(hdr["total_value"])[0]["quote"] = "999.99"                              # consistent tamper: quote not in the block -> invalid_reference
    res = F.evidence(F.both(d, mut))
    assert F.rec(res, "header/total_value")["evidence_status"] == "invalid_reference"
    labels = [b["label"] for b in RN.evidence_boxes(res)]
    assert not any("total_value" in l.replace("?", "").split(", ") for l in labels)
    missing = F.rec(res, "item/p1_t1/p1_t1_r2/col_description")
    assert missing["evidence_status"] == "missing_evidence" and missing["references"] == []
    for b in RN.evidence_boxes(res):
        assert b["page"] in (1, 2) and b["bbox"]
    ids_with_boxes = {b["label"] for b in RN.evidence_boxes(res)}
    assert "incoterms" not in ids_with_boxes and "freight_charge" not in ids_with_boxes   # not_required / not_available: nothing drawn


def test_ambiguous_value_with_valid_location_is_marked_not_confirmed(d):
    res = F.evidence(d)
    boxes = RN.evidence_boxes(res)
    cur = [b for b in boxes if "currency" in b["label"]]
    assert cur and "currency?" in cur[0]["label"]                                     # '?' = the value is ambiguous although the location is valid


def test_changed_file_gets_no_highlight(d, tmp_path):
    other = tmp_path / "other.pdf"
    other.write_bytes(Path(d["pdf"]).read_bytes() + b"\n% changed")
    res = F.evidence(d)
    out = tmp_path / "refused.pdf"
    info = RN.write_annotated_pdf(res, d["reading"], other, out)
    assert info["status"] == "refused" and "differs" in info["reason"] and not out.exists() and info["boxes_drawn"] == 0
    page = RN.build_html_report(res, d["reading"], other)
    assert "<img" not in page and "differs from the evidence" in page               # no page image, no highlight, a clear banner


def test_output_may_not_overwrite_the_original(d):
    before = F.sha(d["pdf"])
    with pytest.raises(ValueError, match="different file"):
        RN.draw_boxes_pdf(d["pdf"], d["reading"], [], d["pdf"], "t", [])
    assert F.sha(d["pdf"]) == before


def test_rotated_page_is_not_drawn_and_reported(tmp_path):
    d = F.build_docs(tmp_path, rotate_page2=True)
    res = F.evidence(d)
    info = RN.write_annotated_pdf(res, d["reading"], d["pdf"], tmp_path / "rot.pdf")
    assert info["status"] == "written" and any("page 2" in s and "OI-25" in s for s in info["skipped"])
    assert len(_drawings(tmp_path / "rot.pdf", 1)) == 0 and len(_drawings(tmp_path / "rot.pdf", 0)) > 0
    html = RN.build_html_report(res, d["reading"], d["pdf"])
    assert "OI-25" in html


def test_non_text_layer_page_is_not_drawn(d, tmp_path):
    d2 = copy.deepcopy(d)
    d2["reading"]["pages"][0]["status"] = "likely_scanned"
    res = F.evidence(d2)
    info = RN.write_annotated_pdf(res, d2["reading"], d["pdf"], tmp_path / "scan.pdf")
    assert any("OI-14" in s for s in info["skipped"]) and len(_drawings(tmp_path / "scan.pdf", 0)) == 0


def test_html_report_content(d):
    res = F.evidence(d)
    page = RN.build_html_report(res, d["reading"], d["pdf"])
    assert page.count("<img") == 2 and "BLOCK-level" in page and "location_verified" in page and "missing_evidence" in page
    for r in res["records"]:
        assert r["evidence_id"] in page
    assert "total_value" in page and "720.60" in page and F.sha(d["pdf"]) in page
    assert "does not mean the value is true" in page and "value status and evidence status are separate" in page.lower()


def test_report_files_are_written(d, tmp_path):
    res = F.evidence(d)
    info = RN.write_report_files(res, d["reading"], d["pdf"], tmp_path / "rep")
    assert Path(info["html"]).exists() and Path(info["annotated_pdf"]["written"]).exists() and Path(info["annotated_pdf"]["written"]).name == "doc_evidence_annotated.pdf"


def test_stage_box_builders_use_real_references(d):
    rb = RN.reading_boxes(d["reading"])
    assert len(rb) == sum(1 for p in d["reading"]["pages"] for b in p["blocks"] if b["type"] == "text")
    xb, ib = RN.extraction_boxes(d["ext"]), RN.interpretation_boxes(d["interp"])
    assert xb and ib
    blocks = {tuple(round(v, 2) for v in b["bbox"]) for p in d["reading"]["pages"] for b in p["blocks"]}
    assert {tuple(round(v, 2) for v in b["bbox"]) for b in xb + ib} <= blocks
    assert any("total_value=720.60" in b["label"] for b in ib) and any("currency<ambiguous>" in b["label"] for b in ib)


def test_stage_annotated_pdfs(d, tmp_path):
    before = F.sha(d["pdf"])
    for name, fn in (("reading", lambda o: RN.write_reading_pdf(d["reading"], d["pdf"], o)), ("extraction", lambda o: RN.write_extraction_pdf(d["ext"], d["reading"], d["pdf"], o)),
                     ("interpretation", lambda o: RN.write_interpretation_pdf(d["interp"], d["reading"], d["pdf"], o))):
        out = tmp_path / f"{name}.pdf"
        info = fn(out)
        assert out.exists() and info["boxes_drawn"] > 0, name
    assert F.sha(d["pdf"]) == before
