import cv2
import numpy as np

from globiq_ocr.platform_paths import sans_font
from globiq_ocr.quality import assess_page
from helpers import text_image

LINES = [(200, 200 + 70 * i, f"Line {i}: Fresh Oranges 100 Cartons 2,500 kg") for i in range(20)]


def test_clean_page_no_issues():
    q = assess_page(text_image(LINES), 300)
    assert q.issues == [], q


def test_blur_detected():
    # sigma 4 at 300 DPI = sigma 2 at 150 DPI, the level where Tesseract stops reading small print
    img = cv2.GaussianBlur(text_image(LINES), (0, 0), 4)
    assert "blurry" in assess_page(img, 300).issues


def test_stamp_occlusion_detected():
    img = text_image(LINES)
    cv2.circle(img, (700, 500), 180, (200, 30, 30), -1)
    q = assess_page(img, 300)
    assert "occlusion" in q.issues
    assert len(q.occlusions) == 1
    b = q.occlusions[0]
    assert b.x0 <= 530 and b.x1 >= 870 and b.y0 <= 330 and b.y1 >= 670


def test_edge_cut_detected():
    img = text_image([(1900, 300 + 70 * i, "TEXT RUNS OFF THE PAGE EDGE") for i in range(30)])
    assert "edge_cut" in assess_page(img, 300).issues


def test_blank_page():
    img = np.full((3508, 2480, 3), 255, np.uint8)
    q = assess_page(img, 300)
    assert q.blank and q.issues == ["blank_page"]


def test_low_resolution():
    assert "low_resolution" in assess_page(text_image(LINES, size=(1240, 1754), font_px=21), 150).issues


def test_skew_detected():
    img = text_image(LINES)
    m = cv2.getRotationMatrix2D((1240, 1754), 4, 1.0)
    img = cv2.warpAffine(img, m, (2480, 3508), borderValue=(255, 255, 255))
    q = assess_page(img, 300)
    assert "skewed" in q.issues and abs(abs(q.skew_deg) - 4) < 0.8


def test_shadow_does_not_fake_skew():
    img = text_image(LINES).astype(np.float32)
    grad = np.linspace(0.62, 1.0, img.shape[1], dtype=np.float32)[None, :, None]
    img = np.clip((90 + img * 0.6) * grad, 0, 255).astype(np.uint8)
    q = assess_page(img, 300)
    assert abs(q.skew_deg) < 0.6 and not q.blank


def _page150(font_px):
    from PIL import Image, ImageDraw, ImageFont
    img = Image.new("RGB", (1240, 1754), "white")
    d = ImageDraw.Draw(img)
    f = ImageFont.truetype(sans_font(), font_px)
    for i in range(30):
        d.text((80, 100 + 50 * i), f"Line {i}: Pallets 12 x 40 kg, HS 8471.30, total 2,500.00", fill="black", font=f)
    return np.array(img)


def test_blur_flag_follows_edge_width_not_font_size():
    import cv2
    for font_px in (16, 24, 34):  # small and large print, blurred the same amount
        page = _page150(font_px)
        assert "blurry" not in assess_page(page, 150).issues
        assert "blurry" in assess_page(cv2.GaussianBlur(page, (0, 0), 2.0), 150).issues


def test_slight_softness_and_noise_are_not_blur():
    import cv2
    page = _page150(22)
    soft = cv2.GaussianBlur(page, (0, 0), 0.7)
    noisy = np.clip(page.astype(int) + np.random.default_rng(0).normal(0, 12, page.shape), 0, 255).astype(np.uint8)
    for img in (soft, noisy):
        assert "blurry" not in assess_page(img, 150).issues
