"""Reports for one real-document evaluation run: results/evaluation.md, results/fields.csv,
error_analysis/critical_errors.csv and critical_errors.md. Every number comes from evaluation.json."""
from __future__ import annotations

import csv
import json
from collections import Counter
from pathlib import Path

from .errors import CATEGORIES, error_records


SYNTHETIC_BANNER = ("SYNTHETIC DATASET: generated documents in the real-document format, used only to check the "
                    "evaluation tooling. These numbers are not real-world evidence.")


def _pct(r) -> str:
    if not r or r.get("rate") is None:
        return "n/a"
    ci = r.get("ci95")
    return f"{100 * r['rate']:.2f}% ({r['n']:,}/{r['of']:,})" + (f" [{100 * ci[0]:.1f}–{100 * ci[1]:.1f}%]" if ci else "")


def _table(head, rows) -> list[str]:
    return ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(map(str, r)) + " |" for r in rows]


def _field_row(name, f) -> list:
    if not f:
        return [name, "0", "n/a", "", "", "", "", ""]
    d = f["decisions"]
    c = d["counts"]
    return [name, f"{f['visible']:,}", _pct(f["exact"]), f["missing"], c["accepted_wrong"],
            c["needs_review_wrong"] + c["rejected_wrong"], c["needs_review_correct"] + c["needs_review_equivalent"] + c["rejected_correct"],
            _pct(d["warning_recall"])]


FIELD_HEAD = ["", "visible values", "exact", "missing", "wrong & accepted", "wrong & caught", "correct sent to review",
              "warning recall"]


def _text_rows(t) -> list:
    if not t:
        return [["not available", "no page in this group has line annotations"]]
    return [["pages with line annotations", t["pages"]], ["CER", _pct(t["cer"])], ["WER (normalized)", _pct(t["wer_normalized"])],
            ["exact lines", _pct(t["exact_lines"])], ["box precision", _pct(t["box_precision"])],
            ["box recall", _pct(t["box_recall"])], ["box F1", t["box_f1"] if t["box_f1"] is not None else "n/a"],
            ["reading order", _pct(t["reading_order"])]]


def _group_rows(groups: dict) -> list:
    rows = []
    for k, g in groups.items():
        f, t = g.get("fields"), g.get("text")
        rows.append([k, f["visible"] if f else 0, _pct(f["exact"]) if f else "n/a",
                     f["decisions"]["counts"]["accepted_wrong"] if f else "n/a",
                     _pct(f["decisions"]["warning_recall"]) if f else "n/a",
                     _pct(t["cer"]) if t else "n/a (no lines)", t["box_f1"] if t and t["box_f1"] is not None else "n/a"])
    return rows


GROUP_HEAD = ["", "visible critical values", "critical exact", "silent errors", "warning recall", "CER", "box F1"]


