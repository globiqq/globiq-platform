import json

import numpy as np
import pytest

from globiq_ocr.pipeline import process_file
from globiq_ocr.schema import DocumentResult
from helpers import image_pdf, save_png, text_image, text_pdf

INVOICE = [
    (900, 150, "COMMERCIAL INVOICE"),
    (150, 350, "Seller:"), (150, 410, "Nile Valley Exports SAE"),
    (1400, 350, "Invoice No: INV-2024-0876"), (1400, 410, "PO Number: PO-55120"),
    (150, 600, "Buyer:"), (150, 660, "Rotterdam Fresh Foods BV"),
    (1400, 600, "Incoterms: CIF Rotterdam"), (1400, 660, "Currency: USD"),
    (150, 900, "Description"), (1050, 900, "Qty"), (1300, 900, "Unit"), (1550, 900, "Net Weight"),
    (2000, 900, "Amount"),
    (150, 980, "Fresh Oranges"), (1050, 980, "100"), (1300, 980, "CTN"), (1550, 980, "2,500"),
    (2000, 980, "12,450.00"),
    (150, 1200, "Total Amount: USD 12,450.00"),
]


def _fields(res, name):
    return [f for f in res.fields if f.name == name]


@pytest.fixture(scope="module")
def invoice_png(tmp_path_factory):
    return save_png(text_image(INVOICE), tmp_path_factory.mktemp("d") / "inv.png")


@pytest.fixture(scope="module")
def invoice_result(invoice_png):
    return process_file(invoice_png)


def test_invoice_fields(invoice_result):
    r = invoice_result
    assert r.type.value == "commercial_invoice" and r.type.method == "title_match"
    f = _fields(r, "invoice_number")[0]
    assert f.state == "extracted" and f.raw_text == "INV-2024-0876"
    assert _fields(r, "supplier_name")[0].raw_text == "Nile Valley Exports SAE"
    assert _fields(r, "buyer_name")[0].raw_text == "Rotterdam Fresh Foods BV"
    q = [f for f in _fields(r, "quantity") if f.row_ref == 0][0]
    assert q.state == "extracted" and q.raw_text == "100"
    tv = _fields(r, "total_value")[0]
    assert tv.raw_text == "USD 12,450.00" and tv.normalized.value == 12450.0
    assert _fields(r, "vessel")[0].state == "not_applicable"
    assert r.business_authority == "none" and r.external_effect == "none"


def test_invoice_number_evidence_box(invoice_result):
    f = _fields(invoice_result, "invoice_number")[0]
    px = f.evidence[0].box.px
    from PIL import ImageFont
    from globiq_ocr.types import Box
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 42)
    x = 1400 + font.getlength("Invoice No: ")
    l, t, r, b = font.getbbox("INV-2024-0876")
    truth = Box(x + l, 350 + t, x + r, 350 + b)
    assert Box(*px).iou(truth) >= 0.5


def test_output_is_valid_json_schema(invoice_result):
    data = json.loads(invoice_result.model_dump_json())
    DocumentResult.model_validate(data)
    assert data["input"]["sha256"] and data["run"]["engine"] == "tesseract"


def test_rejected_file(tmp_path):
    p = tmp_path / "x.png"
    p.write_bytes(b"not an image at all")
    r = process_file(p)
    assert r.status == "rejected" and r.reason == "unsupported_format"
    assert all(f.state == "not_processed" for f in r.fields)


def test_blank_page_handled(tmp_path):
    p = save_png(np.full((3508, 2480, 3), 255, np.uint8), tmp_path / "blank.png")
    r = process_file(p)
    assert r.pages[0].status == "processed" and "blank_page" in r.pages[0].issues


def test_mixed_pdf_routes(tmp_path):
    p1 = text_pdf(tmp_path / "t.pdf", [[(72, 80, "COMMERCIAL INVOICE"), (72, 120, "Invoice No: INV-77"),
                                         (72, 140, "Seller: Alpha Trading Ltd")]])
    from pypdf import PdfReader, PdfWriter
    scan = image_pdf(tmp_path / "s.pdf", [text_image([(150, 300, "Description of goods page two")])])
    w = PdfWriter()
    for f in (p1, scan):
        for pg in PdfReader(f).pages:
            w.add_page(pg)
    mixed = tmp_path / "mixed.pdf"
    with open(mixed, "wb") as fh:
        w.write(fh)
    r = process_file(mixed)
    assert [p.route for p in r.pages] == ["text_layer", "ocr"]
    f = _fields(r, "invoice_number")[0]
    assert f.raw_text == "INV-77" and f.evidence[0].source == "text_layer" and f.score is None


