"""Compare two evaluation runs on the same dataset (e.g. v0.9 baseline vs a new version).

Transcription metrics (what the OCR read) and decision metrics (what review did with it) are reported separately, so a
change in one is never presented as a change in the other. Values whose OCR reading changed are counted directly.
"""
from __future__ import annotations


def _rate(r):
    return None if not r or r.get("rate") is None else r["rate"]


def _fmt(x, pct=True):
    if x is None:
        return "n/a"
    return f"{100 * x:.2f}%" if pct else (f"{x:,}" if isinstance(x, int) else f"{x:.3f}")


def _diff(a, b, pct=True):
    if a is None or b is None:
        return "n/a"
    d = b - a
    return (f"{100 * d:+.2f} pt" if pct else (f"{d:+,}" if isinstance(d, int) else f"{d:+.3f}")) if d else "0"


def _rows(sa: dict, sb: dict):
    ta, tb = sa.get("text") or {}, sb.get("text") or {}
    ca, cb = sa["fields"]["critical"], sb["fields"]["critical"]
    da, db = ca["decisions"], cb["decisions"]
    ocr = [("CER", _rate(ta.get("cer")), _rate(tb.get("cer")), True),
           ("WER (normalized)", _rate(ta.get("wer_normalized")), _rate(tb.get("wer_normalized")), True),
           ("Exact lines", _rate(ta.get("exact_lines")), _rate(tb.get("exact_lines")), True),
           ("Box precision", _rate(ta.get("box_precision")), _rate(tb.get("box_precision")), True),
           ("Box recall", _rate(ta.get("box_recall")), _rate(tb.get("box_recall")), True),
           ("Box F1", ta.get("box_f1"), tb.get("box_f1"), False),
           ("Reading order", _rate(ta.get("reading_order")), _rate(tb.get("reading_order")), True),
           ("Critical exact", _rate(ca["exact"]), _rate(cb["exact"]), True),
           ("Critical values missing", ca["missing"], cb["missing"], False)]
    for name in sorted(set(sa["by"]["field"]) | set(sb["by"]["field"])):
        fa, fb = sa["by"]["field"].get(name), sb["by"]["field"].get(name)
        ocr.append((f"Exact: {name}", _rate(fa and fa["exact"]), _rate(fb and fb["exact"]), True))
    rev = [("Warning recall", _rate(da["warning_recall"]), _rate(db["warning_recall"]), True),
           ("Warning precision", _rate(da["warning_precision"]), _rate(db["warning_precision"]), True),
           ("Silent critical errors", da["counts"]["accepted_wrong"], db["counts"]["accepted_wrong"], False),
           ("Correct values sent to review", sa["review"]["correct_values_sent_to_review"],
            sb["review"]["correct_values_sent_to_review"], False),
           ("Documents needing review", _rate(sa["review"]["documents_needing_review"]),
            _rate(sb["review"]["documents_needing_review"]), True),
           ("Critical fields needing review", _rate(sa["review"]["critical_fields_needing_review"]),
            _rate(sb["review"]["critical_fields_needing_review"]), True),
           ("Unreadable values accepted", sa["unreadable"]["accepted"], sb["unreadable"]["accepted"], False)]
    return ocr, rev


def changed_readings(a: dict, b: dict) -> list[tuple]:
    va = {(v["doc_id"], v["field_id"]): v for d in a["documents"] if not d.get("skipped") for v in d["values"]}
    vb = {(v["doc_id"], v["field_id"]): v for d in b["documents"] if not d.get("skipped") for v in d["values"]}
    return [(k, va[k]["got"], vb[k]["got"]) for k in sorted(set(va) & set(vb)) if va[k]["got"] != vb[k]["got"]]


def compare(a: dict, b: dict, label_a: str = "baseline", label_b: str = "new") -> str:
    L = [f"# Comparison: {label_a} vs {label_b}", ""]
    ra, rb = a["run"], b["run"]
    if any(r.get("dataset_source", "real") != "real" for r in (ra, rb)):
        L += ["> **SYNTHETIC DATASET: at least one run used generated documents. This comparison checks the tooling; "
              "it is not real-world evidence.**", ""]
    if ra.get("manifest_sha256") != rb.get("manifest_sha256") or ra.get("ground_truth_sha256") != rb.get("ground_truth_sha256"):
        L += ["**Warning: not the same dataset or ground truth** (manifest or annotation hashes differ); the numbers "
              "below are not directly comparable.", ""]
    L += [f"- {label_a}: commit `{ra.get('git_commit')}`, run `{ra.get('run_id')}`, {ra.get('evaluated_at')}",
          f"- {label_b}: commit `{rb.get('git_commit')}`, run `{rb.get('run_id')}`, {rb.get('evaluated_at')}", ""]
    ocr, rev = _rows(a["summary"], b["summary"])
    for title, rows in (("OCR transcription (what was read)", ocr), ("Validation and review (what was done with it)", rev)):
        L += [f"## {title}", "", f"| Metric | {label_a} | {label_b} | Difference |", "|---|---:|---:|---:|"]
        L += [f"| {n} | {_fmt(x, p)} | {_fmt(y, p)} | {_diff(x, y, p)} |" for n, x, y, p in rows]
        L.append("")
    ch = changed_readings(a, b)
    L += [f"Values whose OCR reading changed: {len(ch)}", ""]
    L += [f"- `{k[0]}` {k[1]}: `{x}` -> `{y}`" for k, x, y in ch[:50]]
    if len(ch) > 50:
        L.append(f"- … {len(ch) - 50} more")
    return "\n".join(L) + "\n"
