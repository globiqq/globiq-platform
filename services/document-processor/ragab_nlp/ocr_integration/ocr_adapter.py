"""OCR adapter (Ragab's side): turns a VALIDATED OCR response page into a Reading-style page, and converts coordinates.

Responsibility split (agreed, handoff 0.1): the OCR/CV side returns recognized text, line-level blocks, order, coordinates,
confidence and image-quality flags. Everything else happens here or later: validation, merging with text-layer pages,
and all NLP. This module never classifies, never normalizes text, never regroups lines or words into fields or tables.

Handoff folder layout (folder-based transport, no API):
    <handoff>/outgoing/<document_id>/request.json   + p0001.png, p0002.png ...   (Ragab -> OCR; image_file is relative to outgoing/)
    <handoff>/incoming/<document_id>/response.json                               (OCR -> Ragab)
    <handoff>/private/id_map.json                                                (Ragab only; maps opaque id -> Reading document id; never shared)

Reading-compatible page (what Understanding consumes) built from an OCR page:
    status "text_readable", needs_ocr "no", width/height = IMAGE pixels, blocks with order/bbox/text,
    plus provenance: text_source "ocr", coordinates {unit, origin, image size, dpi, points_per_pixel, rotation_applied_deg}.
Blocks without a bbox are kept (text, order, confidence) but typed "text_no_position": Understanding only uses type "text"
blocks, so they are NOT used for zones or label matching. This is deliberate: its zone code needs a position.
"""
import sys

sys.dont_write_bytecode = True

import json
from pathlib import Path

import ocr_handoff_validator as V

OUTGOING, INCOMING, PRIVATE = "outgoing", "incoming", "private"
ID_MAP_FILE = "id_map.json"


# ------------------------------------------------------------ paths
def request_path(handoff_dir, document_id):
    return Path(handoff_dir) / OUTGOING / document_id / "request.json"


def response_path(handoff_dir, document_id):
    return Path(handoff_dir) / INCOMING / document_id / "response.json"


def id_map_path(handoff_dir):
    return Path(handoff_dir) / PRIVATE / ID_MAP_FILE


def load_id_map(handoff_dir):
    p = id_map_path(handoff_dir)
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


# ------------------------------------------------------------ coordinates
def points_per_pixel(dpi):
    """PDF points (1/72 inch) per image pixel at the given dpi."""
    return 72.0 / dpi


def image_bbox_to_displayed_points(bbox, image_wh, displayed_wh_points):
    """Image pixels -> PDF points in the DISPLAYED page (rotation applied, as rendered). Scales by the real image/page sizes."""
    sx, sy = displayed_wh_points[0] / image_wh[0], displayed_wh_points[1] / image_wh[1]
    return [bbox[0] * sx, bbox[1] * sy, bbox[2] * sx, bbox[3] * sy]


def displayed_point_to_unrotated(x, y, displayed_wh_points, rotation):
    """Inverse of the page rotation: a point of the displayed (rotated) page -> the same point on the UNROTATED page.

    PyMuPDF reports text coordinates (and so Reading's blocks) in unrotated page space, while the rendered image and
    page.rect are in displayed space. Tested against PyMuPDF's own page.derotation_matrix.
    """
    dw, dh = displayed_wh_points
    if rotation == 0:
        return x, y
    if rotation == 90:
        return y, dw - x          # unrotated height equals displayed width
    if rotation == 180:
        return dw - x, dh - y
    if rotation == 270:
        return dh - y, x          # unrotated width equals displayed height
    raise ValueError(f"unsupported rotation {rotation}")


def image_bbox_to_page_points(bbox, image_wh, displayed_wh_points, rotation=0, unrotated=True):
    """Image-pixel bbox -> PDF-point bbox. With unrotated=True the result is comparable with Reading's text-layer coordinates."""
    x0, y0, x1, y1 = image_bbox_to_displayed_points(bbox, image_wh, displayed_wh_points)
    if not unrotated or rotation == 0:
        return [x0, y0, x1, y1]
    (ax, ay) = displayed_point_to_unrotated(x0, y0, displayed_wh_points, rotation)
    (bx, by) = displayed_point_to_unrotated(x1, y1, displayed_wh_points, rotation)
    return [min(ax, bx), min(ay, by), max(ax, bx), max(ay, by)]


