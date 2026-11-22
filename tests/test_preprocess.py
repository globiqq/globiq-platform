import cv2
import numpy as np

from globiq_ocr.preprocess import prepare
from globiq_ocr.quality import assess_page
from globiq_ocr.types import Box
from helpers import text_image

LINES = [(200, 250 + 80 * i, f"Commercial Invoice line {i} Fresh Oranges 100 Cartons") for i in range(25)]


def _prep(img, dpi=300):
    return prepare(img, assess_page(img, dpi), dpi)


def _gray_corr(a, b):
    a = cv2.resize(a, (400, 560)).astype(float); b = cv2.resize(b, (400, 560)).astype(float)
    return np.corrcoef(a.ravel(), b.ravel())[0, 1]


def test_rotation_90_and_180_restored():
    up = text_image(LINES)
    up_gray = cv2.cvtColor(up, cv2.COLOR_RGB2GRAY)
    for k in (1, 2):
        p = _prep(np.ascontiguousarray(np.rot90(up, k)))
        assert p.rotation_deg in (90, 180, 270)
        assert _gray_corr(p.gray_oriented, up_gray) > 0.8, k


def test_deskew():
    img = text_image(LINES)
    m = cv2.getRotationMatrix2D((1240, 1754), 4, 1.0)
    img = cv2.warpAffine(img, m, (2480, 3508), borderValue=(255, 255, 255))
    p = _prep(img)
    assert abs(p.deskew_deg - 4) < 0.7


def test_box_roundtrip_through_rotation_and_deskew():
    img = text_image(LINES)
    m = cv2.getRotationMatrix2D((1240, 1754), 3, 1.0)
    img = np.ascontiguousarray(np.rot90(cv2.warpAffine(img, m, (2480, 3508), borderValue=(255, 255, 255)), 1))
    p = _prep(img)
    orig = Box(500.0, 700.0, 900.0, 760.0)
    fwd = p.transform.to_prepared(orig)
    back = p.transform.to_original(fwd)
    # bounding boxes of rotated boxes grow; centres must round-trip and the original stay inside
    assert abs(back.center[0] - orig.center[0]) < 2 and abs(back.center[1] - orig.center[1]) < 2
    assert back.x0 <= orig.x0 + 1 and back.y0 <= orig.y0 + 1 and back.x1 >= orig.x1 - 1 and back.y1 >= orig.y1 - 1


def test_low_dpi_upscaled():
    img = text_image(LINES, size=(1240, 1754), font_px=21)
    p = _prep(img, dpi=150)
    assert p.upscale == 2.0
    assert p.gray_oriented.shape[0] >= 3500


def test_cleaned_removes_ruling_lines():
    img = text_image(LINES)
    cv2.line(img, (100, 1437), (2380, 1437), (0, 0, 0), 4)  # in the gap between text lines
    p = _prep(img)
    row = p.cleaned[1432:1443, 150:2300]
    assert (row < 128).mean() < 0.05


def test_low_res_upright_page_is_not_turned_over():
    # a 100 DPI upright page that Tesseract OSD alone reported as needing a 180 degree turn
    from PIL import Image
    img = np.array(Image.open("tests/fixtures/low_res_upright_invoice.png").convert("RGB"))
    p = prepare(img, assess_page(img, 100), 100)
    assert p.rotation_deg == 0
