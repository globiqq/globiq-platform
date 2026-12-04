"""Tests for the PDF page renderer (render_pages.py). SYNTHETIC PDFs generated with PyMuPDF; no OCR engine, no dataset, no network.

Run (from the project root):
    set PYTHONDONTWRITEBYTECODE=1 && python -m pytest ragab_nlp/tests/ocr_handoff -q -p no:cacheprovider
"""
import sys

sys.dont_write_bytecode = True

import json
import re
from pathlib import Path

import pymupdf
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ocr_test_support as S  # noqa: E402

R, V, A = S.R, S.V, S.A


def test_only_pages_marked_needs_ocr_yes_are_rendered(tmp_path):
    pdf = S.build_pdf(tmp_path / "mixed.pdf", [{"text": S.INVOICE_PAGE}, {"text": S.INVOICE_PAGE, "image_only": True},
                                               {"text": S.INVOICE_PAGE}, {"text": S.INVOICE_PAGE, "few_chars": True}])
    reading, report = S.prepare(tmp_path, pdf)
    assert [p["needs_ocr"] for p in reading["pages"]] == ["no", "yes", "no", "yes"]
    assert [p["page_number"] for p in report["request"]["pages"]] == [2, 4]        # 1-based, original numbers, pages skipped
    files = sorted(p.name for p in (tmp_path / "handoff" / "outgoing" / report["ocr_document_id"]).iterdir())
    assert files == ["p0002.png", "p0004.png", "request.json"]


def test_possible_pages_are_not_sent_by_default_but_can_be_included(tmp_path):
    pdf = S.build_pdf(tmp_path / "vector.pdf", [{"graphics_only": True}, {"text": S.INVOICE_PAGE, "image_only": True}])
    reading = S.read(pdf)
    assert [p["needs_ocr"] for p in reading["pages"]] == ["possible", "yes"]
    default = R.render_document(pdf, reading, tmp_path / "h1")
    assert [p["page_number"] for p in default["request"]["pages"]] == [2]
    included = R.render_document(pdf, reading, tmp_path / "h2", include=("yes", "possible"))
    assert [p["page_number"] for p in included["request"]["pages"]] == [1, 2]
    assert R.DEFAULT_INCLUDE == ("yes",)


def test_nothing_to_send_returns_none_and_writes_nothing(tmp_path):
    pdf = S.build_pdf(tmp_path / "text.pdf", [{"text": S.INVOICE_PAGE}])
    assert R.render_document(pdf, S.read(pdf), tmp_path / "handoff") is None
    assert not (tmp_path / "handoff").exists()


def test_image_size_and_dpi_are_the_real_values(tmp_path):
    pdf = S.build_pdf(tmp_path / "scan.pdf", [{"text": S.INVOICE_PAGE, "image_only": True}])
    _, report = S.prepare(tmp_path, pdf)
    page = report["request"]["pages"][0]
    assert page["image"] == {"format": "png", "width": 1240, "height": 1755, "dpi": 150}
    png = tmp_path / "handoff" / "outgoing" / page["image_file"]
    assert V.png_size(png) == (1240, 1755)
    with pymupdf.open(png) as img:   # reads the file independently of the request
        assert (img[0].rect.width > 0) and pymupdf.Pixmap(str(png)).width == 1240
    assert round(pymupdf.Pixmap(str(png)).xres) == 150


@pytest.mark.parametrize("rotation", [0, 90, 180, 270])
def test_page_rotation_is_applied_and_recorded(tmp_path, rotation):
    pdf = S.build_pdf(tmp_path / f"rot{rotation}.pdf", [{"text": S.INVOICE_PAGE, "image_only": True, "rotation": rotation}])
    reading, report = S.prepare(tmp_path, pdf)
    page = report["request"]["pages"][0]
    assert page["rotation_applied_deg"] == rotation == reading["pages"][0]["rotation"]
    width, height = (1240, 1755) if rotation in (0, 180) else (1755, 1240)       # a 90/270 page is landscape when displayed
    assert (page["image"]["width"], page["image"]["height"]) == (width, height)
    assert V.check_images(report["request"], tmp_path / "handoff" / "outgoing")["valid"]


def test_dpi_is_configurable_and_recorded(tmp_path):
    pdf = S.build_pdf(tmp_path / "scan.pdf", [{"text": S.INVOICE_PAGE, "image_only": True}])
    report = R.render_document(pdf, S.read(pdf), tmp_path / "h", dpi=72)
    page = report["request"]["pages"][0]
    assert page["image"]["dpi"] == 72 and (page["image"]["width"], page["image"]["height"]) == (595, 842)


