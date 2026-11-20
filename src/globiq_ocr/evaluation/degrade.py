"""Controlled damage applied to rendered pages, with matching truth updates (spec section 11)."""
from __future__ import annotations

import copy
import io

import cv2
import numpy as np
from PIL import Image

CONDITIONS = ["clean", "blur", "low_res", "skew", "rot90", "rot180", "noise_jpeg", "shadow_low_contrast",
              "stamp", "crop_edge"]
# Conditions under which a page may legitimately be flagged as not fully readable, so a truly absent field may
# be reported not_processed (coverage_incomplete) instead of not_present.
COVERAGE_RISK = {"blur", "stamp", "crop_edge", "shadow_low_contrast", "noise_jpeg"}
STAMP_TARGETS = ["gross_weight", "total_value", "net_weight", "package_count", "quantity#0"]


def _map_box(b, m: np.ndarray):
    x0, y0, x1, y1 = b
    pts = np.array([[x0, y0, 1], [x1, y0, 1], [x0, y1, 1], [x1, y1, 1]], float).T
    q = m @ pts
    return [round(float(q[0].min()), 1), round(float(q[1].min()), 1),
            round(float(q[0].max()), 1), round(float(q[1].max()), 1)]


def _transform_boxes(fields: dict, m: np.ndarray, page: int) -> None:
    for f in fields.values():
        if f.get("box_px") and f.get("page") == page:
            f["box_px"] = _map_box(f["box_px"], m)


def _relax(f: dict, states: list[str]) -> None:
    f["acceptable_states"] = states


def _stamp(img: np.ndarray, fields: dict, page: int, rng: np.random.Generator) -> None:
    target = next((k for k in STAMP_TARGETS if k in fields and fields[k].get("box_px")
                   and fields[k].get("page") == page and fields[k]["state"] == "extracted"), None)
    h, w = img.shape[:2]
    if target:
        x0, y0, x1, y1 = fields[target]["box_px"]
        cx, cy = int((x0 + x1) / 2), int((y0 + y1) / 2)
    else:
        cx, cy = int(w * 0.6), int(h * 0.3)
    r = int(rng.integers(150, 200))
    color = (200, 30, 40) if rng.random() < 0.5 else (30, 60, 190)
    overlay = img.copy()
    cv2.circle(overlay, (cx, cy), r, color, -1)
    cv2.addWeighted(overlay, 0.55, img, 0.45, 0, img)
    cv2.circle(img, (cx, cy), r, color, 10)
    cv2.circle(img, (cx, cy), r - 25, color, 5)
    cv2.putText(img, "RECEIVED", (cx - int(r * 0.75), cy + 15), cv2.FONT_HERSHEY_DUPLEX, r / 110, color, 6)
    stamp = (cx - r, cy - r, cx + r, cy + r)
    for k, f in fields.items():
        b = f.get("box_px")
        if not b or f.get("page") != page:
            continue
        ix = min(b[2], stamp[2]) - max(b[0], stamp[0])
        iy = min(b[3], stamp[3]) - max(b[1], stamp[1])
        if ix > 0 and iy > 0:
            _relax(f, ["unreadable", "ambiguous"] if k == target else ["extracted", "unreadable", "ambiguous"])


def degrade(rgb: np.ndarray, condition: str, seed: int, fields: dict, dpi: int, page: int = 0
            ) -> tuple[np.ndarray, dict, int]:
    """Return (damaged image, updated truth fields, dpi). Truth boxes follow geometric changes."""
    rng = np.random.default_rng(seed)
    img = rgb.copy()
    fields = copy.deepcopy(fields)
    h, w = img.shape[:2]
    if condition == "blur":
        img = cv2.GaussianBlur(img, (0, 0), 1.7)
    elif condition == "low_res":
        img = cv2.resize(img, (w // 2, h // 2), interpolation=cv2.INTER_AREA)
        _transform_boxes(fields, np.diag([0.5, 0.5, 1.0]), page)
        dpi = dpi // 2
    elif condition == "skew":
        angle = float(rng.choice([-1, 1]) * rng.uniform(2.0, 4.0))
        m = cv2.getRotationMatrix2D((w / 2, h / 2), angle, 1.0)
        img = cv2.warpAffine(img, m, (w, h), flags=cv2.INTER_CUBIC, borderValue=(255, 255, 255))
        _transform_boxes(fields, np.vstack([m, [0, 0, 1]]), page)
    elif condition in ("rot90", "rot180"):
        k = 3 if condition == "rot90" else 2  # rot90: page turned 90 degrees clockwise
        m = np.eye(3)
        for _ in range(k):
            hh, ww = img.shape[:2]
            m = np.array([[0, 1, 0], [-1, 0, ww - 1], [0, 0, 1]], float) @ m
            img = np.ascontiguousarray(np.rot90(img, 1))
        _transform_boxes(fields, m, page)
    elif condition == "noise_jpeg":
        noisy = img.astype(np.float32) + rng.normal(0, 14, img.shape)
        img = np.clip(noisy, 0, 255).astype(np.uint8)
        buf = io.BytesIO()
        Image.fromarray(img).save(buf, "JPEG", quality=35)
        img = np.array(Image.open(io.BytesIO(buf.getvalue())).convert("RGB"))
    elif condition == "shadow_low_contrast":
        grad = np.linspace(0.62, 1.0, w, dtype=np.float32)[None, :, None]
        vgrad = np.linspace(0.9, 1.0, h, dtype=np.float32)[:, None, None]
        img = (90 + img.astype(np.float32) * 0.6) * grad * vgrad
        img = np.clip(img, 0, 255).astype(np.uint8)
    elif condition == "stamp":
        _stamp(img, fields, page, rng)
    elif condition == "crop_edge":
        cut = int(w * 0.88)
        img = np.ascontiguousarray(img[:, :cut])
        for f in fields.values():
            b = f.get("box_px")
            if b and f.get("page") == page and b[2] > cut - 2:
                _relax(f, ["unreadable", "not_processed", "ambiguous"])
    elif condition != "clean":
        raise ValueError(condition)
    if condition in COVERAGE_RISK:
        for f in fields.values():
            if f["state"] in ("not_present",) and "not_processed" not in f["acceptable_states"]:
                f["acceptable_states"] = f["acceptable_states"] + ["not_processed"]
    return img, fields, dpi
