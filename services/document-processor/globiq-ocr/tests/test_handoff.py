import json

import numpy as np
import pytest
from PIL import Image, ImageDraw, ImageFont

from globiq_ocr.handoff import process_request, run_folder
from globiq_ocr.platform_paths import sans_font
from globiq_ocr.vendor.ocr_handoff_validator import validate_response

FONT = sans_font()
DOC = "d_0123456789ab"


def page_image(lines, size=(1240, 1754), font_px=22):
    img = Image.new("RGB", size, "white")
    d = ImageDraw.Draw(img)
    f = ImageFont.truetype(FONT, font_px)
    for x, y, t in lines:
        d.text((x, y), t, fill="black", font=f)
    return img


def make_request(root, pages, doc=DOC, languages=None):
    """pages: list of (page_number, PIL image or bytes or None)."""
    (root / doc).mkdir(parents=True, exist_ok=True)
    req = {"schema_version": "ocr_request/0.1", "document_id": doc, "pages": []}
    if languages:
        req["languages"] = languages
    for n, img in pages:
        rel = f"{doc}/p{n:04d}.png"
        if isinstance(img, bytes):
            (root / rel).write_bytes(img)
            w, h = 1240, 1754
        else:
            img.save(root / rel)
            w, h = img.size
        req["pages"].append({"page_number": n, "image_file": rel,
                             "image": {"format": "png", "width": w, "height": h, "dpi": 150},
                             "rotation_applied_deg": 0})
    (root / doc / "request.json").write_text(json.dumps(req))
    return req


INVOICE = [(560, 80, "COMMERCIAL INVOICE"), (80, 180, "Seller: Nile Valley Exports SAE"),
           (700, 180, "Invoice No: INV-2024-0876"), (80, 400, "Description"), (520, 400, "Qty"),
           (80, 440, "Fresh Oranges"), (520, 440, "100")]


@pytest.fixture(scope="module")
def one_page(tmp_path_factory):
    root = tmp_path_factory.mktemp("out")
    req = make_request(root, [(1, page_image(INVOICE))])
    return req, process_request(req, root)


def test_response_is_valid_and_echoes_request(one_page):
    req, resp = one_page
    rep = validate_response(resp, req)
    assert rep["valid"] and not rep["warnings"], rep
    assert resp["document_id"] == DOC and resp["schema_version"] == "ocr_response/0.1"
    assert resp["engine"]["name"] == "tesseract" and resp["engine"]["version"].startswith("5.")
    assert resp["engine"]["confidence_semantics"]
    flagged = any("low_confidence" in b["quality_flags"] for p in resp["pages"] for b in p["blocks"])
    assert (resp["engine"]["low_confidence_rule"] is not None) == flagged  # spec 7: rule only when the flag is used


def test_lines_text_boxes_and_order(one_page):
    _, resp = one_page
    p = resp["pages"][0]
    assert p["status"] == "text_found" and p["failure"] is None
    assert p["image"] == {"width": 1240, "height": 1754, "coordinate_system": "image_pixels_top_left"}
    texts = [b["text"] for b in sorted(p["blocks"], key=lambda b: b["reading_order"])]
    assert "COMMERCIAL INVOICE" in texts and "Invoice No: INV-2024-0876" in texts
    assert texts.index("COMMERCIAL INVOICE") < texts.index("Description") < texts.index("Fresh Oranges")
    b = next(b for b in p["blocks"] if b["text"] == "Invoice No: INV-2024-0876")
    x0, y0, x1, y1 = b["bbox"]
    assert 690 <= x0 <= 710 and 175 <= y0 <= 195 and x1 > 990 and y1 < 215  # image pixels, not upscaled
    assert b["level"] == "line" and 0 <= b["confidence"] <= 100
    # no table, field or type keys anywhere
    assert set(p) == {"page_number", "status", "failure", "image", "quality_flags", "blocks"}


def test_pages_skipped_blank_and_corrupt(tmp_path):
    blank = Image.new("RGB", (1240, 1754), "white")
    req = make_request(tmp_path, [(2, page_image(INVOICE)), (3, blank), (5, b"\x89PNG\r\n\x1a\nbroken")])
    resp = process_request(req, tmp_path)
    assert validate_response(resp, req)["valid"]
    by = {p["page_number"]: p for p in resp["pages"]}
    assert [p["page_number"] for p in resp["pages"]] == [2, 3, 5]
    assert by[3]["status"] == "no_text_found" and by[3]["blocks"] == []
    assert by[5]["status"] == "failed" and by[5]["failure"]["code"] == "image_unreadable"


def test_image_size_mismatch_is_failed_not_misreported(tmp_path):
    req = make_request(tmp_path, [(1, page_image(INVOICE))])
    req["pages"][0]["image"]["width"] = 1000  # request claims another size
    resp = process_request(req, tmp_path)
    p = resp["pages"][0]
    assert p["status"] == "failed" and p["failure"]["code"] == "unsupported_image"


def test_unsafe_image_path_refused(tmp_path):
    req = make_request(tmp_path, [(1, page_image(INVOICE))])
    req["pages"][0]["image_file"] = "../../etc/passwd"
    with pytest.raises(ValueError):
        process_request(req, tmp_path)


