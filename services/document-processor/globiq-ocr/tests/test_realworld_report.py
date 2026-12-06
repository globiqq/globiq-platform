"""v1.0: real-world reports, run comparison and command line (realworld.report / compare / __main__)."""
import csv
import json

import pytest
from PIL import Image

from globiq_ocr.realworld import evaluate as ev
from globiq_ocr.realworld.compare import compare
from globiq_ocr.realworld.report import markdown, write_reports

from test_realworld_eval import F, block, score

from helpers import text_image


def _out(blocks, fields, lines=()):
    r = score(fields, blocks, lines)
    run = ev.run_record("r1", "dev", {"name": "unit", "version": "0.1", "documents": []}, "gthash", "5.3.4")
    return {"run": run, "summary": ev.aggregate([r]), "documents": [r], "seconds_per_page": None}


FIELDS = [F("f1", "cbm", "15.58", [900, 300, 980, 330], row=0), F("f2", "cbm", "1.68", [900, 400, 980, 430], row=1),
          F("f3", "cbm", "13.54", [900, 500, 980, 530], row=2), F("f4", "amount", "6,569.84", [100, 600, 300, 630])]
BLOCKS_V09 = [block(0, "15.58", [898, 298, 982, 332]), block(1, "168", [898, 398, 982, 432]),
              block(2, "13.54", [898, 498, 982, 532]), block(3, "6,969.84", [98, 598, 302, 632])]


def test_reports_are_written(tmp_path):
    out = _out(BLOCKS_V09, FIELDS)
    write_reports(tmp_path, out)
    md = (tmp_path / "results" / "evaluation.md").read_text()
    for section in ("Run record", "Data", "Text metrics", "Critical fields", "Per field", "By document type",
                    "By image quality", "By language", "By preprocessing", "Review workflow", "Why values went to review"):
        assert section in md, section
    assert "not available" in md            # no line annotations in this run: text metrics are not invented
    rows = list(csv.DictReader(open(tmp_path / "results" / "fields.csv")))
    assert len(rows) == 4 and {"gt", "got", "correct", "decision", "reasons", "ocr_pass", "confidence"} <= set(rows[0])
    errs = list(csv.DictReader(open(tmp_path / "error_analysis" / "critical_errors.csv")))
    assert {e["got"] for e in errs} == {"168", "6,969.84"}
    silent = next(e for e in errs if e["got"] == "6,969.84")
    assert silent["silent"] == "True" and "incorrect_digit" in silent["categories"]
    emd = (tmp_path / "error_analysis" / "critical_errors.md").read_text()
    assert "incorrect_digit" in emd and "missing_decimal_point" in emd


def test_compare_separates_transcription_from_review(tmp_path):
    a = _out(BLOCKS_V09, FIELDS)
    b_blocks = list(BLOCKS_V09)
    b_blocks[3] = block(3, "6,569.84", [98, 598, 302, 632])     # a better reading in the "new" version
    b = _out(b_blocks, FIELDS)
    md = compare(a, b, "v0.9", "new")
    assert "OCR transcription" in md and "Validation and review" in md
    assert "| Critical exact |" in md and "Difference" in md
    assert "Values whose OCR reading changed: 1" in md


def test_compare_warns_when_the_datasets_differ():
    a = _out(BLOCKS_V09, FIELDS)
    b = json.loads(json.dumps(a))
    b["run"]["manifest_sha256"] = "other"
    assert "not the same dataset" in compare(a, b, "a", "b")


def test_command_line_end_to_end(tmp_path, capsys):
    from globiq_ocr.realworld.__main__ import main
    root = tmp_path / "rw"
    assert main(["init", str(root), "--name", "cli", "--version", "0.1"]) == 0
    Image.fromarray(text_image([(80, 80, "CBM 15.58")], size=(800, 300), font_px=32)).save(tmp_path / "a.png")
    assert main(["add", str(root), str(tmp_path / "a.png"), "--doc-type", "packing_list", "--split", "dev",
                 "--language", "en", "--quality", "clean_scan", "--dpi", "200"]) == 0
    assert main(["validate", str(root)]) == 0                 # a draft is valid, just not evaluated
    out = capsys.readouterr().out
    assert "draft" in out
    assert main(["evaluate", str(root), "--split", "dev", "--run-id", "c1"]) == 0
    assert (root / "runs" / "c1" / "results" / "evaluation.md").exists()
    assert main(["compare", str(root / "runs" / "c1" / "results" / "evaluation.json"),
                 str(root / "runs" / "c1" / "results" / "evaluation.json")]) == 0


def test_synthetic_runs_are_labelled_as_not_real_world_evidence():
    out = _out(BLOCKS_V09, FIELDS)
    assert "SYNTHETIC" not in markdown(out)
    out["run"]["dataset_source"] = "synthetic"
    md = markdown(out)
    assert "SYNTHETIC" in md.split("## Run record")[0] and "not real-world evidence" in md
    other = _out(BLOCKS_V09, FIELDS)
    assert "SYNTHETIC" in compare(out, other)


def test_review_workflow_shows_accepted_readings_of_unreadable_values():
    md = markdown(_out(BLOCKS_V09, FIELDS))
    section = md.split("## Review workflow")[1].split("##")[0]
    assert "accepted readings of values marked unreadable" in section
