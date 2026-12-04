"""Tests for the Track B runner (evaluation/real_pdf_eval). SYNTHETIC PDFs generated on the fly with PyMuPDF.

They check that the runner is strict (refuses incomplete or altered manifests), counts correctly, treats `unknown_type`
as "unresolved is the right answer", and excludes image-only files. They are NOT real documents and prove nothing about
real-world accuracy.

Run (from the project root):
    set PYTHONDONTWRITEBYTECODE=1 && python -m pytest ragab_nlp/tests/understanding -q -p no:cacheprovider
"""
import sys

sys.dont_write_bytecode = True

import csv
from pathlib import Path

import pymupdf
import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "evaluation" / "real_pdf_eval"))
import run_real_pdf_eval as R  # noqa: E402

VALID = R.registry_ids()
COLUMNS = ["file_name", "sha256", "true_type", "reviewer", "review_date", "source", "language", "pages", "notes"]


def make_pdf(path, text=None, image=False):
    doc = pymupdf.open()
    page = doc.new_page()
    if text:
        page.insert_text((72, 72), text, fontsize=24)
    if image:
        pix = pymupdf.Pixmap(pymupdf.csRGB, pymupdf.IRect(0, 0, 200, 200), False)
        pix.clear_with(180)
        page.insert_image(page.rect, pixmap=pix)
    doc.save(path)
    doc.close()
    return path


def write_manifest(folder, entries):
    """entries: list of dicts (missing keys filled with a valid default). Returns (manifest path, pdf dir)."""
    pdf_dir = folder / "pdfs"
    pdf_dir.mkdir(exist_ok=True)
    manifest = folder / "manifest.csv"
    with open(manifest, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=COLUMNS)
        w.writeheader()
        for e in entries:
            row = {"reviewer": "R. Reviewer", "review_date": "2026-01-01", "source": "synthetic test", "language": "en", "pages": "1", "notes": ""}
            row.update(e)
            if "sha256" not in row and (pdf_dir / row["file_name"]).exists():
                row["sha256"] = R.sha256_file(pdf_dir / row["file_name"])
            row.setdefault("sha256", "")
            w.writerow({c: row.get(c, "") for c in COLUMNS})
    return manifest, pdf_dir


def test_an_empty_manifest_is_refused_not_scored(tmp_path):
    manifest, pdf_dir = write_manifest(tmp_path, [])
    rows, problems = R.load_manifest(manifest, pdf_dir, VALID)
    assert rows == [] and "no documents" in problems[0]


def test_incomplete_or_invalid_rows_are_reported(tmp_path):
    make_pdf(tmp_path / "pdfs_a.pdf", "INVOICE")
    (tmp_path / "pdfs").mkdir()
    make_pdf(tmp_path / "pdfs" / "a.pdf", "INVOICE")
    manifest, pdf_dir = write_manifest(tmp_path, [
        {"file_name": "a.pdf", "true_type": "invoice", "reviewer": ""},                 # no reviewer
        {"file_name": "b.pdf", "true_type": "banana"},                                   # bad label and missing file
        {"file_name": "a.pdf", "true_type": "invoice"},                                  # duplicate
        {"file_name": "c.pdf", "true_type": "invoice", "sha256": "0" * 64}])             # missing file
    _, problems = R.load_manifest(manifest, pdf_dir, VALID)
    text = " | ".join(problems)
    assert "empty required column 'reviewer'" in text and "neither a registry id" in text
    assert "file not found" in text and "duplicate file_name" in text


def test_a_file_changed_after_review_is_detected(tmp_path):
    (tmp_path / "pdfs").mkdir()
    make_pdf(tmp_path / "pdfs" / "a.pdf", "INVOICE")
    manifest, pdf_dir = write_manifest(tmp_path, [{"file_name": "a.pdf", "true_type": "invoice"}])
    assert R.load_manifest(manifest, pdf_dir, VALID)[1] == []
    make_pdf(tmp_path / "pdfs" / "a.pdf", "INVOICE changed")
    assert any("sha256 does not match" in p for p in R.load_manifest(manifest, pdf_dir, VALID)[1])


def test_scoring_unknown_type_and_exclusion_of_image_only_files(tmp_path):
    (tmp_path / "pdfs").mkdir()
    make_pdf(tmp_path / "pdfs" / "inv.pdf", "INVOICE")                 # titled: should be detected
    make_pdf(tmp_path / "pdfs" / "odd.pdf", "Minutes of the meeting")  # no known title
    make_pdf(tmp_path / "pdfs" / "scan.pdf", image=True)                # no text layer
    make_pdf(tmp_path / "pdfs" / "po.pdf", "Some letter")               # labelled PO but no title -> unresolved
    manifest, pdf_dir = write_manifest(tmp_path, [
        {"file_name": "inv.pdf", "true_type": "invoice"}, {"file_name": "odd.pdf", "true_type": "unknown_type"},
        {"file_name": "scan.pdf", "true_type": "invoice"}, {"file_name": "po.pdf", "true_type": "purchase_order"}])
    rows, problems = R.load_manifest(manifest, pdf_dir, VALID)
    assert problems == []
    records = {r["file_name"]: r for r in R.evaluate(rows, pdf_dir, R.pipeline.load_config(type_method="rules_baseline"))}
    assert records["inv.pdf"]["answer"] == "invoice" and records["inv.pdf"]["correct"]
    assert records["odd.pdf"]["answer"] == "unresolved" and records["odd.pdf"]["correct"]       # abstaining is right for unknown_type
    assert records["scan.pdf"]["answer"] == "excluded_not_text_based"
    assert records["po.pdf"]["answer"] == "unresolved" and not records["po.pdf"]["correct"]
    s = R.summarise(list(records.values()))
    assert (s["documents_in_manifest"], s["excluded_not_text_based"], s["scored"], s["correct"], s["wrong"],
            s["unresolved_when_a_type_was_expected"]) == (4, 1, 3, 2, 0, 1)


def test_the_command_line_refuses_to_run_on_the_empty_template(tmp_path, monkeypatch, capsys):
    manifest, _ = write_manifest(tmp_path, [])
    monkeypatch.setattr(sys, "argv", ["run", "--manifest", str(manifest), "--out", str(tmp_path / "out.json")])
    with pytest.raises(SystemExit) as exit_info:
        R.main()
    assert exit_info.value.code == 2 and "NOT RUN" in capsys.readouterr().out
    assert not (tmp_path / "out.json").exists()
