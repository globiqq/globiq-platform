import numpy as np
from PIL import Image

from globiq_ocr.config import Limits
from globiq_ocr.intake import validate_file
from globiq_ocr.render import load_pages
from helpers import text_pdf, text_image, image_pdf, save_png


def _load(p):
    return load_pages(p, validate_file(p, Limits()), Limits())


def test_born_digital_pdf_has_text_layer(tmp_path):
    p = text_pdf(tmp_path / "a.pdf", [[(72, 100, "INVOICE"), (72, 130, "Invoice No: INV-1")],
                                      [(72, 100, "Page two text here")]])
    pages = _load(p)
    assert len(pages) == 2 and pages[0].dpi == 300
    h, w = pages[0].rgb.shape[:2]
    assert abs(h - 3508) <= 1 and abs(w - 2480) <= 1
    words = {w.text: w for w in pages[0].text_words}
    box = words["INVOICE"].box
    # drawn at x=72pt, baseline y=100pt from top -> 300 px, 417 px
    assert abs(box.x0 - 300) < 5
    assert box.y0 < 417 < box.y1 + 5


def test_image_only_pdf_has_no_text_layer(tmp_path):
    p = image_pdf(tmp_path / "s.pdf", [text_image([(200, 200, "Scanned text")])])
    pages = _load(p)
    assert pages[0].text_words is None


def test_jpeg_exif_rotation_recorded_not_applied(tmp_path):
    arr = text_image([(200, 200, "Rotated")], size=(1200, 800))
    img = Image.fromarray(arr)
    exif = img.getexif()
    exif[0x0112] = 6
    p = tmp_path / "r.jpg"
    img.save(p, exif=exif)
    page = _load(p)[0]
    assert page.rgb.shape[:2] == (800, 1200)  # stored pixels
    assert page.exif_rotation == 90


def test_rgba_png_composited_on_white(tmp_path):
    rgba = np.zeros((400, 400, 4), np.uint8)  # fully transparent
    p = tmp_path / "a.png"
    Image.fromarray(rgba).save(p)
    page = _load(p)[0]
    assert page.rgb.shape == (400, 400, 3)
    assert page.rgb.min() == 255
