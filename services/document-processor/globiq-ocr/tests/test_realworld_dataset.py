"""v1.0: real-world dataset tooling (realworld.dataset). Originals are copied read-only, checksummed and never
modified; page images are derived; every document gets a fixed split and a draft ground-truth skeleton."""
import json
import os
import stat

import pytest
from PIL import Image

from globiq_ocr.realworld import dataset as ds

from helpers import text_image


def _png(path, text="INVOICE No: INV-1"):
    Image.fromarray(text_image([(80, 80, text)], size=(1000, 700), font_px=28)).save(path)
    return path


def _pdf(path, pages=2):
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfgen import canvas
    c = canvas.Canvas(str(path), pagesize=A4)
    for i in range(pages):
        c.drawString(72, 760, f"COMMERCIAL INVOICE page {i + 1}")
        c.showPage()
    c.save()
    return path


@pytest.fixture
def root(tmp_path):
    r = tmp_path / "rw"
    ds.init_dataset(r, name="unit-test", version="0.1")
    return r


def test_init_writes_a_manifest(root):
    m = json.loads((root / "dataset.json").read_text())
    assert m["name"] == "unit-test" and m["version"] == "0.1" and m["documents"] == []
    assert m["schema_version"] == ds.MANIFEST_VERSION


def test_add_image_copies_the_original_read_only_and_renders_a_page(root, tmp_path):
    src = _png(tmp_path / "scan.png")
    before = src.read_bytes()
    doc = ds.add_document(root, src, doc_type="commercial_invoice", split="dev", language="en", quality=["clean_scan"])
    assert src.read_bytes() == before                       # the caller's file is untouched
    orig = root / doc["original"]
    assert orig.read_bytes() == before and doc["sha256"] == ds.sha256_file(src)
    assert not (os.stat(orig).st_mode & stat.S_IWUSR)        # read-only copy
    assert doc["kind"] == "image" and len(doc["pages"]) == 1
    page = root / doc["pages"][0]["image"]
    assert page.suffix == ".png" and Image.open(page).size == (1000, 700)
    gt = json.loads((root / "ground_truth" / f"{doc['doc_id']}.json").read_text())
    assert gt["annotation"]["status"] == "draft" and gt["fields"] == [] and gt["doc_type"] == "commercial_invoice"


def test_add_jpeg_keeps_the_original_bytes_and_makes_a_png_page(root, tmp_path):
    src = tmp_path / "photo.jpg"
    Image.open(_png(tmp_path / "x.png")).convert("RGB").save(src, quality=85)
    doc = ds.add_document(root, src, doc_type="packing_list", split="dev", language="en", quality=["photo"])
    assert (root / doc["original"]).read_bytes() == src.read_bytes()
    assert (root / doc["pages"][0]["image"]).suffix == ".png"


def test_add_pdf_renders_every_page(root, tmp_path):
    doc = ds.add_document(root, _pdf(tmp_path / "ci.pdf", 2), doc_type="commercial_invoice", split="heldout",
                          language="en", quality=["digital_pdf"], dpi=150)
    assert doc["kind"] == "pdf" and [p["page"] for p in doc["pages"]] == [1, 2]
    assert all(p["dpi"] == 150 for p in doc["pages"])
    w, h = Image.open(root / doc["pages"][0]["image"]).size
    assert abs(w - 1240) <= 2 and abs(h - 1754) <= 2                 # A4 at 150 dpi


def test_the_same_document_cannot_be_added_twice(root, tmp_path):
    src = _png(tmp_path / "a.png")
    ds.add_document(root, src, doc_type="commercial_invoice", split="dev", language="en", quality=[])
    with pytest.raises(ValueError, match="already"):
        ds.add_document(root, src, doc_type="commercial_invoice", split="heldout", language="en", quality=[])


def test_unknown_split_or_document_type_is_refused(root, tmp_path):
    src = _png(tmp_path / "a.png")
    with pytest.raises(ValueError):
        ds.add_document(root, src, doc_type="commercial_invoice", split="test", language="en", quality=[])
    with pytest.raises(ValueError):
        ds.add_document(root, src, doc_type="menu", split="dev", language="en", quality=[])


def test_a_changed_original_fails_verification(root, tmp_path):
    doc = ds.add_document(root, _png(tmp_path / "a.png"), doc_type="commercial_invoice", split="dev", language="en",
                          quality=[])
    orig = root / doc["original"]
    os.chmod(orig, stat.S_IWUSR | stat.S_IRUSR)
    orig.write_bytes(orig.read_bytes() + b"x")
    with pytest.raises(ds.DatasetError, match="checksum"):
        ds.load_dataset(root)


def test_load_dataset_selects_by_split(root, tmp_path):
    ds.add_document(root, _png(tmp_path / "a.png", "A"), doc_type="commercial_invoice", split="dev", language="en", quality=[])
    ds.add_document(root, _png(tmp_path / "b.png", "B"), doc_type="bill_of_lading", split="heldout", language="en", quality=[])
    m = ds.load_dataset(root)
    assert [d["doc_type"] for d in ds.documents(m, "dev")] == ["commercial_invoice"]
    assert [d["doc_type"] for d in ds.documents(m, "heldout")] == ["bill_of_lading"]
    assert len(ds.documents(m, "all")) == 2


def test_large_photo_can_be_downscaled_into_a_derived_page_only(root, tmp_path):
    src = tmp_path / "big.png"
    Image.new("RGB", (6000, 4000), "white").save(src)
    doc = ds.add_document(root, src, doc_type="packing_list", split="dev", language="en", quality=["photo"], max_side=3000)
    assert Image.open(root / doc["pages"][0]["image"]).size == (3000, 2000)
    assert (root / doc["original"]).read_bytes() == src.read_bytes()
    assert doc["pages"][0]["downscaled_from"] == [6000, 4000]


def test_dataset_source_defaults_to_real_and_can_be_marked_synthetic(tmp_path, root):
    assert ds.load_dataset(root)["source"] == "real"
    m = ds.init_dataset(tmp_path / "syn", "check", "0.1", source="synthetic")
    assert m["source"] == "synthetic" and ds.load_dataset(tmp_path / "syn")["source"] == "synthetic"
    with pytest.raises(ValueError):
        ds.init_dataset(tmp_path / "bad", "x", "0.1", source="mixed")
