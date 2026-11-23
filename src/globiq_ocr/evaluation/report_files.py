"""Report files for one evaluation run, written to <report>/<label>/ (label = source-split, e.g. synthetic-test).

  ocr_evaluation_report.json        the full aggregate (every number with numerator and denominator)
  ocr_evaluation_report.md          the report model as Markdown
  ocr_evaluation_report.html        self-contained HTML (tables + embedded charts)
  ocr_evaluation_report.txt         the terminal report
  character_confusion.csv           every error pair: actual, predicted, kind, count, share of errors
  character_confusion_matrix.csv    actual x predicted over the most-confused characters
  per_document.csv                  one row per document (skipped documents included, with the reason)
  charts/*.png                      only if matplotlib is installed (optional; nothing else needs it)
"""
from __future__ import annotations

import base64
import csv
import html
import json
from pathlib import Path

from .confusion import confusion_matrix, from_list, show
from .report_model import Section, build_sections, render_markdown, render_text

FILES = ("ocr_evaluation_report.json", "ocr_evaluation_report.md", "ocr_evaluation_report.html",
         "ocr_evaluation_report.txt", "character_confusion.csv", "character_confusion_matrix.csv", "per_document.csv")


def title_for(agg: dict) -> str:
    return f"OCR evaluation report: {agg['dataset']['label']}"


def write_all(agg: dict, docs: list[dict], report_dir: Path, charts: bool = True) -> dict:
    out = report_dir / agg["dataset"]["label"]
    out.mkdir(parents=True, exist_ok=True)
    sections = build_sections(agg)
    text = render_text(sections)
    (out / "ocr_evaluation_report.txt").write_text(text, encoding="utf-8")
    (out / "ocr_evaluation_report.json").write_text(json.dumps(agg, indent=1, ensure_ascii=False), encoding="utf-8")
    (out / "ocr_evaluation_report.md").write_text(render_markdown(sections, title_for(agg)), encoding="utf-8")
    write_confusion_csv(agg.get("confusion_pairs", []), out)
    write_per_document_csv(docs, out / "per_document.csv")
    chart_files, chart_note = (make_charts(agg, docs, out / "charts") if charts else ([], "charts disabled (--no-charts)"))
    (out / "ocr_evaluation_report.html").write_text(render_html(sections, title_for(agg), chart_files, chart_note),
                                                    encoding="utf-8")
    return {"folder": out, "text": text, "charts": chart_files, "chart_note": chart_note}


# ---------------------------------------------------------------- CSV


