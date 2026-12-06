"""Block assembly from several recognition passes, and the extra passes on blurry pages (page_ocr)."""
import cv2
import numpy as np

from globiq_ocr.config import Limits, Thresholds
from globiq_ocr.layout import build_lines
from globiq_ocr.page_ocr import SHARPEN_CHECK, SHARPEN_PRIMARY, assemble_blocks, read_page, unsharp
from globiq_ocr.preprocess import Transform
from globiq_ocr.types import Box, Word

from helpers import text_image


def W(t, x, y, conf=95.0, h=40):
    return Word(t, Box(x, y, x + 22 * len(t), y + h), conf)


def _assemble(a, b, **kw):
    lines = {"A": build_lines(a, 0), "B": build_lines(b, 0)}
    return assemble_blocks(lines, "A", "B", Transform(), [], 3000, 3000, Thresholds(**kw))


def test_line_seen_only_by_the_other_pass_is_added():
    a = [W("Total", 100, 100), W("51.41", 300, 100)]
    b = a + [W("SELLER:", 100, 400), W("Ningbo", 280, 400)]
    texts = [blk.text for blk in _assemble(a, b)]
    assert texts == ["Total", "51.41", "SELLER: Ningbo"] or texts == ["Total 51.41", "SELLER: Ningbo"]


def test_added_line_keeps_its_own_text_confidence_and_flags():
    a = [W("Total", 100, 100)]
    b = a + [W("SELLER:", 100, 400, conf=95.0), W("Ningb0", 280, 400, conf=60.0)]
    blk = next(x for x in _assemble(a, b) if "SELLER" in x.text)
    assert (blk.text, blk.confidence) == ("SELLER: Ningb0", 60.0)
    assert "low_confidence" in blk.flags


def test_overlapping_line_from_the_other_pass_is_not_added():
    a = [W("Total", 100, 100), W("51.41", 300, 100)]
    b = [W("Total", 102, 101), W("5141", 302, 101)]
    blocks = _assemble(a, b)
    assert all("5141" not in blk.text for blk in blocks)
    assert any("51.41" in blk.text for blk in blocks)


def test_line_without_a_confident_word_is_not_added():
    a = [W("Total", 100, 100)]
    b = a + [W("~%", 100, 400, conf=30.0)]
    assert [blk.text for blk in _assemble(a, b)] == ["Total"]


def test_fill_can_be_switched_off():
    a = [W("Total", 100, 100)]
    b = a + [W("SELLER:", 100, 400)]
    assert [blk.text for blk in _assemble(a, b, fill_from_other_passes=False)] == ["Total"]


class CountingEngine:
    def __init__(self):
        self.images = []

    def recognize(self, image, timeout_s):
        self.images.append(image)
        return []


def _page(blur_sigma):
    lines = [(120, 120 + 40 * i, f"Line {i}: Unit price 51.41 USD, net weight 12,500.00 kg") for i in range(30)]
    img = text_image(lines, size=(1241, 1754), font_px=22)  # A4 at 150 dpi
    return cv2.GaussianBlur(img, (0, 0), blur_sigma) if blur_sigma else img


def _sharpness(g):
    return cv2.Laplacian(g, cv2.CV_64F).var()


def test_blurry_page_gets_two_sharpened_passes():
    eng = CountingEngine()
    page = read_page(_page(2.0), 150, eng, Limits(), Thresholds())
    assert "blurry" in page.quality_flags
    assert len(eng.images) == 4
    a, s1, s2 = eng.images[0], eng.images[2], eng.images[3]
    assert _sharpness(s1) > _sharpness(a) and _sharpness(s2) > _sharpness(a)


def test_sharp_page_keeps_two_passes():
    eng = CountingEngine()
    page = read_page(_page(0), 150, eng, Limits(), Thresholds())
    assert "blurry" not in page.quality_flags
    assert len(eng.images) == 2


def test_sharpening_can_be_switched_off():
    eng = CountingEngine()
    read_page(_page(2.0), 150, eng, Limits(), Thresholds(sharpen_blurry=False))
    assert len(eng.images) == 2


def test_unsharp_settings_are_the_documented_ones():
    assert SHARPEN_PRIMARY == (1.5, 3.0) and SHARPEN_CHECK == (2.0, 2.0)
    g = np.full((20, 20), 200, np.uint8)
    assert (unsharp(g, 2.0, 3.0) == g).all()  # a flat image is unchanged
