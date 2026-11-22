"""OCR handoff validator, interface version 0.1 (STARTING PROPOSAL, not a final project contract).

Standalone: Python standard library only. The same file is used by Ragab's integration code and shipped unchanged in the
package for the OCR/CV side, so both sides validate with identical rules.

What it checks
  request   (Ragab -> OCR): opaque document id, 1-based page numbers, relative image paths, image size/dpi/rotation.
  response  (OCR -> Ragab): schema version, engine name/version, per-page status, line/word blocks, order, coordinates,
            optional confidence, quality flags; and, when the request is given, that the response answers THAT request
            (same document_id, exactly the requested pages, no duplicates, same image size).
  images    (optional): the PNG files named by the request exist and have the declared size.

What it does NOT do: it never judges the recognized text, never normalizes anything, never infers meaning.
Unknown keys are rejected on purpose: the response is OCR output only (text, order, coordinates, confidence, quality
flags). Keys such as document type, fields, entities, tables, rows or cells are not part of this interface.

Coordinate convention (response): image pixels of the image named in the request, origin at the TOP-LEFT corner,
x grows to the right, y grows downward, bbox = [x0, y0, x1, y1] with x0 <= x1 and y0 <= y1. bbox may be null.

Run:
    python ocr_handoff_validator.py --request outgoing/d_xxx/request.json --images-root outgoing
    python ocr_handoff_validator.py --request outgoing/d_xxx/request.json --response incoming/d_xxx/response.json
    add --json for machine-readable output. Exit code: 0 valid, 1 invalid, 2 a file could not be read.
"""
import sys

sys.dont_write_bytecode = True

import argparse
import json
import math
import re
import struct
from pathlib import Path

INTERFACE_VERSION = "0.1"
REQUEST_SCHEMA = "ocr_request/0.1"
RESPONSE_SCHEMA = "ocr_response/0.1"
COORDINATE_SYSTEM = "image_pixels_top_left"
DOCUMENT_ID_PATTERN = re.compile(r"^d_[0-9a-f]{12}$")
IMAGE_FILE_PATTERN = re.compile(r"^[A-Za-z0-9_][A-Za-z0-9_./-]*$")
PAGE_STATUSES = ("text_found", "no_text_found", "failed")
LEVELS = ("line", "word")
ROTATIONS = (0, 90, 180, 270)
# Image-condition observations only. low_confidence is block-level and only per the engine's documented rule.
PAGE_QUALITY_FLAGS = ("skewed", "rotated", "blurry", "low_contrast", "cropped_edge", "occluded", "unreadable_region")
BLOCK_QUALITY_FLAGS = ("low_confidence", "occluded", "unreadable_region")
BBOX_TOLERANCE_PX = 2.0     # engines sometimes overshoot the image edge by a pixel or two; more than this is reported

REQUEST_KEYS = {"schema_version", "document_id", "languages", "pages"}
REQUEST_PAGE_KEYS = {"page_number", "image_file", "image", "rotation_applied_deg"}
REQUEST_IMAGE_KEYS = {"format", "width", "height", "dpi"}
RESPONSE_KEYS = {"schema_version", "document_id", "engine", "pages"}
ENGINE_KEYS = {"name", "version", "confidence_semantics", "low_confidence_rule"}
RESPONSE_PAGE_KEYS = {"page_number", "status", "failure", "image", "quality_flags", "blocks"}
RESPONSE_IMAGE_KEYS = {"width", "height", "coordinate_system"}
FAILURE_KEYS = {"code", "message"}
BLOCK_KEYS = {"block_id", "reading_order", "level", "text", "bbox", "confidence", "quality_flags"}


class Report:
    def __init__(self):
        self.errors = []
        self.warnings = []

    def error(self, code, path, message):
        self.errors.append({"code": code, "path": path, "message": message})

    def warn(self, code, path, message):
        self.warnings.append({"code": code, "path": path, "message": message})

    def as_dict(self):
        return {"valid": not self.errors, "errors": self.errors, "warnings": self.warnings, "interface_version": INTERFACE_VERSION}


def _is_int(v):
    return isinstance(v, int) and not isinstance(v, bool)


