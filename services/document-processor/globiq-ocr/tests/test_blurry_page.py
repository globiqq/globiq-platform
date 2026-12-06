"""Regression (v0.8): on a blurred page, decimal points and thousands separators were lost or changed
('1,234.56' read as '1.234.56', '9,008' as '9.008'). Pages assessed as blurry now get sharpened passes."""
import cv2
import pytest

from globiq_ocr.config import Limits, Thresholds
from globiq_ocr.engines import TesseractEngine
from globiq_ocr.page_ocr import read_page

from helpers import text_image

VALUES = ["51.41", "53.55", "1,234.56", "9,008", "86.76", "4,181.25", "12,500.00", "28.58"]


@pytest.fixture(scope="module")
def page():
    lines = [(120, 120 + 44 * i, f"Item {i + 1}   Unit price {VALUES[i % 8]}   Qty {100 + 7 * i}") for i in range(24)]
    img = cv2.GaussianBlur(text_image(lines, size=(1241, 1754), font_px=22), (0, 0), 2.0)  # A4 at 150 dpi, blurred
    return read_page(img, 150, TesseractEngine(lang="eng"), Limits(), Thresholds())


def test_page_is_assessed_blurry(page):
    assert "blurry" in page.quality_flags


def test_every_price_is_read_with_its_separators(page):
    # block boundaries do not matter here (three spaces is close to the cell-gap threshold); the characters do
    text = "\n".join(b.text for b in page.blocks)
    for i in range(24):
        assert f"Unit price {VALUES[i % 8]}" in text, f"row {i + 1}"