def write_confusion_csv(pairs_list: list, out: Path) -> None:
    pairs = from_list(pairs_list)
    errors = sum(pairs.values())
    with (out / "character_confusion.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["actual", "predicted", "kind", "count", "share_of_errors"])
        for (r, h), n in sorted(pairs.items(), key=lambda kv: (-kv[1], kv[0])):
            kind = "substitution" if r and h else ("deletion" if r else "insertion")
            w.writerow([show(r), show(h), kind, n, round(n / errors, 6) if errors else ""])
    m = confusion_matrix(pairs)
    with (out / "character_confusion_matrix.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["actual \\ predicted", *m["labels"]])
        for lab, row in zip(m["labels"], m["counts"]):
            w.writerow([lab, *row])


def _rate(e: dict | None):
    return None if not e or not e.get("ref_len") else round(e["edits"] / e["ref_len"], 6)


def write_per_document_csv(docs: list[dict], path: Path) -> None:
    cols = ["document_id", "source", "split", "doc_type", "condition", "family", "seed", "special", "skipped",
            "skip_reason", "pages", "failed_pages", "pages_without_truth", "char_edits", "char_ref", "cer",
            "word_edits", "word_ref", "wer", "exact_lines", "lines_scored", "det_tp", "det_fp", "det_fn",
            "critical_n", "critical_correct", "critical_incorrect", "critical_unflagged", "seconds_per_page"]
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for d in docs:
            ps = d.get("pages", [])
            tp = [p for p in ps if p.get("text")]
            s = lambda key, sub: sum(p["text"][key][sub] for p in tp)
            det = [p["detection"] for p in ps if p.get("detection")]
            crit = {"n": 0, "correct": 0, "incorrect": 0, "fn": 0}
            for p in ps:
                for name, c in ((p.get("fields") or {}).get("counts") or {}).items():
                    if p["fields"]["categories"][name] in ("identifier", "amount", "quantity", "date", "currency"):
                        crit["n"] += c["n"]
                        crit["correct"] += c["correct"]
                        crit["incorrect"] += c["incorrect"]
                        crit["fn"] += c["warn"]["fn"]
            ce, cr = s("chars_collapse", "edits"), s("chars_collapse", "ref_len")
            we, wr = s("order_words_raw", "edits"), s("order_words_raw", "ref_len")
            w.writerow({"document_id": d["document_id"], "source": d.get("source", "synthetic"), "split": d.get("split"),
                        "doc_type": d.get("doc_type"), "condition": d.get("condition"), "family": d.get("family"),
                        "seed": d.get("seed"), "special": d.get("special") or "", "skipped": bool(d.get("skipped")),
                        "skip_reason": d.get("skip_reason") or "", "pages": len(ps),
                        "failed_pages": sum(1 for p in ps if p["status"] == "failed"),
                        "pages_without_truth": sum(1 for p in ps if p.get("annotated") is False),
                        "char_edits": ce if tp else "", "char_ref": cr if tp else "",
                        "cer": _rate({"edits": ce, "ref_len": cr}) if tp else "",
                        "word_edits": we if tp else "", "word_ref": wr if tp else "",
                        "wer": _rate({"edits": we, "ref_len": wr}) if tp else "",
                        "exact_lines": sum(p["exact"] for p in tp) if tp else "",
                        "lines_scored": sum(p["scored_blocks"] for p in tp) if tp else "",
                        "det_tp": sum(x["tp"] for x in det) if det else "",
                        "det_fp": sum(x["pred"] - x["tp"] for x in det) if det else "",
                        "det_fn": sum(x["gt"] - x["tp"] for x in det) if det else "",
                        "critical_n": crit["n"] or "", "critical_correct": crit["correct"] if crit["n"] else "",
                        "critical_incorrect": crit["incorrect"] if crit["n"] else "",
                        "critical_unflagged": crit["fn"] if crit["n"] else "",
                        "seconds_per_page": "" if d.get("seconds_per_page") is None else round(d["seconds_per_page"], 4)})


# ---------------------------------------------------------------- charts (optional matplotlib)


def make_charts(agg: dict, docs: list[dict], folder: Path) -> tuple[list[Path], str]:
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        return [], "charts not generated: matplotlib is not installed (pip install matplotlib)"
    folder.mkdir(parents=True, exist_ok=True)
    files: list[Path] = []
    g = agg.get("groups") or {}
    rate = lambda x, *k: _dig(x["summary"], *k)

    def bar(groups: dict, title: str, fname: str, series: list[tuple[str, tuple]], ylabel: str):
        names = [k for k in groups if any(rate(groups[k], *path) is not None for _, path in series)]
        if not names:
            return
        fig, ax = plt.subplots(figsize=(max(6, 0.8 * len(names) + 2), 4))
        width = 0.8 / len(series)
        for i, (label, path) in enumerate(series):
            vals = [100 * (rate(groups[k], *path) or 0) for k in names]
            ax.bar([j + i * width for j in range(len(names))], vals, width, label=label)
        ax.set_xticks([j + width * (len(series) - 1) / 2 for j in range(len(names))], names, rotation=30, ha="right")
        ax.set_ylabel(ylabel)
        ax.set_title(title)
        if len(series) > 1:
            ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.32), ncol=len(series), frameon=False)
        ax.grid(axis="y", alpha=0.3)
        fig.tight_layout()
        fig.savefig(folder / fname, dpi=110)
        plt.close(fig)
        files.append(folder / fname)

    cer = ("text", "chars_collapse", "rate")
    wer = ("text", "order_words_raw", "rate")
    if g.get("doc_type"):
        bar(g["doc_type"], "CER by document type", "cer_by_doc_type.png", [("CER", cer)], "CER (%)")
        bar(g["doc_type"], "WER by document type", "wer_by_doc_type.png", [("WER (raw)", wer)], "WER (%)")
    if g.get("condition"):
        bar(g["condition"], "OCR performance by image condition", "quality.png",
            [("CER", cer), ("WER (raw)", wer), ("Detection F1", ("detection", "f1"))], "%")
    pts = [(k, _dig(v["summary"], "detection", "precision", "rate"), _dig(v["summary"], "detection", "recall", "rate"))
           for k, v in {**g.get("doc_type", {}), **g.get("condition", {})}.items()]
    pts = [p for p in pts if p[1] is not None and p[2] is not None]
    if pts:
        fig, ax = plt.subplots(figsize=(6, 5))
        for k, p, r in pts:
            ax.scatter(100 * r, 100 * p)
            ax.annotate(k, (100 * r, 100 * p), fontsize=7, xytext=(3, 3), textcoords="offset points")
        ax.set_xlabel("Detection recall (%)")
        ax.set_ylabel("Detection precision (%)")
        ax.set_title("Detection precision vs recall (document types and conditions)")
        ax.grid(alpha=0.3)
        fig.tight_layout()
        fig.savefig(folder / "detection_precision_recall.png", dpi=110)
        plt.close(fig)
        files.append(folder / "detection_precision_recall.png")
    m = confusion_matrix(from_list(agg.get("confusion_pairs", [])))
    if m["labels"]:
        fig, ax = plt.subplots(figsize=(7, 6))
        im = ax.imshow(m["counts"], cmap="Blues")
        labels = [{"␠": "sp", "∅": "none"}.get(x, x) for x in m["labels"]]  # chart fonts lack these symbols
        ax.set_xticks(range(len(labels)), labels)
        ax.set_yticks(range(len(labels)), labels)
        ax.set_xlabel("predicted")
        ax.set_ylabel("actual")
        ax.set_title("Character confusion (errors only)")
        for i, row in enumerate(m["counts"]):
            for j, v in enumerate(row):
                if v:
                    ax.text(j, i, v, ha="center", va="center", fontsize=6)
        fig.colorbar(im, ax=ax)
        fig.tight_layout()
        fig.savefig(folder / "character_confusion_heatmap.png", dpi=110)
        plt.close(fig)
        files.append(folder / "character_confusion_heatmap.png")
    times = [d["seconds_per_page"] for d in docs if not d.get("skipped") and not d.get("special")
             and d.get("seconds_per_page") is not None]
    if times:
        fig, ax = plt.subplots(figsize=(6, 4))
        ax.hist(times, bins=30)
        ax.set_xlabel("seconds per page (per-document mean)")
        ax.set_ylabel("documents")
        ax.set_title("Processing time distribution")
        fig.tight_layout()
        fig.savefig(folder / "processing_time.png", dpi=110)
        plt.close(fig)
        files.append(folder / "processing_time.png")
    return files, f"{len(files)} charts generated with matplotlib"


