"""Tests for the manual-testing and Track B utilities (SYNTHETIC PDFs generated into a temporary folder).

They check that the tools tell the truth about the pipeline output (overlays come from Understanding, the original PDF is
not changed, rotated pages get no overlay, nothing is scored without a human-reviewed annotation, N/A instead of 100%),
not that the pipeline is accurate.

Run (from the project root):
    set PYTHONDONTWRITEBYTECODE=1 && python -m pytest ragab_nlp/tests/manual_tools -q -p no:cacheprovider
"""
import sys

sys.dont_write_bytecode = True

import csv
import hashlib
import json
from pathlib import Path

import pymupdf
import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "evaluation" / "manual_review"))
sys.path.insert(0, str(ROOT / "evaluation" / "real_pdf_eval"))
import inspect_document as I  # noqa: E402
import make_synthetic_pdfs as M  # noqa: E402
import prepare_track_b as P  # noqa: E402
import run_track_b as T  # noqa: E402


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


@pytest.fixture(scope="module")
def synth(tmp_path_factory):
    d = tmp_path_factory.mktemp("synth")
    return {"plain": M.invoice(d / "plain.pdf"),
            "conflict": M.invoice(d / "conflict.pdf", extra_party=("SUPPLIER", ["Other Trading Co.", "5 Side Street"])),
            "po": M.purchase_order(d / "po.pdf"), "memo": M.memo(d / "memo.pdf")}


def inspect(pdf, out):
    record = I.reading_stage.local_pdf_record(pdf)
    reading, understanding, extraction = I.run(record, type_method="rules_baseline")
    html = I.build_html("t", "test", record["pdf_path"], reading, understanding, extraction)
    pngs = I.write_overlay_pngs(out, record["pdf_path"], reading, understanding)
    return reading, understanding, extraction, html, pngs


# --- inspection tool --------------------------------------------------------------------------------------------
def test_report_is_drawn_from_pipeline_output_and_the_pdf_is_unchanged(synth, tmp_path):
    before = sha(synth["plain"])
    reading, understanding, _, html, pngs = inspect(synth["plain"], tmp_path)
    assert sha(synth["plain"]) == before                                  # the original PDF is never written
    assert pngs == ["overlay_p1.png"] and (tmp_path / "overlay_p1.png").stat().st_size > 1000
    for key, _, _ in I.LEGEND:
        assert key in html
    table = understanding["item_tables"][0]
    assert f"item table {table['table_id']}: {table['row_count']} rows" in html
    for b in reading["pages"][0]["blocks"]:                                # every block is listed with its order and bbox
        assert f"<td>{b['order']}</td><td>{[round(v, 1) for v in b['bbox']]}</td>" in html


def test_rotated_page_gets_no_overlay_and_a_warning(synth, tmp_path):
    rotated = tmp_path / "rotated.pdf"
    with pymupdf.open(synth["plain"]) as doc:
        doc[0].set_rotation(90)
        doc.save(rotated)
    _, _, _, html, _ = inspect(rotated, tmp_path)
    assert "OI-25" in html and "NO overlay is drawn" in html
    page_part = html.split("<h2>Pages</h2>")[1].split("<h2>Party roles</h2>")[0]
    assert "<rect" not in page_part


def test_party_table_distinguishes_candidate_explicit_conflict_and_unresolved(synth):
    _, understanding, _, _, _ = inspect(synth["conflict"], Path(synth["conflict"]).parent)
    rows = I.party_rows(understanding)
    statuses = {(r["role"], r["status"]) for r in rows}
    assert ("buyer", "CANDIDATE (type convention, proposal)") in statuses
    assert ("supplier_seller", "CONFLICT (not chosen)") in statuses
    assert ("consignee", "UNRESOLVED") in statuses
    text = I.party_table_text(understanding)
    assert "| Region | Detected Role | Status | Evidence | Reason |" in text and "none is a confirmed party identity" in text


def test_category_mapping_covers_every_region_type():
    assert I.category({"type": "item_table", "part": "header"}) == "table_header"
    assert I.category({"type": "item_table", "part": "row", "row_index": 0}) == "table_row"
    assert I.category({"type": "issuer", "outcome": "ambiguous"}) == "ambiguous"
    assert I.category({"type": "unassigned"}) == "unknown"
    assert I.category({"type": "page_furniture"}) == "footer"


