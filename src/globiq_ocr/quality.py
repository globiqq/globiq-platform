"""Page quality measures and occlusion regions (spec section 9, stage 3)."""
from __future__ import annotations

from dataclasses import dataclass, field

import cv2
import numpy as np

from .types import Box

# Thresholds set from the clean / damaged fixtures in tests/test_quality.py.
SHARPNESS_MIN = 0.22        # share of text-edge pixels with strong gradient
CONTRAST_MIN = 90           # p95 - p5 of gray levels
DPI_MIN = 200
SKEW_MAX_DEG = 0.6
EDGE_BAND = 0.01            # 1% of page size
BLANK_INK_SHARE = 0.0005
OCCLUSION_MIN_AREA = 0.002  # of page area


@dataclass
class PageQuality:
    sharpness: float
    contrast: float
    effective_dpi: float
    skew_deg: float
    edge_cut: bool
    blank: bool
    occlusions: list[Box] = field(default_factory=list)
    issues: list[str] = field(default_factory=list)


def flatten(gray: np.ndarray) -> np.ndarray:
    """Divide out the page background so shadows and tints don't read as ink."""
    k = max(15, (min(gray.shape) // 40) | 1)
    background = cv2.medianBlur(cv2.dilate(gray, np.ones((7, 7), np.uint8)), k)
    return cv2.divide(gray, np.maximum(background, 1), scale=255)


def _ink_mask(gray: np.ndarray) -> np.ndarray:
    return flatten(gray) < 128


def _sharpness(gray: np.ndarray, ink: np.ndarray) -> float:
    """Share of text edges that are steep. A small median filter removes speckle and JPEG noise first, and
    gradient levels scale with the page's contrast, so noise and low contrast are not mistaken for blur."""
    g = cv2.medianBlur(gray, 3)
    p1, p99 = np.percentile(g, [1, 99])
    c = max(30.0, float(p99 - p1)) / 255.0
    gx = cv2.Sobel(g, cv2.CV_32F, 1, 0, ksize=3)
    gy = cv2.Sobel(g, cv2.CV_32F, 0, 1, ksize=3)
    mag = cv2.magnitude(gx, gy)
    edges = mag > 60 * c
    if edges.sum() == 0:
        return 0.0
    return float((mag > 400 * c).sum() / edges.sum())


def estimate_skew(gray: np.ndarray) -> float:
    """Projection-profile skew estimate in degrees (positive = counter-clockwise text)."""
    scale = 1000.0 / max(gray.shape)
    small = cv2.resize(flatten(gray), None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
    ink = (small < 160).astype(np.float32)
    if ink.sum() < 50:
        return 0.0
    h, w = ink.shape
    c = (w / 2, h / 2)

    def score(a: float) -> float:
        m = cv2.getRotationMatrix2D(c, a, 1.0)
        r = cv2.warpAffine(ink, m, (w, h), flags=cv2.INTER_NEAREST)
        return float(np.var(r.sum(axis=1)))

    best = max(np.arange(-10, 10.01, 0.5), key=score)
    best = max(np.arange(best - 0.5, best + 0.51, 0.1), key=score)
    return -float(round(best, 2))


def _occlusions(rgb: np.ndarray) -> list[Box]:
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
    mask = ((hsv[..., 1] > 70) & (hsv[..., 2] < 235)).astype(np.uint8) * 255
    k = max(3, int(min(rgb.shape[:2]) * 0.006))
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, np.ones((k, k), np.uint8))
    n, _, stats, _ = cv2.connectedComponentsWithStats(mask)
    min_area = OCCLUSION_MIN_AREA * rgb.shape[0] * rgb.shape[1]
    out = []
    for i in range(1, n):
        x, y, w, h, area = stats[i]
        if w * h >= min_area and area >= 0.15 * w * h:
            out.append(Box(float(x), float(y), float(x + w), float(y + h)))
    return out


def _runs(mask_1d: np.ndarray) -> list[int]:
    runs, n = [], 0
    for v in mask_1d:
        if v:
            n += 1
        elif n:
            runs.append(n)
            n = 0
    if n:
        runs.append(n)
    return runs


def _edge_cut(ink: np.ndarray, dpi: int = 300) -> bool:
    """Text cut by a page edge: at least two separate text-height ink runs touch the same edge.

    A single long run (a border line along the edge) does not count.
    """
    h, w = ink.shape
    band = max(2, int(min(h, w) * EDGE_BAND))
    lo, hi = 0.04 * dpi, 0.6 * dpi  # about 1 mm to 5 mm: the height (or width) of cut text
    sides = [ink[:, :band].any(axis=1), ink[:, -band:].any(axis=1), ink[:band, :].any(axis=0), ink[-band:, :].any(axis=0)]
    return any(sum(1 for r in _runs(s) if lo <= r <= hi) >= 2 for s in sides)


def assess_page(rgb: np.ndarray, dpi: int) -> PageQuality:
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    ink = _ink_mask(gray)
    if ink.mean() < BLANK_INK_SHARE:
        return PageQuality(0.0, 0.0, float(dpi), 0.0, False, True, [], ["blank_page"])
    sharp = _sharpness(gray, ink)
    p5, p95 = np.percentile(gray, [5, 95]) if (gray < 200).mean() > 0.05 else (gray.min(), 255)
    contrast = float(p95 - p5)
    skew = estimate_skew(gray)
    occl = _occlusions(rgb)
    cut = _edge_cut(ink, dpi)
    issues = []
    if sharp < SHARPNESS_MIN:
        issues.append("blurry")
    if contrast < CONTRAST_MIN:
        issues.append("low_contrast")
    if dpi < DPI_MIN:
        issues.append("low_resolution")
    if abs(skew) > SKEW_MAX_DEG:
        issues.append("skewed")
    if cut:
        issues.append("edge_cut")
    if occl:
        issues.append("occlusion")
    return PageQuality(sharp, contrast, float(dpi), skew, cut, False, occl, issues)