def _dig(d, *path):
    for k in path:
        if not isinstance(d, dict):
            return None
        d = d.get(k)
    return d


# ---------------------------------------------------------------- HTML

_CSS = """body{font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;max-width:1150px;margin:2rem auto;padding:0 1rem;
color:#1f2328;line-height:1.45}h1{font-size:1.6rem;border-bottom:2px solid #d0d7de;padding-bottom:.4rem}
h2{font-size:1.15rem;margin-top:2rem;border-bottom:1px solid #d0d7de;padding-bottom:.25rem}
table{border-collapse:collapse;margin:.6rem 0 1rem;font-size:.86rem}th,td{border:1px solid #d0d7de;padding:.25rem .55rem}
th{background:#f6f8fa;text-align:left}td.r{text-align:right;font-variant-numeric:tabular-nums}
.note{color:#57606a;font-size:.9rem;margin:.3rem 0}.banner{background:#fff8c5;border:1px solid #d4a72c;padding:.6rem .8rem;
border-radius:6px}img{max-width:100%;border:1px solid #d0d7de;border-radius:6px;margin:.5rem 0}
.charts{display:grid;grid-template-columns:repeat(auto-fit,minmax(420px,1fr));gap:1rem}code{background:#f6f8fa;padding:0 .2rem}"""


def render_html(sections: list[Section], title: str, chart_files: list[Path], chart_note: str) -> str:
    e = html.escape
    L = [f"<!DOCTYPE html><html lang='en'><head><meta charset='utf-8'><title>{e(title)}</title>"
         f"<style>{_CSS}</style></head><body><h1>{e(title)}</h1>"]
    for s in sections:
        L.append(f"<h2>{e(s.title)}</h2>")
        for i, n in enumerate(s.notes):
            cls = "banner" if s.title == "Dataset" and i == 0 else "note"
            L.append(f"<p class='{cls}'>{e(n)}</p>")
        if s.kv:
            L.append("<table><tr><th></th><th>Value</th><th>Detail</th></tr>")
            L += [f"<tr><td>{e(k)}</td><td class='r'>{e(v)}</td><td>{e(d)}</td></tr>" for k, v, d in s.kv]
            L.append("</table>")
        for tb in s.tables:
            al = (tb.align or "l" + "r" * (len(tb.headers) - 1)).ljust(len(tb.headers), "r")
            L.append("<table><tr>" + "".join(f"<th>{e(h)}</th>" for h in tb.headers) + "</tr>")
            for r in tb.rows:
                L.append("<tr>" + "".join(f"<td class='{'r' if al[i] == 'r' else ''}'>{e(str(c))}</td>"
                                          for i, c in enumerate(r)) + "</tr>")
            L.append("</table>")
    L.append(f"<h2>Charts</h2><p class='note'>{e(chart_note)}</p><div class='charts'>")
    for f in chart_files:
        data = base64.b64encode(f.read_bytes()).decode("ascii")
        L.append(f"<img alt='{e(f.stem.replace('_', ' '))}' src='data:image/png;base64,{data}'>")
    L.append("</div></body></html>")
    return "\n".join(L)
