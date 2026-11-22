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
    """3x3 matrix (affine or projective) mapping original-page pixels to prepared-image pixels."""
    m: np.ndarray = field(default_factory=lambda: np.eye(3))

    def then(self, step: np.ndarray) -> "Transform":
        return Transform(step @ self.m)

    @staticmethod
    def _apply(m: np.ndarray, b: Box) -> Box:
        pts = np.array([[b.x0, b.y0, 1], [b.x1, b.y0, 1], [b.x0, b.y1, 1], [b.x1, b.y1, 1]]).T
        q = m @ pts
        q = q[:2] / q[2]  # perspective steps make the matrix projective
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
    dewarped: bool = False     # a photographed page was found and straightened to a rectangle


def _rot90_ccw_matrix(w: int, h: int) -> np.ndarray:
    # np.rot90(img, 1): new_x = y, new_y = (w - 1) - x
    return np.array([[0, 1, 0], [-1, 0, w - 1], [0, 0, 1]], float)


OSD_SURE_CONF = 1.0  # Tesseract OSD orientation confidence below which an "upright" answer is double-checked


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
        if float(osd.get("orientation_conf", 0.0)) >= OSD_SURE_CONF:
            return 0
        # an unsure "upright" answer: check the upside-down reading, the case OSD most often misses
        return 180 if _readable_chars(_turn(small, 180)) > 2.0 * max(1, _readable_chars(small)) else 0
    # OSD can be wrong on low-resolution pages: keep the turn only if the page reads better that way
    return r if _readable_chars(_turn(small, r)) > 1.2 * _readable_chars(small) else 0


