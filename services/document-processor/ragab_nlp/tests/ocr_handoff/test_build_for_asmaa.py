"""Tests for the package builder/verifier (build_for_asmaa.py). Uses a SYNTHETIC sample set generated on the fly (PDF pages rendered by
the real renderer), never the real sample set, never the network, never the project's own folders: everything is built under tmp_path.

Run (from the project root):
    set PYTHONDONTWRITEBYTECODE=1 && python -m pytest ragab_nlp/tests/ocr_handoff -q -p no:cacheprovider
"""
import sys

sys.dont_write_bytecode = True

import csv
import json
import zipfile
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ocr_test_support as S  # noqa: E402

sys.path.insert(0, str(S.ROOT / "ocr_integration"))
import build_for_asmaa as B  # noqa: E402


@pytest.fixture
def samples(tmp_path):
    """A synthetic sample set in the same shape build_ocr_samples.py produces."""
    pdf = S.build_pdf(tmp_path / "src.pdf", [{"text": S.INVOICE_PAGE, "image_only": True}, {"text": S.INVOICE_PAGE, "image_only": True}])
    reading = S.read(pdf)
    out = tmp_path / "samples"
    rows = []
    for _ in range(2):
        report = S.R.render_document(pdf, reading, tmp_path / "work")
        doc = report["ocr_document_id"]
        for p in report["request"]["pages"]:
            rows.append([doc, p["page_number"], p["image_file"], p["image"]["width"], p["image"]["height"]])
    (out).mkdir()
    for src in (tmp_path / "work" / "outgoing").iterdir():
        import shutil
        shutil.copytree(src, out / src.name)
    with open(out / "MANIFEST.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["document_id", "page_number", "image_file", "width_px", "height_px"])
        w.writerows(rows)
    return out


def test_build_and_verify_a_package(tmp_path, samples):
    out = tmp_path / "out"
    out.mkdir()
    built = B.build(out, samples)
    assert (out / "for_asmaa").is_dir() and (out / "for_asmaa.zip").is_file()
    result = B.verify(built["zip"])
    assert result["ok"], result["problems"]
    assert result["summary"]["sample_documents"] == 2 and result["summary"]["sample_images"] == 4
    names = set(result["files"])
    assert {"README.md", "docs/OCR_RESPONSIBILITY.md", "docs/HANDOFF_SPEC.md", "docs/GUIDE_ADDENDUM_OCR_ONLY.md", "tools/ocr_handoff_validator.py", "CHECKSUMS.sha256",
            "schemas/ocr_request.schema.json", "schemas/ocr_response.schema.json", "examples/example_request.json",
            "examples/example_response.json", "sample_inputs/MANIFEST.csv", "sample_inputs/SAMPLES_README.md"} <= names


def test_package_has_no_nlp_ml_data_or_private_files(tmp_path, samples):
    out = tmp_path / "out"
    out.mkdir()
    built = B.build(out, samples)
    with zipfile.ZipFile(built["zip"]) as z:
        names = z.namelist()
    joined = " ".join(names).lower()
    for banned in ("ml/", "models", ".joblib", "understanding", "reading_stage", "intake", "private", "id_map", "config/", "evaluation",
                   "cache", ".env", "credential", "__pycache__", ".pyc", "tests/"):
        assert banned not in joined, banned
    assert all(n.startswith("for_asmaa/") for n in names)


def test_zip_is_reproducible(tmp_path, samples):
    a, b = tmp_path / "a", tmp_path / "b"
    a.mkdir(), b.mkdir()
    B.build(a, samples), B.build(b, samples)
    assert (a / "for_asmaa.zip").read_bytes() == (b / "for_asmaa.zip").read_bytes()


def test_existing_folder_is_never_overwritten(tmp_path, samples):
    out = tmp_path / "out"
    (out / "for_asmaa").mkdir(parents=True)
    keep = out / "for_asmaa" / "asmaa_work.txt"
    keep.write_text("someone else's work", encoding="utf-8")
    with pytest.raises(B.PackageError):
        B.build(out, samples)
    with pytest.raises(B.PackageError):                 # even with --replace: it was not built by this tool
        B.build(out, samples, replace=True)
    assert keep.read_text(encoding="utf-8") == "someone else's work" and not (out / "for_asmaa.zip").exists()


def test_replace_only_works_on_a_folder_this_tool_built(tmp_path, samples):
    out = tmp_path / "out"
    out.mkdir()
    B.build(out, samples)
    with pytest.raises(B.PackageError):
        B.build(out, samples)                            # no --replace: refused
    assert B.verify(B.build(out, samples, replace=True)["zip"])["ok"]


def test_missing_sample_set_is_reported_not_papered_over(tmp_path):
    with pytest.raises(B.PackageError):
        B.build(tmp_path, tmp_path / "nothing_here")


def test_verifier_catches_forbidden_text(tmp_path, samples):
    out = tmp_path / "out"
    out.mkdir()
    built = B.build(out, samples)
    tampered = tmp_path / "tampered.zip"
    with zipfile.ZipFile(built["zip"]) as src, zipfile.ZipFile(tampered, "w") as dst:
        for info in src.infolist():
            data = src.read(info.filename)
            if info.filename.endswith("docs/HANDOFF_SPEC.md"):
                data += b"\nsee C:\\Users\\someone\\project and the document_type column\n"
            dst.writestr(info, data)
    result = B.verify(tampered)
    assert not result["ok"]
    text = " ".join(result["problems"])
    assert "forbidden text" in text and "checksum mismatch" in text


def test_verifier_catches_extra_files_and_png_metadata(tmp_path, samples):
    out = tmp_path / "out"
    out.mkdir()
    built = B.build(out, samples)
    extra = tmp_path / "extra.zip"
    with zipfile.ZipFile(built["zip"]) as src, zipfile.ZipFile(extra, "w") as dst:
        for info in src.infolist():
            data = src.read(info.filename)
            if info.filename.endswith("p0001.png"):    # add a tEXt chunk before IEND
                body = b"Source\x00some/dataset"
                import binascii
                chunk = len(body).to_bytes(4, "big") + b"tEXt" + body + binascii.crc32(b"tEXt" + body).to_bytes(4, "big")
                data = data[:-12] + chunk + data[-12:]
            dst.writestr(info, data)
        dst.writestr("for_asmaa/ml/model.joblib", b"x")
        dst.writestr("../escape.txt", b"x")
    problems = " ".join(B.verify(extra)["problems"])
    assert "unexpected chunks" in problems and "not on the allowlist" in problems and "unsafe path" in problems


def test_verifier_catches_a_manifest_that_does_not_match(tmp_path, samples):
    manifest = samples / "MANIFEST.csv"
    manifest.write_text(manifest.read_text(encoding="utf-8") + "d_000000000000,1,d_000000000000/p0001.png,1,1\n", encoding="utf-8")
    out = tmp_path / "out"
    out.mkdir()
    result = B.verify(B.build(out, samples)["zip"])
    assert not result["ok"] and any("MANIFEST" in p for p in result["problems"])


def test_shipped_templates_and_docs_pass_the_forbidden_text_rules():
    for src in list(B.FIXED_FILES.values()):
        if Path(src).suffix in (".md", ".json", ".py"):
            low = Path(src).read_text(encoding="utf-8").lower()
            assert not [bad for bad in B.FORBIDDEN_TEXT if bad in low], (src, [bad for bad in B.FORBIDDEN_TEXT if bad in low])
