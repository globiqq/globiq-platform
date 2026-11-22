"""Orientation, deskew, upscaling and cleaning, with a reversible coordinate transform."""
from __future__ import annotations

from dataclasses import dataclass, field

import cv2
import numpy as np
import pytesseract

from .quality import PageQuality, SKEW_MAX_DEG, estimate_skew
from .types import Box


@dataclass
class Transform:
    """3x3 affine matrix mapping original-page pixels to prepared-image pixels."""
    m: np.ndarray = field(default_factory=lambda: np.eye(3))

    def then(self, step: np.ndarray) -> "Transform":
        return Transform(step @ self.m)

    @staticmethod
    def _apply(m: np.ndarray, b: Box) -> Box:
        pts = np.array([[b.x0, b.y0, 1], [b.x1, b.y0, 1], [b.x0, b.y1, 1], [b.x1, b.y1, 1]]).T
        q = m @ pts
        return Box(float(q[0].min()), float(q[1].min()), float(q[0].max()), float(q[1].max()))

    def to_prepared(self, b: Box) -> Box:
        return self._apply(self.m, b)

    def to_original(self, b: Box) -> Box:
        return self._apply(np.linalg.inv(self.m), b)


@dataclass
class Prepared:
    gray_oriented: np.ndarray  # orientation, deskew and upscale only (pass A)
    cleaned: np.ndarray        # plus background flattening and ruling-line removal (pass B)
    transform: Transform
    rotation_deg: int          # clockwise rotation applied to make the page upright
    deskew_deg: float          # detected counter-clockwise skew that was removed
    upscale: float
    issues: list[str] = field(default_factory=list)


def _rot90_ccw_matrix(w: int, h: int) -> np.ndarray:
    # np.rot90(img, 1): new_x = y, new_y = (w - 1) - x
    return np.array([[0, 1, 0], [-1, 0, w - 1], [0, 0, 1]], float)


def detect_rotation(gray: np.ndarray) -> int | None:
    """Clockwise degrees needed to make the page upright, from Tesseract OSD; None if undetermined."""
    scale = min(1.0, 2000.0 / max(gray.shape))
    small = cv2.resize(gray, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA) if scale < 1 else gray
    try:
        osd = pytesseract.image_to_osd(small, config="--psm 0 -c min_characters_to_try=10",
                                       output_type=pytesseract.Output.DICT)
    except pytesseract.TesseractError:
        return None
    r = int(osd.get("rotate", 0)) % 360
    if r == 0:
        return 0
    # OSD can be wrong on low-resolution pages: keep the turn only if the page reads better that way
    return r if _readable_chars(_turn(small, r)) > 1.2 * _readable_chars(small) else 0


def _turn(gray: np.ndarray, clockwise_deg: int) -> np.ndarray:
    return np.ascontiguousarray(np.rot90(gray, -(clockwise_deg // 90)))


def _readable_chars(gray: np.ndarray) -> int:
    d = pytesseract.image_to_data(gray, config="--oem 1 --psm 11", output_type=pytesseract.Output.DICT)
    return sum(len(t.strip()) for t, c in zip(d["text"], d["conf"]) if float(c) >= 70 and len(t.strip()) > 1)


def _clean(gray: np.ndarray) -> np.ndarray:
    k = max(15, (min(gray.shape) // 40) | 1)
    background = cv2.medianBlur(cv2.dilate(gray, np.ones((7, 7), np.uint8)), k)
    norm = cv2.divide(gray, background, scale=255)
    norm = cv2.medianBlur(norm, 3)
    binv = (norm < 160).astype(np.uint8) * 255
    h, w = gray.shape
    horiz = cv2.morphologyEx(binv, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_RECT, (max(40, w // 15), 1)))
    vert = cv2.morphologyEx(binv, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_RECT, (1, max(40, h // 15))))
    lines = cv2.dilate(cv2.bitwise_or(horiz, vert), np.ones((3, 3), np.uint8))
    out = norm.copy()
    out[lines > 0] = 255
    return out


def prepare(rgb: np.ndarray, quality: PageQuality, dpi: int) -> Prepared:
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    t = Transform()
    issues: list[str] = []
    rotation = 0
    if True:  # orientation is checked even on pages that look nearly blank
        r = detect_rotation(gray)
        if r is None:
            issues.append("orientation_undetermined")
        else:
            rotation = r
    k_ccw = ((360 - rotation) // 90) % 4
    for _ in range(k_ccw):
        h, w = gray.shape
        t = t.then(_rot90_ccw_matrix(w, h))
        gray = np.ascontiguousarray(np.rot90(gray, 1))

    skew = estimate_skew(gray)
    if abs(skew) > SKEW_MAX_DEG:
        h, w = gray.shape
        m = cv2.getRotationMatrix2D((w / 2, h / 2), -skew, 1.0)
        cos, sin = abs(m[0, 0]), abs(m[0, 1])
        nw, nh = int(h * sin + w * cos), int(h * cos + w * sin)
        m[0, 2] += nw / 2 - w / 2
        m[1, 2] += nh / 2 - h / 2
        gray = cv2.warpAffine(gray, m, (nw, nh), flags=cv2.INTER_CUBIC, borderValue=255)
        t = t.then(np.vstack([m, [0, 0, 1]]))
    else:
        skew = 0.0

    upscale = 1.0
    if dpi < 250:
        upscale = 2.0 if dpi <= 170 else round(300.0 / dpi, 3)
        gray = cv2.resize(gray, None, fx=upscale, fy=upscale, interpolation=cv2.INTER_CUBIC)
        t = t.then(np.diag([upscale, upscale, 1.0]))

    return Prepared(gray, _clean(gray), t, rotation, skew, upscale, issues)