def test_request_is_valid_and_contains_no_source_information(tmp_path):
    pdf = S.build_pdf(tmp_path / "secret_invoice_dataset_config.pdf", [{"text": S.INVOICE_PAGE, "image_only": True}])
    reading, report = S.prepare(tmp_path, pdf)
    request = report["request"]
    assert V.validate_request(request)["valid"]
    text = Path(report["request_path"]).read_text(encoding="utf-8")
    for leak in ("secret_invoice", "dataset", "invoice", reading["document_id"], reading["intake_content_sha256"], str(tmp_path)):
        assert leak.lower() not in text.lower(), leak
    for path in (tmp_path / "handoff" / "outgoing").rglob("*"):
        assert "secret" not in str(path.relative_to(tmp_path / "handoff" / "outgoing")).lower()


def test_document_id_is_random_opaque_and_unique(tmp_path):
    pdf = S.build_pdf(tmp_path / "scan.pdf", [{"text": S.INVOICE_PAGE, "image_only": True}])
    reading = S.read(pdf)
    ids = {R.render_document(pdf, reading, tmp_path / "h")["ocr_document_id"] for _ in range(5)}
    assert len(ids) == 5 and all(re.fullmatch(r"d_[0-9a-f]{12}", i) for i in ids)
    assert not any(i[2:] in reading["document_id"] or i[2:] in reading["intake_content_sha256"] for i in ids)


def test_private_id_map_stays_outside_the_shared_folder(tmp_path):
    pdf = S.build_pdf(tmp_path / "scan.pdf", [{"text": S.INVOICE_PAGE, "image_only": True}])
    reading, report = S.prepare(tmp_path, pdf)
    id_map = A.load_id_map(tmp_path / "handoff")
    entry = id_map[report["ocr_document_id"]]
    assert entry["reading_document_id"] == reading["document_id"] and entry["pages_sent"] == [1]
    assert A.id_map_path(tmp_path / "handoff").parent.name == "private"
    shared = "".join(p.read_text(encoding="utf-8", errors="ignore") for p in (tmp_path / "handoff" / "outgoing").rglob("*.json"))
    assert reading["document_id"] not in shared


def test_png_files_carry_no_text_metadata(tmp_path):
    pdf = S.build_pdf(tmp_path / "scan.pdf", [{"text": S.INVOICE_PAGE, "image_only": True}])
    _, report = S.prepare(tmp_path, pdf)
    png = tmp_path / "handoff" / "outgoing" / report["request"]["pages"][0]["image_file"]
    assert set(S.png_chunks(png)) <= {"IHDR", "pHYs", "IDAT", "IEND"}, S.png_chunks(png)


def test_refuses_a_different_pdf_than_reading_read(tmp_path):
    first = S.build_pdf(tmp_path / "a.pdf", [{"text": S.INVOICE_PAGE, "image_only": True}])
    other = S.build_pdf(tmp_path / "b.pdf", [{"text": [(60, 100, "RECEIPT", 28)], "image_only": True}])
    with pytest.raises(R.RenderError) as exc:
        R.render_document(other, S.read(first), tmp_path / "h")
    assert exc.value.code == "pdf_mismatch"
    assert not (tmp_path / "h").exists()


def test_refuses_a_pdf_with_a_different_page_count(tmp_path):
    pdf = S.build_pdf(tmp_path / "a.pdf", [{"text": S.INVOICE_PAGE, "image_only": True}])
    reading = S.read(pdf)
    reading["intake_content_sha256"] = None            # hash unavailable: the page count still protects against a mix-up
    reading["page_count"] = 2
    with pytest.raises(R.RenderError) as exc:
        R.render_document(pdf, reading, tmp_path / "h")
    assert exc.value.code == "pdf_mismatch"


def test_oversized_page_is_recorded_not_fatal(tmp_path):
    pdf = S.build_pdf(tmp_path / "scan.pdf", [{"text": S.INVOICE_PAGE, "image_only": True}, {"text": S.INVOICE_PAGE, "image_only": True}])
    report = R.render_document(pdf, S.read(pdf), tmp_path / "h", max_pixels=10)
    assert report["request"] is None
    assert [n["code"] for n in report["not_rendered"]] == ["page_too_large", "page_too_large"]


def test_reading_result_is_not_changed_by_rendering(tmp_path):
    pdf = S.build_pdf(tmp_path / "scan.pdf", [{"text": S.INVOICE_PAGE, "image_only": True}])
    reading = S.read(pdf)
    before = json.dumps(reading, sort_keys=True)
    R.render_document(pdf, reading, tmp_path / "h")
    assert json.dumps(reading, sort_keys=True) == before


def test_cli_renders_and_reports(tmp_path):
    import subprocess
    pdf = S.build_pdf(tmp_path / "scan.pdf", [{"text": S.INVOICE_PAGE, "image_only": True}])
    out = subprocess.run([sys.executable, "-I", str(S.ROOT / "ocr_integration" / "render_pages.py"), "--pdf", str(pdf),
                          "--handoff-dir", str(tmp_path / "h")], capture_output=True, text=True)
    assert out.returncode == 0, out.stderr
    assert json.loads(out.stdout)["pages_selected"] == [1]