# ------------------------------------------------------------ response -> Reading-style page
def ocr_page_to_reading_page(response_page, request_page, reading_page, engine):
    """Reading-style page for a `text_found` OCR page. `reading_page` is the page Reading produced for the same number."""
    blocks_in = sorted(response_page["blocks"], key=lambda b: b["reading_order"])
    image = response_page["image"]
    dpi = request_page["image"]["dpi"]
    rotation = request_page["rotation_applied_deg"]
    displayed = (reading_page.get("width"), reading_page.get("height"))  # Reading: page.rect, i.e. the displayed page, in points
    can_convert = all(isinstance(v, (int, float)) and v > 0 for v in displayed)
    blocks, without_position, low_confidence = [], 0, 0
    for i, b in enumerate(blocks_in):
        positioned = b["bbox"] is not None
        without_position += 0 if positioned else 1
        low_confidence += 1 if "low_confidence" in b["quality_flags"] else 0
        points = (image_bbox_to_page_points(b["bbox"], (image["width"], image["height"]), displayed, rotation)
                  if positioned and can_convert else None)
        blocks.append({"order": i, "block_no": i, "type": "text" if positioned else "text_no_position",
                       "bbox": list(b["bbox"]) if positioned else None,    # the OCR side's pixel box, value for value (never converted)
                       "bbox_points": points,                              # DERIVED on Ragab's side from bbox; never a replacement for it
                       "text": b["text"],
                       "source": "ocr", "block_id": b["block_id"], "level": b["level"], "ocr_reading_order": b["reading_order"],
                       "confidence": b["confidence"], "quality_flags": list(b["quality_flags"])})
    text = "\n".join(b["text"] for b in blocks)
    return {"page_number": response_page["page_number"], "page_index": response_page["page_number"] - 1,
            "status": "text_readable", "needs_ocr": "no", "failure": None,
            "width": float(image["width"]), "height": float(image["height"]),
            "rotation": reading_page.get("rotation", 0),
            "text": text, "blocks": blocks, "tables": [], "table_error": None,
            "image_count": reading_page.get("image_count", 0), "image_coverage": reading_page.get("image_coverage", 0.0),
            "drawing_count": reading_page.get("drawing_count", 0), "non_space_chars": sum(1 for ch in text if not ch.isspace()),
            "text_source": "ocr",
            "coordinates": {
                "unit": "image_pixels", "origin": "top_left",                  # unit/origin of this page's 'bbox' AND of its 'width'/'height'
                "bbox": {"unit": "image_pixels", "origin": "top_left", "space": "rendered image, page rotation already applied",
                         "provenance": "as returned by the OCR side, unchanged"},
                "bbox_points": {"unit": "pdf_points", "origin": "top_left", "space": "unrotated PDF page (the space of Reading's text-layer boxes)",
                                "derived": True, "derived_from": "bbox", "null_when": "block has no bbox or Reading gave no page size"},
                "width_height": {"unit": "image_pixels", "meaning": "size of the rendered image the OCR side read"},
                "image_width": image["width"], "image_height": image["height"], "dpi": dpi, "points_per_pixel": points_per_pixel(dpi),
                "rotation_applied_deg": rotation,
                "displayed_page_size_points": [displayed[0], displayed[1]] if can_convert else None,
                "note": "Never mix 'bbox' (pixels) with PDF points. Understanding reads 'bbox' together with this page's width/height, both in pixels. "
                        "'bbox_points' is for consumers that need PDF points; it is derived and may be absent."},
            "ocr": {"status": "text_found", "engine": dict(engine), "quality_flags": list(response_page["quality_flags"]),
                    "block_count": len(blocks), "low_confidence_blocks": low_confidence, "blocks_without_position": without_position},
            "reading_before_ocr": {"status": reading_page.get("status"), "needs_ocr": reading_page.get("needs_ocr"),
                                   "non_space_chars": reading_page.get("non_space_chars")}}


def check_response(request, response):
    """Validation of one response against its request (never merges anything that did not pass)."""
    return V.validate_response(response, request)