# --- Track B preparation ----------------------------------------------------------------------------------------
def test_prepare_registers_text_pdfs_excludes_image_only_and_known_files(synth, tmp_path):
    pdfs = tmp_path / "pdfs"
    pdfs.mkdir()
    (pdfs / "a.pdf").write_bytes(Path(synth["plain"]).read_bytes())
    (pdfs / "b.pdf").write_bytes(Path(synth["po"]).read_bytes())
    doc = pymupdf.open()
    page = doc.new_page()
    pix = pymupdf.Pixmap(pymupdf.csRGB, pymupdf.IRect(0, 0, 100, 100), False)
    pix.clear_with(200)
    page.insert_image(page.rect, pixmap=pix)
    doc.save(pdfs / "scan.pdf")
    used = tmp_path / "used"
    used.mkdir()
    (used / "dev.pdf").write_bytes(Path(synth["po"]).read_bytes())          # b.pdf was "used for development"
    rows, report = P.prepare(pdfs, tmp_path / "ws", exclude_dirs=[used], include_intake=False)
    verdicts = {name: v for name, v, _ in report}
    assert verdicts == {"a.pdf": "INCLUDED", "b.pdf": "EXCLUDED", "scan.pdf": "EXCLUDED"}
    ann = json.loads((tmp_path / "ws" / "annotations" / "TB-0001.json").read_text(encoding="utf-8"))
    assert ann["review_status"] == "draft" and ann["document_type"]["true_type"] == "" and ann["parties"] == []
    rows_again, _ = P.prepare(pdfs, tmp_path / "ws", exclude_dirs=[used], include_intake=False)
    assert [r["eval_id"] for r in rows_again] == ["TB-0001"]                 # ids are stable


# --- Track B runner ---------------------------------------------------------------------------------------------
@pytest.fixture()
def demo(tmp_path):
    return M.track_b_demo(tmp_path)


def test_runner_refuses_draft_annotations(demo):
    ann_file = demo / "annotations" / "TB-DEMO-0001.json"
    ann = json.loads(ann_file.read_text(encoding="utf-8"))
    ann["review_status"] = "draft"
    ann_file.write_text(json.dumps(ann), encoding="utf-8")
    results, problems = T.run(demo, demo / "pdfs", demo / "results")
    assert results is None and any("not 'reviewed'" in p for p in problems)


def test_runner_refuses_a_changed_pdf(demo):
    (demo / "pdfs" / "demo_memo.pdf").write_bytes(b"%PDF-1.4 changed")
    results, problems = T.run(demo, demo / "pdfs", demo / "results")
    assert results is None and any("sha256" in p for p in problems)


def test_synthetic_demo_is_reported_only_under_its_own_set(demo):
    results, problems = T.run(demo, demo / "pdfs", demo / "results")
    assert not problems and list(results["sets"]) == ["synthetic_demo"]
    assert "NOT AN INDEPENDENT EVALUATION" in T.report(results)
    c = results["sets"]["synthetic_demo"]["classification"]
    assert c["documents_scored"] == 3 and c["correct"] == 3 and "unknown_type" not in c["per_type"]
    assert (demo / "results" / "predictions" / "TB-DEMO-0001.json").is_file()


def test_metrics_without_annotations_are_na_not_100_percent(demo):
    results, _ = T.run(demo, demo / "pdfs", demo / "results")
    r = results["sets"]["synthetic_demo"]
    assert r["labels"]["precision"] == "N/A"                       # no document has a complete label list
    assert r["party_roles"]["evidence_reference_correct"] == "N/A"  # no annotated party box
    assert T.ratio(0, 0) == "N/A"


def test_header_only_table_failure_and_wrong_role_are_detected(demo):
    pdf = demo / "pdfs" / "demo_invoice.pdf"
    reading, understanding = T.predict(pdf, T.pipeline.load_config(type_method="rules_baseline"))
    ann = {"regions": [{"region_type": "item_table", "page": 1, "bbox": [40, 360, 560, 700], "expected_rows": 12}],
           "parties": [{"label_text": "BILL TO", "page": 1, "name_text": "Harbor Retail Group", "expected_role": "supplier_seller"},
                       {"label_text": None, "page": 1, "name_text": "Testing Goods Ltd", "expected_role": "supplier_seller",
                        "bbox": [0, 0, 1, 1]}],
           "labels": [{"text": "NO SUCH HEADING", "page": 1}]}
    s = T.score_document(ann, reading, understanding)
    assert s["tables"][0]["failure"] == "header_only" and s["tables"][0]["rows_equal"] is False
    assert [p["result"] for p in s["parties"]] == ["wrong", "correct"]
    assert s["parties"][1]["evidence_reference_correct"] is False          # the annotated box is elsewhere
    assert s["labels"][0]["found"] is False


def test_holdout_and_development_are_never_mixed(demo):
    with open(demo / "manifest.csv", encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))
    rows[0]["set"] = "holdout"
    rows[1]["set"] = "development"
    with open(demo / "manifest.csv", "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    results, problems = T.run(demo, demo / "pdfs", demo / "results")
    assert not problems and set(results["sets"]) == {"holdout", "development", "synthetic_demo"}
    assert all(r["documents_scored"] == 1 for r in (s["classification"] for s in results["sets"].values()))
