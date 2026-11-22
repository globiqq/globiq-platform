"""Controlled damage applied to rendered pages, with matching truth updates (OCR evaluation).

Truth is a list of printed strings with boxes. Geometric damage moves the boxes; a stamp marks the strings it
covers as `occluded`; a crop marks strings it cuts as `cut`. Those strings are scored separately.
"""
from __future__ import annotations

import copy
import io

import cv2
import numpy as np
from PIL import Image

CONDITIONS = ["clean", "blur", "low_res", "skew", "rot90", "rot180", "noise_jpeg", "shadow_low_contrast",
              "stamp", "crop_edge", "photo"]
# page flag a condition should produce (spec section 8)
EXPECTED_FLAG = {"rot90": "rotated", "rot180": "rotated", "skew": "skewed", "photo": "skewed", "blur": "blurry",
                 "shadow_low_contrast": "low_contrast", "stamp": "occluded", "crop_edge": "cropped_edge"}


def _map(b, m: np.ndarray):
    x0, y0, x1, y1 = b
    q = m @ np.array([[x0, y0, 1], [x1, y0, 1], [x0, y1, 1], [x1, y1, 1]], float).T
    return [round(float(q[0].min()), 1), round(float(q[1].min()), 1), round(float(q[0].max()), 1),
            round(float(q[1].max()), 1)]


def _move(items: list[dict], m: np.ndarray) -> None:
    for it in items:
        it["box_px"] = _map(it["box_px"], m)


def _rotate(img: np.ndarray, angle: float, items: list[dict]) -> np.ndarray:
    h, w = img.shape[:2]
    m = cv2.getRotationMatrix2D((w / 2, h / 2), angle, 1.0)
    _move(items, np.vstack([m, [0, 0, 1]]))
    return cv2.warpAffine(img, m, (w, h), flags=cv2.INTER_CUBIC, borderValue=(255, 255, 255))


def degrade_page(rgb: np.ndarray, condition: str, seed: int, items: list[dict], dpi: int
                 ) -> tuple[np.ndarray, list[dict], int]:
    rng = np.random.default_rng(seed)
    img = rgb.copy()
    items = copy.deepcopy(items)
    for it in items:  # where the string sits on the upright page, before any geometric change
        it.setdefault("upright_px", list(it["box_px"]))
    h, w = img.shape[:2]
    if condition == "blur":
        img = cv2.GaussianBlur(img, (0, 0), 2.0)
    elif condition == "low_res":
        k = 2 / 3
        img = cv2.resize(img, (int(w * k), int(h * k)), interpolation=cv2.INTER_AREA)
        _move(items, np.diag([img.shape[1] / w, img.shape[0] / h, 1.0]))
        dpi = int(round(dpi * k))
    elif condition == "skew":
        img = _rotate(img, float(rng.choice([-1, 1]) * rng.uniform(2.0, 4.0)), items)
    elif condition == "photo":
        img = _rotate(img, float(rng.choice([-1, 1]) * rng.uniform(1.5, 3.0)), items)
        img = cv2.GaussianBlur(img, (0, 0), 1.6)
        warm = np.array([1.0, 0.97, 0.9], np.float32)
        img = np.clip(img.astype(np.float32) * warm * 0.95 + 8, 0, 255).astype(np.uint8)
    elif condition in ("rot90", "rot180"):
        k = 3 if condition == "rot90" else 2  # rot90: content turned 90 degrees clockwise
        m = np.eye(3)
        for _ in range(k):
            hh, ww = img.shape[:2]
            m = np.array([[0, 1, 0], [-1, 0, ww - 1], [0, 0, 1]], float) @ m
            img = np.ascontiguousarray(np.rot90(img, 1))
        _move(items, m)
    elif condition == "noise_jpeg":
        img = np.clip(img.astype(np.float32) + rng.normal(0, 14, img.shape), 0, 255).astype(np.uint8)
        buf = io.BytesIO()
        Image.fromarray(img).save(buf, "JPEG", quality=35)
        img = np.array(Image.open(io.BytesIO(buf.getvalue())).convert("RGB"))
    elif condition == "shadow_low_contrast":
        grad = np.linspace(0.62, 1.0, w, dtype=np.float32)[None, :, None]
        img = np.clip((90 + img.astype(np.float32) * 0.6) * grad, 0, 255).astype(np.uint8)
    elif condition == "stamp":
        cands = [it for it in items if any(c.isdigit() for c in it["text"])] or items
        t = cands[int(rng.integers(len(cands)))]["box_px"] if cands else [w * 0.5, h * 0.3, w * 0.5, h * 0.3]
        cx, cy = int((t[0] + t[2]) / 2), int((t[1] + t[3]) / 2)
        r = int(w * rng.uniform(0.06, 0.08))
        color = (200, 30, 40) if rng.random() < 0.5 else (30, 60, 190)
        over = img.copy()
        cv2.circle(over, (cx, cy), r, color, -1)
        cv2.addWeighted(over, 0.55, img, 0.45, 0, img)
        cv2.circle(img, (cx, cy), r, color, max(2, r // 18))
        cv2.putText(img, "RECEIVED", (cx - int(r * 0.75), cy + r // 10), cv2.FONT_HERSHEY_DUPLEX, r / 110, color,
                    max(1, r // 30))
        for it in items:
            b = it["box_px"]
            if min(b[2], cx + r) > max(b[0], cx - r) and min(b[3], cy + r) > max(b[1], cy - r):
                it["occluded"] = True
    elif condition == "crop_edge":
        cut = int(w * 0.78)  # generated layouts end near 85% of the width
        img = np.ascontiguousarray(img[:, :cut])
        for it in items:
            if it["box_px"][2] > cut - 2:
                it["cut"] = True
    elif condition != "clean":
        raise ValueError(condition)
    return img, items, dpi
