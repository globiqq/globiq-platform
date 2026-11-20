import cv2
import numpy as np

from globiq_ocr.quality import assess_page
from helpers import text_image

LINES = [(200, 200 + 70 * i, f"Line {i}: Fresh Oranges 100 Cartons 2,500 kg") for i in range(20)]


def test_clean_page_no_issues():
    q = assess_page(text_image(LINES), 300)
    assert q.issues == [], q


def test_blur_detected():
    img = cv2.GaussianBlur(text_image(LINES), (0, 0), 3)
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