def markdown(out: dict) -> str:
    run, s = out["run"], out["summary"]
    crit = s["fields"]["critical"]
    d = crit["decisions"]
    L = [f"# Real-document evaluation — run `{run['run_id']}` ({run['split']})", ""]
    if run.get("dataset_source", "real") != "real":
        L += [f"> **{SYNTHETIC_BANNER}**", ""]
    L += ["Results on the documents listed in this dataset only. They describe this dataset, not documents unlike it.",
          "", "## Run record", ""]
    L += _table(["", ""], [[k, f"`{v}`" if k in ("git_commit", "manifest_sha256", "ground_truth_sha256") else v]
                           for k, v in run.items() if k not in ("thresholds", "limits")])
    L += ["", "Configuration: `" + json.dumps(run["thresholds"]) + "`", "",
          "## Data", ""]
    sk = s["documents"]["skipped"]
    L += _table(["", ""], [["documents scored", s["documents"]["scored"]], ["documents skipped", len(sk)],
                           ["visible critical values", crit["visible"]], ["ambiguous values (not scored)", crit["ambiguous"]],
                           ["unreadable values", s["unreadable"]["n"]], ["fields not present", s["not_present"]]])
    if sk:
        L += ["", "Skipped: " + "; ".join(f"`{x['doc_id']}` ({x['reason']})" for x in sk)]
    L += ["", "## Text metrics", ""] + _table(["", ""], _text_rows(s["text"]))
    L += ["", "## Critical fields", ""]
    iv = s.get("intervals") or {}
    L += _table(["", ""], [
        ["critical exact", _pct(crit["exact"]) + (f" — document bootstrap [{100 * iv['critical_exact']['ci95'][0]:.1f}–{100 * iv['critical_exact']['ci95'][1]:.1f}%]" if iv.get("critical_exact") else "")],
        ["missing (no OCR line over the value)", crit["missing"]],
        ["warning recall (wrong values not accepted)", _pct(d["warning_recall"])],
        ["warning precision (wrong among values sent to review)", _pct(d["warning_precision"])],
        ["**silent critical errors** (wrong value accepted)", f"**{d['counts']['accepted_wrong']}**"],
        ["correct values sent to review", d["counts"]["needs_review_correct"] + d["counts"]["needs_review_equivalent"] + d["counts"]["rejected_correct"]],
        ["accuracy of accepted values", _pct(d["accepted_accuracy"])],
        ["unreadable values where OCR returned text / accepted", f"{s['unreadable']['ocr_text_found']} / {s['unreadable']['accepted']}"]])
    L += ["", "## Per field", ""] + _table(FIELD_HEAD, [_field_row(k, f) for k, f in s["by"]["field"].items()])
    for title, key in (("By document type", "doc_type"), ("By image quality", "quality"), ("By language", "language"),
                       ("By preprocessing", "preprocessing")):
        L += ["", f"## {title}", ""] + _table(GROUP_HEAD, _group_rows(s["by"][key]))
    r = s["review"]
    L += ["", "## Review workflow", ""] + _table(["", ""], [
        ["documents needing review (any critical value not accepted or missing)", _pct(r["documents_needing_review"])],
        ["critical fields needing review", _pct(r["critical_fields_needing_review"])],
        ["false-positive review rate (correct among values sent to review)", _pct(r["false_positive_review_rate"])],
        ["incorrect values not sent to review", r["incorrect_values_not_sent_to_review"]],
        ["accepted readings of values marked unreadable (a person could not read them; nothing to verify against)",
         s["unreadable"]["accepted"]],
        ["correct values sent to review", r["correct_values_sent_to_review"]]])
    why = crit["reasons"]
    L += ["", "## Why values went to review", ""] + (_table(
        ["reason", "wrong values", "correct values", "only reason: wrong", "only reason: correct"],
        [[k, c["wrong"], c["correct"], c["only_wrong"], c["only_correct"]]
         for k, c in sorted(why.items(), key=lambda kv: -(kv[1]["wrong"] + kv[1]["correct"]))]) if why else ["(none)"])
    return "\n".join(L) + "\n"


FIELD_COLS = ["doc_id", "doc_type", "page", "field_id", "name", "critical", "status", "gt", "got", "correct", "equivalent",
              "decision", "reasons", "validation_status", "confidence", "ocr_pass", "located_by", "quality",
              "preprocessing", "language", "block_id"]
ERROR_COLS = ["doc_id", "page", "field_id", "field", "field_type", "status", "gt", "got", "categories", "confidence",
              "ocr_pass", "decision", "reasons", "validation_detected", "sent_to_review", "silent", "equivalent",
              "quality", "preprocessing", "located_by"]


def _cell(v):
    return ";".join(map(str, v)) if isinstance(v, (list, tuple)) else v


def error_markdown(recs: list[dict]) -> str:
    L = ["# Critical errors", "", f"{len(recs)} critical values were wrong, missing, or read where the annotator could not read.", ""]
    cat = Counter(c for r in recs for c in r["categories"])
    L += _table(["category", "errors", "silent (accepted)", "meaning"],
                [[c, n, sum(1 for r in recs if c in r["categories"] and r["silent"]), CATEGORIES.get(c, "")]
                 for c, n in cat.most_common()])
    L += ["", "## Every error", ""]
    L += _table(["doc", "page", "field", "printed", "OCR", "categories", "decision", "validation detected", "pass", "conf."],
                [[f"`{r['doc_id']}`", r["page"], r["field"], f"`{r['gt']}`", f"`{r['got']}`", ", ".join(r["categories"]),
                  r["decision"], r["validation_detected"], r["ocr_pass"], r["confidence"]] for r in recs])
    return "\n".join(L) + "\n"


def write_reports(run_dir: Path, out: dict) -> None:
    run_dir = Path(run_dir)
    (run_dir / "results").mkdir(parents=True, exist_ok=True)
    (run_dir / "error_analysis").mkdir(parents=True, exist_ok=True)
    (run_dir / "results" / "evaluation.md").write_text(markdown(out), encoding="utf-8")
    values = [v for d in out["documents"] if not d.get("skipped") for v in d["values"]]
    with open(run_dir / "results" / "fields.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELD_COLS, extrasaction="ignore")
        w.writeheader()
        for v in values:
            w.writerow({k: _cell(v.get(k)) for k in FIELD_COLS})
    recs = error_records(values)
    with open(run_dir / "error_analysis" / "critical_errors.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=ERROR_COLS, extrasaction="ignore")
        w.writeheader()
        for r in recs:
            w.writerow({k: _cell(r.get(k)) for k in ERROR_COLS})
    (run_dir / "error_analysis" / "critical_errors.md").write_text(error_markdown(recs), encoding="utf-8")