def test_text_layer_mismatch(tmp_path):
    # Text layer says 100, but a white box hides it and 110 is painted as an image over it.
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfgen import canvas
    from PIL import Image, ImageDraw, ImageFont
    patch = Image.new("RGB", (400, 80), "white")
    ImageDraw.Draw(patch).text((5, 10), "PO-110", fill="black",
                               font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 50))
    patch_path = tmp_path / "patch.png"
    patch.save(patch_path)
    path = tmp_path / "m.pdf"
    c = canvas.Canvas(str(path), pagesize=A4)
    h = A4[1]
    c.setFont("Helvetica", 12)
    c.drawString(72, h - 80, "PURCHASE ORDER")
    c.drawString(72, h - 120, "PO Number: PO-100")
    c.drawString(72, h - 150, "Vendor: Alpha Trading Ltd and some more words here")
    c.drawImage(str(patch_path), 72 + 70, h - 126, width=96, height=19)
    c.save()
    r = process_file(path)
    f = _fields(r, "po_number")[0]
    assert f.state == "ambiguous" and "text_layer_mismatch" in f.reasons
    assert f.raw_text == "PO-100"
    assert any("110" in a.raw_text for a in f.alternatives)


def test_two_page_header_fields_not_lost(tmp_path):
    p1 = text_image(INVOICE)
    p2 = text_image([(150, 200, "Description"), (1050, 200, "Qty"), (1300, 200, "Unit"), (1550, 200, "Net Weight"),
                     (2000, 200, "Amount"), (150, 280, "Fresh Lemons"), (1050, 280, "40"), (1300, 280, "CTN"),
                     (1550, 280, "600"), (2000, 280, "1,400.00")])
    r = process_file(image_pdf(tmp_path / "two.pdf", [p1, p2]))
    assert _fields(r, "invoice_number")[0].state == "extracted"
    assert _fields(r, "supplier_name")[0].state == "extracted"


def test_cli_extract(tmp_path, invoice_png):
    from globiq_ocr.cli import main
    out = tmp_path / "o.json"
    assert main(["extract", str(invoice_png), "-o", str(out)]) == 0
    assert json.loads(out.read_text())["business_authority"] == "none"
    bad = tmp_path / "b.png"
    bad.write_bytes(b"zzz")
    assert main(["extract", str(bad), "-o", str(out)]) == 2
    assert json.loads(out.read_text())["status"] == "rejected"


def test_rotated_page_reads_and_boxes_follow_upload_frame(tmp_path):
    up = text_image(INVOICE)
    rot = np.ascontiguousarray(np.rot90(up, 3))  # turned 90 degrees clockwise
    r = process_file(save_png(rot, tmp_path / "rot.png"))
    f = _fields(r, "invoice_number")[0]
    assert f.state == "extracted" and f.raw_text == "INV-2024-0876"
    from PIL import ImageFont
    from globiq_ocr.types import Box
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 42)
    x = 1400 + font.getlength("Invoice No: ")
    l, t, rr, b = font.getbbox("INV-2024-0876")
    X0, Y0, X1, Y1 = x + l, 350 + t, x + rr, 350 + b
    H = up.shape[0]
    # np.rot90 k=3 (clockwise): new_x = H-1-y, new_y = x
    truth = Box(H - 1 - Y1, X0, H - 1 - Y0, X1)
    assert Box(*f.evidence[0].box.px).iou(truth) >= 0.5


def test_text_layer_check_ignores_label_punctuation(tmp_path):
    # value right after "Packages:" and boxed lines nearby must not raise a mismatch
    p = text_pdf(tmp_path / "pl.pdf", [[(72, 80, "PACKING LIST"), (72, 120, "Total Packages: 751"),
                                        (72, 140, "Package Type: Cartons"), (72, 160, "Seller: Alpha Trading Ltd"),
                                        (72, 180, "Total Gross Weight: 16,696.92 kg")]])
    r = process_file(p)
    for name in ("package_count", "package_type", "gross_weight"):
        f = _fields(r, name)[0]
        assert "text_layer_mismatch" not in f.reasons, (name, f.alternatives)


def test_same_input_same_output(invoice_png):
    a = json.loads(process_file(invoice_png).model_dump_json())
    b = json.loads(process_file(invoice_png).model_dump_json())
    for d in (a, b):
        d.pop("run")
    assert a == b


def test_one_failing_page_does_not_lose_the_others(tmp_path, monkeypatch):
    from globiq_ocr import pipeline
    real = pipeline.assess_page
    calls = {"n": 0}

    def flaky(rgb, dpi):
        calls["n"] += 1
        if calls["n"] == 2:
            raise ValueError("decoder failure on page 2")
        return real(rgb, dpi)
    monkeypatch.setattr(pipeline, "assess_page", flaky)
    p2 = text_image([(150, 300, "Second page text")])
    r = process_file(image_pdf(tmp_path / "two.pdf", [text_image(INVOICE), p2]))
    assert r.status == "partial"
    assert r.pages[0].status == "processed" and r.pages[1].status == "not_processed"
    assert r.pages[1].reason == "processing_error"
    assert _fields(r, "invoice_number")[0].state == "extracted"
    assert _fields(r, "po_number")[0].state in ("extracted",)