def test_rotated_content_boxes_in_original_pixels(tmp_path):
    up = page_image(INVOICE)
    rot = up.rotate(-90, expand=True)  # content turned 90 degrees clockwise inside the image
    req = make_request(tmp_path, [(1, rot)])
    resp = process_request(req, tmp_path)
    p = resp["pages"][0]
    assert "rotated" in p["quality_flags"]
    b = next(b for b in p["blocks"] if "INV-2024-0876" in b["text"])
    W, H = rot.size
    x0, y0, x1, y1 = b["bbox"]
    assert 0 <= x0 < x1 <= W and 0 <= y0 < y1 <= H
    assert (y1 - y0) > (x1 - x0)  # the line runs vertically in the delivered image


def test_run_folder_writes_incoming(tmp_path):
    out, inc = tmp_path / "outgoing", tmp_path / "incoming"
    make_request(out, [(1, page_image(INVOICE))])
    results = run_folder(out, inc)
    assert results == {DOC: "VALID"}
    resp = json.loads((inc / DOC / "response.json").read_text())
    assert resp["document_id"] == DOC


def test_sparse_faint_page_is_not_reported_empty(tmp_path):
    img = Image.new("RGB", (1240, 1754), (243, 243, 243))
    d = ImageDraw.Draw(img)
    f = ImageFont.truetype(FONT, 18)
    d.text((80, 160), "Authorized signature", fill=(110, 110, 110), font=f)
    d.text((60, 1650), "Receipt R-7861", fill=(110, 110, 110), font=f)
    req = make_request(tmp_path, [(2, img)])
    p = process_request(req, tmp_path)["pages"][0]
    assert p["status"] == "text_found"
    assert any("Authorized" in b["text"] for b in p["blocks"])


def test_coloured_header_bar_with_readable_text_is_not_occluded(tmp_path):
    img = page_image(INVOICE)
    d = ImageDraw.Draw(img)
    d.rectangle([60, 600, 1180, 640], fill=(31, 78, 121))
    f = ImageFont.truetype(FONT, 22)
    for x, t in ((80, "Description"), (700, "Qty"), (1000, "Amount")):
        d.text((x, 607), t, fill="white", font=f)
    p = process_request(make_request(tmp_path, [(1, img)]), tmp_path)["pages"][0]
    assert "occluded" not in p["quality_flags"]


def test_stamp_over_text_is_occluded(tmp_path):
    img = page_image(INVOICE + [(80, 900, "Gross Weight: 2,500.00 kg")])
    over = img.copy()
    ImageDraw.Draw(over).ellipse([60, 840, 420, 1000], fill=(200, 30, 40))
    img = Image.blend(img, over, 0.55)
    p = process_request(make_request(tmp_path, [(1, img)]), tmp_path)["pages"][0]
    assert "occluded" in p["quality_flags"]


def _flags(img, tmp_path, dpi=150):
    req = make_request(tmp_path, [(1, img)])
    req["pages"][0]["image"]["dpi"] = dpi
    return process_request(req, tmp_path)["pages"][0]["quality_flags"]


def test_skewed_page_has_no_false_unreadable_region(tmp_path):
    img = Image.open("tests/fixtures/skew_upright_invoice.png").convert("RGB")
    flags = _flags(img, tmp_path)
    assert "skewed" in flags and "unreadable_region" not in flags


def test_blur_and_crop_flags(tmp_path):
    import cv2
    base = np.array(page_image(INVOICE + [(80, 700 + 30 * i, "Long line of text that runs right across the page "
                                                             f"number {i} to the far edge") for i in range(12)]))
    assert "blurry" not in _flags(Image.fromarray(base), tmp_path)
    blurred = cv2.GaussianBlur(base, (0, 0), 2.0)
    assert "blurry" in _flags(Image.fromarray(blurred), tmp_path)
    cropped = np.ascontiguousarray(base[:, :700])
    assert "cropped_edge" in _flags(Image.fromarray(cropped), tmp_path)


def test_one_weak_word_in_a_coloured_header_is_not_an_occlusion():
    from globiq_ocr.page_ocr import confirm_occlusions
    from globiq_ocr.types import Box, Word
    rgb = np.full((400, 1200, 3), 255, np.uint8)
    rgb[0:200, :] = (40, 120, 110)                       # solid teal header, no dark strokes through it
    region = Box(0, 0, 1200, 200)
    readable = [Word(f"w{i}", Box(100 + 80 * i, 50, 160 + 80 * i, 70), 95.0) for i in range(10)]
    logo = Word("vo", Box(20, 120, 50, 140), 40.0)        # small logo letters read weakly
    assert confirm_occlusions(rgb, [region], readable + [logo], 80) == []
    mostly_weak = [Word(f"w{i}", Box(100 + 80 * i, 50, 160 + 80 * i, 70), 45.0) for i in range(4)] + readable[:3]
    assert confirm_occlusions(rgb, [region], mostly_weak, 80) == [region]


def test_dark_header_fill_is_not_unread_text(tmp_path):
    """Ragab's sample d_b5e781b16a85: the corners of a tilted teal header bar were reported as unread text."""
    img = Image.open("handoff_spec/sample_inputs/d_b5e781b16a85/p0001.png").convert("RGB")
    flags = _flags(img, tmp_path)
    assert "skewed" in flags and "unreadable_region" not in flags