def _turn(gray: np.ndarray, clockwise_deg: int) -> np.ndarray:
    return np.ascontiguousarray(np.rot90(gray, -(clockwise_deg // 90)))


def _readable_chars(gray: np.ndarray) -> int:
    d = pytesseract.image_to_data(gray, config="--oem 1 --psm 11", output_type=pytesseract.Output.DICT)
    return sum(len(t.strip()) for t, c in zip(d["text"], d["conf"]) if float(c) >= 70 and len(t.strip()) > 1)


def find_page_quad(gray: np.ndarray) -> np.ndarray | None:
    """Corners (tl, tr, br, bl) of a sheet of paper photographed on a darker background, or None.

    Only accepted when the sheet is clearly lighter than its surroundings and at least three of its edges lie
    inside the image, so a scan whose dark header bar touches the border is never cropped."""
    h, w = gray.shape
    scale = 1000.0 / max(h, w)
    small = cv2.resize(gray, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
    blur = cv2.GaussianBlur(small, (9, 9), 0)
    sh, sw = small.shape
    r = max(3, int(0.02 * max(sh, sw)))
    ring = np.concatenate([blur[:r].ravel(), blur[-r:].ravel(), blur[:, :r].ravel(), blur[:, -r:].ravel()])
    table, paper = float(np.median(ring)), float(np.percentile(blur, 90))
    if paper - table < 40:
        return None
    # a low cut between table and paper keeps the darker, badly lit parts of the sheet
    bright = ((blur > table + 0.3 * (paper - table)) * 255).astype(np.uint8)
    bright = cv2.morphologyEx(bright, cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8))
    contours, _ = cv2.findContours(bright, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        return None
    c = max(contours, key=cv2.contourArea)
    if not 0.30 * sh * sw < cv2.contourArea(c) < 0.97 * sh * sw:
        return None
    hull = cv2.convexHull(c)
    quad = None
    for eps in (0.02, 0.03, 0.04, 0.05):
        q = cv2.approxPolyDP(hull, eps * cv2.arcLength(hull, True), True)
        if len(q) == 4:
            quad = q
            break
    if quad is None:
        return None
    pts = quad.reshape(4, 2).astype(np.float32)
    margin = 0.01 * max(sh, sw)
    edges_inside = 0
    for a, b in zip(pts, np.roll(pts, -1, axis=0)):
        mid = (a + b) / 2
        if margin < mid[0] < sw - margin and margin < mid[1] < sh - margin:
            edges_inside += 1
    if edges_inside < 3:
        return None
    mask = np.zeros_like(small)
    cv2.fillConvexPoly(mask, pts.astype(np.int32), 255)
    inside, outside = blur[mask > 0], blur[mask == 0]
    if outside.size < 0.02 * sh * sw or np.median(inside) - np.median(outside) < 40:
        return None
    # every corner must be visible, and nothing outside the sheet may look like print: otherwise part of the
    # document (a dark sidebar, a corner running off the image) would be cut away
    if not all(margin < x < sw - margin and margin < y < sh - margin for x, y in pts):
        return None
    away = cv2.dilate(mask, np.ones((31, 31), np.uint8)) == 0
    detail = np.abs(cv2.Laplacian(small, cv2.CV_32F, ksize=3)) > 40
    if detail[away].mean() > 0.003:
        return None
    s_ = pts.sum(axis=1)
    d_ = np.diff(pts, axis=1).ravel()
    ordered = np.array([pts[s_.argmin()], pts[d_.argmin()], pts[s_.argmax()], pts[d_.argmax()]], np.float32)
    return ordered / scale


def invert_dark_regions(gray: np.ndarray, valid: np.ndarray | None = None) -> np.ndarray:
    """Large dark areas (coloured headers, table header bars) are inverted so light text on them becomes dark text
    on light, like the rest of the page. `valid` marks real image pixels (not fill added by rotation)."""
    h, w = gray.shape
    dark = (gray < 120).astype(np.uint8)
    k = max(9, int(min(h, w) * 0.012)) | 1
    blocks = cv2.morphologyEx(dark, cv2.MORPH_OPEN, np.ones((k, k), np.uint8))  # text strokes vanish, blocks stay
    n, labels, stats, _ = cv2.connectedComponentsWithStats(blocks)
    out = gray.copy()
    for i in range(1, n):
        x, y, bw, bh, area = stats[i]
        if area < 0.004 * h * w:
            continue
        region = cv2.dilate((labels == i).astype(np.uint8), np.ones((k, k), np.uint8))
        region = cv2.morphologyEx(region, cv2.MORPH_CLOSE, np.ones((3 * k, 3 * k), np.uint8)) > 0  # fill letter holes
        # only areas that carry light print are flipped; a plain table or shadow around a photographed sheet is not
        inner = cv2.erode(region.astype(np.uint8), np.ones((k, k), np.uint8)) > 0  # away from the area's border
        light = (gray > 170) & inner
        if valid is not None:
            light &= valid > 0
        if light.sum() < 0.003 * max(1, inner.sum()):
            continue
        out[region] = 255 - gray[region]
    return out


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
    dewarped = False
    valid = np.full_like(gray, 255)  # real image pixels, as opposed to fill added by straightening or deskew
    quad = find_page_quad(gray)
    if quad is not None:
        tl, tr, br, bl = quad
        nw = int(max(np.linalg.norm(tr - tl), np.linalg.norm(br - bl)))
        nh = int(max(np.linalg.norm(bl - tl), np.linalg.norm(br - tr)))
        m = cv2.getPerspectiveTransform(quad, np.float32([[0, 0], [nw - 1, 0], [nw - 1, nh - 1], [0, nh - 1]]))
        gray = cv2.warpPerspective(gray, m, (nw, nh), flags=cv2.INTER_CUBIC, borderValue=255)
        valid = cv2.warpPerspective(valid, m, (nw, nh), flags=cv2.INTER_NEAREST, borderValue=0)
        t = t.then(m)
        dewarped = True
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
        valid = np.ascontiguousarray(np.rot90(valid, 1))

    skew = estimate_skew(gray)
    if abs(skew) > SKEW_MAX_DEG:
        h, w = gray.shape
        m = cv2.getRotationMatrix2D((w / 2, h / 2), -skew, 1.0)
        cos, sin = abs(m[0, 0]), abs(m[0, 1])
        nw, nh = int(h * sin + w * cos), int(h * cos + w * sin)
        m[0, 2] += nw / 2 - w / 2
        m[1, 2] += nh / 2 - h / 2
        gray = cv2.warpAffine(gray, m, (nw, nh), flags=cv2.INTER_CUBIC, borderValue=255)
        valid = cv2.warpAffine(valid, m, (nw, nh), flags=cv2.INTER_NEAREST, borderValue=0)
        t = t.then(np.vstack([m, [0, 0, 1]]))
    else:
        skew = 0.0

    upscale = 1.0
    if dpi < 250:
        upscale = 2.0 if dpi <= 170 else round(300.0 / dpi, 3)
        gray = cv2.resize(gray, None, fx=upscale, fy=upscale, interpolation=cv2.INTER_CUBIC)
        valid = cv2.resize(valid, (gray.shape[1], gray.shape[0]), interpolation=cv2.INTER_NEAREST)
        t = t.then(np.diag([upscale, upscale, 1.0]))

    return Prepared(gray, _clean(invert_dark_regions(gray, cv2.erode(valid, np.ones((5, 5), np.uint8)))), t, rotation, skew, upscale, issues, dewarped)