def _is_number(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def _is_text(v):
    return isinstance(v, str) and v.strip() != ""


def _keys(obj, allowed, required, path, report):
    """Reports missing and unexpected keys. Returns True when the object has no key problem."""
    ok = True
    for key in sorted(required - set(obj)):
        report.error("missing_field", f"{path}.{key}" if path else key, f"required field '{key}' is missing")
        ok = False
    for key in sorted(set(obj) - allowed):
        report.error("unexpected_field", f"{path}.{key}" if path else key,
                     f"'{key}' is not part of interface {INTERFACE_VERSION}; the OCR side returns recognized text, order, "
                     "coordinates, confidence and quality flags only")
        ok = False
    return ok


def _quality_flags(value, allowed, path, report):
    if not isinstance(value, list) or not all(isinstance(f, str) for f in value):
        report.error("wrong_type", path, "quality_flags must be a list of strings")
        return
    seen = set()
    for flag in value:
        if flag in seen:
            report.warn("duplicate_quality_flag", path, f"flag '{flag}' is listed twice")
        seen.add(flag)
        if flag not in allowed:
            report.warn("unknown_quality_flag", path, f"flag '{flag}' is not in the agreed list {list(allowed)}; kept as given")


def safe_relative_path(value):
    return (isinstance(value, str) and bool(IMAGE_FILE_PATTERN.match(value)) and ".." not in value.split("/")
            and "//" not in value and not value.endswith("/"))


# ---------------------------------------------------------------- request
def validate_request(request):
    report = Report()
    if not isinstance(request, dict):
        report.error("not_an_object", "", "the request must be a JSON object")
        return report.as_dict()
    _keys(request, REQUEST_KEYS, {"schema_version", "document_id", "pages"}, "", report)
    if request.get("schema_version") != REQUEST_SCHEMA:
        report.error("schema_version_unsupported", "schema_version", f"expected '{REQUEST_SCHEMA}', got {request.get('schema_version')!r}")
    doc_id = request.get("document_id")
    if not (isinstance(doc_id, str) and DOCUMENT_ID_PATTERN.match(doc_id)):
        report.error("document_id_invalid", "document_id", "document_id must be an opaque id of the form d_ + 12 lowercase hex characters")
    if "languages" in request:
        langs = request["languages"]
        if not (isinstance(langs, list) and all(_is_text(x) for x in langs)):
            report.error("wrong_type", "languages", "languages must be a list of non-empty strings")
    pages = request.get("pages")
    if not isinstance(pages, list) or not pages:
        report.error("pages_invalid", "pages", "pages must be a non-empty list")
        return report.as_dict()
    seen, last = set(), 0
    for i, page in enumerate(pages):
        path = f"pages[{i}]"
        if not isinstance(page, dict):
            report.error("not_an_object", path, "a page entry must be an object")
            continue
        _keys(page, REQUEST_PAGE_KEYS, REQUEST_PAGE_KEYS, path, report)
        number = page.get("page_number")
        if not _is_int(number) or number < 1:
            report.error("page_number_invalid", f"{path}.page_number", "page_number must be an integer >= 1 (pages are 1-based)")
        else:
            if number in seen:
                report.error("page_duplicate", f"{path}.page_number", f"page {number} appears more than once")
            elif number < last:
                report.error("page_order", f"{path}.page_number", "request pages must be in ascending order")
            seen.add(number)
            last = max(last, number)
        if not safe_relative_path(page.get("image_file")):
            report.error("image_file_invalid", f"{path}.image_file",
                         "image_file must be a relative path with forward slashes, no '..', no drive letter, no leading '/'")
        image = page.get("image")
        if not isinstance(image, dict):
            report.error("wrong_type", f"{path}.image", "image must be an object")
        else:
            _keys(image, REQUEST_IMAGE_KEYS, REQUEST_IMAGE_KEYS, f"{path}.image", report)
            if image.get("format") != "png":
                report.error("image_format_unsupported", f"{path}.image.format", "only 'png' is supported in interface 0.1")
            for key in ("width", "height"):
                if not _is_int(image.get(key)) or image[key] <= 0:
                    report.error("image_size_invalid", f"{path}.image.{key}", f"{key} must be a positive integer (pixels)")
            if not _is_number(image.get("dpi")) or image["dpi"] <= 0:
                report.error("dpi_invalid", f"{path}.image.dpi", "dpi must be a positive number")
        if page.get("rotation_applied_deg") not in ROTATIONS or isinstance(page.get("rotation_applied_deg"), bool):
            report.error("rotation_invalid", f"{path}.rotation_applied_deg", f"rotation_applied_deg must be one of {list(ROTATIONS)}")
    return report.as_dict()


# ---------------------------------------------------------------- response
def _validate_block(block, image_wh, path, report, state):
    if not isinstance(block, dict):
        report.error("not_an_object", path, "a block must be an object")
        return
    _keys(block, BLOCK_KEYS, BLOCK_KEYS, path, report)
    block_id = block.get("block_id")
    if not _is_text(block_id):
        report.error("block_id_invalid", f"{path}.block_id", "block_id must be a non-empty string")
    elif block_id in state["block_ids"]:
        report.error("block_id_duplicate", f"{path}.block_id", f"block_id '{block_id}' is used more than once in this response")
    else:
        state["block_ids"].add(block_id)
    order = block.get("reading_order")
    if not _is_int(order) or order < 0:
        report.error("reading_order_invalid", f"{path}.reading_order", "reading_order must be an integer >= 0")
    elif order in state["orders"]:
        report.error("reading_order_duplicate", f"{path}.reading_order", f"reading_order {order} is used by two blocks of this page")
    else:
        state["orders"].add(order)
    if block.get("level") not in LEVELS:
        report.error("level_invalid", f"{path}.level", f"level must be one of {list(LEVELS)}")
    text = block.get("text")
    if not isinstance(text, str):
        report.error("text_not_string", f"{path}.text", "text must be a string (recognized text exactly as read)")
    elif text.strip() == "":
        report.warn("empty_text", f"{path}.text", "block text is empty or whitespace only")
    bbox = block.get("bbox")
    if bbox is not None:
        if not (isinstance(bbox, list) and len(bbox) == 4 and all(_is_number(v) for v in bbox)):
            report.error("bbox_invalid", f"{path}.bbox", "bbox must be null or [x0, y0, x1, y1] of four finite numbers")
        elif bbox[2] < bbox[0] or bbox[3] < bbox[1]:
            report.error("bbox_invalid", f"{path}.bbox", "bbox must satisfy x0 <= x1 and y0 <= y1 (origin top-left, y grows downward)")
        elif image_wh:
            w, h = image_wh
            if bbox[0] < -BBOX_TOLERANCE_PX or bbox[1] < -BBOX_TOLERANCE_PX or bbox[2] > w + BBOX_TOLERANCE_PX or bbox[3] > h + BBOX_TOLERANCE_PX:
                report.warn("bbox_out_of_image", f"{path}.bbox", f"bbox {bbox} lies outside the {w}x{h} image by more than {BBOX_TOLERANCE_PX} px")
            if max(bbox) <= 1.0 and max(w, h) > 100:
                state["normalized_suspects"] += 1
    confidence = block.get("confidence")
    if confidence is not None and not _is_number(confidence):
        report.error("confidence_invalid", f"{path}.confidence", "confidence must be null or a finite number (the engine's own scale)")
    _quality_flags(block.get("quality_flags"), BLOCK_QUALITY_FLAGS, f"{path}.quality_flags", report)
    flags = block.get("quality_flags") if isinstance(block.get("quality_flags"), list) else []
    if "low_confidence" in flags:
        state["low_confidence_blocks"] += 1
        if confidence is None:
            report.warn("low_confidence_without_confidence", path, "block is flagged low_confidence but has no confidence value")
    if _is_number(confidence):
        state["has_confidence"] = True


def validate_response(response, request=None):
    """Validates one OCR response. With `request`, also checks that it answers exactly that request."""
    report = Report()
    if not isinstance(response, dict):
        report.error("not_an_object", "", "the response must be a JSON object")
        return report.as_dict()
    _keys(response, RESPONSE_KEYS, RESPONSE_KEYS, "", report)
    if response.get("schema_version") != RESPONSE_SCHEMA:
        report.error("schema_version_unsupported", "schema_version", f"expected '{RESPONSE_SCHEMA}', got {response.get('schema_version')!r}")
    doc_id = response.get("document_id")
    if not (isinstance(doc_id, str) and DOCUMENT_ID_PATTERN.match(doc_id)):
        report.error("document_id_invalid", "document_id", "document_id must be an opaque id of the form d_ + 12 lowercase hex characters")

    engine = response.get("engine")
    engine_ok = isinstance(engine, dict)
    if not engine_ok:
        report.error("wrong_type", "engine", "engine must be an object with at least name and version")
        engine = {}
    else:
        _keys(engine, ENGINE_KEYS, {"name", "version"}, "engine", report)
        for key in ("name", "version"):
            if not _is_text(engine.get(key)):
                report.error("engine_identity_missing", f"engine.{key}", f"engine.{key} must be a non-empty string")
        for key in ("confidence_semantics", "low_confidence_rule"):
            if engine.get(key) is not None and not _is_text(engine.get(key)):
                report.error("wrong_type", f"engine.{key}", f"engine.{key} must be null or a non-empty string")

    request_pages = {}
    if request is not None:
        if not isinstance(request, dict) or not isinstance(request.get("pages"), list):
            report.error("request_unusable", "", "the request passed for cross-checking is not a valid request object")
        else:
            if response.get("document_id") != request.get("document_id"):
                report.error("document_id_mismatch", "document_id",
                             f"response document_id {response.get('document_id')!r} differs from the request's {request.get('document_id')!r}")
            request_pages = {p.get("page_number"): p for p in request["pages"] if isinstance(p, dict)}

    pages = response.get("pages")
    state_totals = {"has_confidence": False, "low_confidence_blocks": 0, "normalized_suspects": 0}
    block_ids = set()
    if not isinstance(pages, list):
        report.error("pages_invalid", "pages", "pages must be a list")
        pages = []
    seen, last = set(), 0
    for i, page in enumerate(pages):
        path = f"pages[{i}]"
        if not isinstance(page, dict):
            report.error("not_an_object", path, "a page entry must be an object")
            continue
        _keys(page, RESPONSE_PAGE_KEYS, RESPONSE_PAGE_KEYS, path, report)
        number = page.get("page_number")
        if not _is_int(number) or number < 1:
            report.error("page_number_invalid", f"{path}.page_number", "page_number must be an integer >= 1 (pages are 1-based)")
        else:
            if number in seen:
                report.error("page_duplicate", f"{path}.page_number", f"page {number} appears more than once in the response")
            elif number < last:
                report.warn("page_order", f"{path}.page_number", "response pages are not in ascending order; the integration sorts by page_number")
            seen.add(number)
            last = max(last, number)
            if request is not None and request_pages and number not in request_pages:
                report.error("page_unexpected", f"{path}.page_number", f"page {number} was not in the request")
        status = page.get("status")
        if status not in PAGE_STATUSES:
            report.error("status_invalid", f"{path}.status", f"status must be one of {list(PAGE_STATUSES)}")
        failure = page.get("failure")
        if status == "failed":
            if not (isinstance(failure, dict) and _is_text(failure.get("code")) and _is_text(failure.get("message"))):
                report.error("failure_required", f"{path}.failure", "a failed page needs failure = {code, message} (non-empty strings)")
            else:
                _keys(failure, FAILURE_KEYS, FAILURE_KEYS, f"{path}.failure", report)
        elif status in ("text_found", "no_text_found") and failure is not None:
            report.error("failure_not_allowed", f"{path}.failure", f"a '{status}' page must have failure = null")

        image = page.get("image")
        image_wh = None
        if image is None:
            if status in ("text_found", "no_text_found"):
                report.error("image_required", f"{path}.image", f"a '{status}' page must report the image size it was read from")
        elif not isinstance(image, dict):
            report.error("wrong_type", f"{path}.image", "image must be null or an object")
        else:
            _keys(image, RESPONSE_IMAGE_KEYS, RESPONSE_IMAGE_KEYS, f"{path}.image", report)
            if image.get("coordinate_system") != COORDINATE_SYSTEM:
                report.error("coordinate_system_invalid", f"{path}.image.coordinate_system", f"must be '{COORDINATE_SYSTEM}'")
            if not (_is_int(image.get("width")) and _is_int(image.get("height")) and image["width"] > 0 and image["height"] > 0):
                report.error("image_size_invalid", f"{path}.image", "width and height must be positive integers (pixels)")
            else:
                image_wh = (image["width"], image["height"])
                wanted = request_pages.get(number)
                if wanted and isinstance(wanted.get("image"), dict):
                    if (wanted["image"].get("width"), wanted["image"].get("height")) != image_wh:
                        report.error("image_size_mismatch", f"{path}.image",
                                     f"response says {image_wh[0]}x{image_wh[1]} px, the request sent "
                                     f"{wanted['image'].get('width')}x{wanted['image'].get('height')} px; coordinates would not line up")
        _quality_flags(page.get("quality_flags"), PAGE_QUALITY_FLAGS, f"{path}.quality_flags", report)

        blocks = page.get("blocks")
        if not isinstance(blocks, list):
            report.error("wrong_type", f"{path}.blocks", "blocks must be a list")
            continue
        if status == "text_found" and not blocks:
            report.error("blocks_required", f"{path}.blocks", "status text_found needs at least one block; use no_text_found for an empty page")
        if status in ("no_text_found", "failed") and blocks:
            report.error("blocks_not_allowed", f"{path}.blocks", f"a '{status}' page must have no blocks")
        state = {"block_ids": block_ids, "orders": set(), "has_confidence": False, "low_confidence_blocks": 0, "normalized_suspects": 0}
        for j, block in enumerate(blocks):
            _validate_block(block, image_wh, f"{path}.blocks[{j}]", report, state)
        state_totals["has_confidence"] |= state["has_confidence"]
        state_totals["low_confidence_blocks"] += state["low_confidence_blocks"]
        state_totals["normalized_suspects"] += state["normalized_suspects"]
        if state["normalized_suspects"]:
            report.warn("bbox_looks_normalized", path, f"{state['normalized_suspects']} bbox values are all <= 1.0 on a large image: "
                        "coordinates must be image pixels, not fractions")

    if request_pages:
        for number in sorted(set(request_pages) - seen):
            report.error("page_missing", "pages", f"page {number} was requested but the response has no entry for it")
    if engine_ok:
        if state_totals["has_confidence"] and engine.get("confidence_semantics") is None:
            report.warn("confidence_semantics_missing", "engine.confidence_semantics",
                        "confidence values are present but the engine's confidence meaning is not documented")
        if state_totals["low_confidence_blocks"] and engine.get("low_confidence_rule") is None:
            report.warn("low_confidence_rule_missing", "engine.low_confidence_rule",
                        "blocks are flagged low_confidence but the engine-specific rule that sets the flag is not documented")
    return report.as_dict()


# ---------------------------------------------------------------- image files
def png_size(path):
    """(width, height) read from a PNG header, or None when the file is not a PNG."""
    with open(path, "rb") as f:
        head = f.read(24)
    if len(head) < 24 or head[:8] != b"\x89PNG\r\n\x1a\n" or head[12:16] != b"IHDR":
        return None
    return struct.unpack(">II", head[16:24])


def check_images(request, images_root):
    """Checks that every image named by a request exists under images_root and has the declared pixel size."""
    report = Report()
    root = Path(images_root)
    for i, page in enumerate(request.get("pages", [])):
        file = page.get("image_file")
        if not safe_relative_path(file):
            continue  # reported by validate_request
        path = root / file
        where = f"pages[{i}].image_file"
        if not path.is_file():
            report.error("image_file_missing", where, f"{file} was not found under the images root")
            continue
        size = png_size(path)
        declared = page.get("image", {})
        if size is None:
            report.error("image_not_png", where, f"{file} is not a PNG file")
        elif size != (declared.get("width"), declared.get("height")):
            report.error("image_size_mismatch_file", where,
                         f"{file} is {size[0]}x{size[1]} px but the request declares {declared.get('width')}x{declared.get('height')}")
    return report.as_dict()


def load_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def merge_reports(*reports):
    out = Report()
    for r in reports:
        out.errors += r["errors"]
        out.warnings += r["warnings"]
    return out.as_dict()


def main():
    parser = argparse.ArgumentParser(description="Validate an OCR handoff request and/or response (interface 0.1).")
    parser.add_argument("--request", help="request.json written by Ragab's page renderer")
    parser.add_argument("--response", help="response.json produced by the OCR side")
    parser.add_argument("--images-root", help="folder that image_file paths are relative to; checks the PNG files exist and match")
    parser.add_argument("--json", action="store_true", help="print the full report as JSON")
    args = parser.parse_args()
    if not args.request and not args.response:
        parser.error("give --request and/or --response")
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        request = load_json(args.request) if args.request else None
        response = load_json(args.response) if args.response else None
    except (OSError, ValueError) as exc:
        print(f"cannot read input: {type(exc).__name__}: {exc}")
        sys.exit(2)
    reports = []
    if request is not None:
        reports.append(validate_request(request))
        if args.images_root:
            reports.append(check_images(request, args.images_root))
    if response is not None:
        reports.append(validate_response(response, request))
    report = merge_reports(*reports)
    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        print("VALID" if report["valid"] else "INVALID", f"({len(report['errors'])} errors, {len(report['warnings'])} warnings)")
        for e in report["errors"]:
            print(f"  ERROR   {e['code']:<28} {e['path']}: {e['message']}")
        for w in report["warnings"]:
            print(f"  warning {w['code']:<28} {w['path']}: {w['message']}")
    sys.exit(0 if report["valid"] else 1)


if __name__ == "__main__":
    main()
