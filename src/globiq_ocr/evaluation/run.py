"""Dataset build, evaluation run and report (spec section 11).

Split by layout family: families 1-3 = dev (tuning), 4-5 = test (reported once).
"""
from __future__ import annotations

import copy
import json
import os
import resource
import shutil
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pypdfium2 as pdfium
from PIL import Image
from pypdf import PdfReader, PdfWriter

from ..config import Limits, Thresholds
from .degrade import CONDITIONS, degrade
from .generator import generate_document
from .metrics import aggregate, score_document

TYPES = ["commercial_invoice", "packing_list", "bill_of_lading", "purchase_order"]
FAMILIES = [1, 2, 3, 4, 5]
SEEDS = [1, 2, 3]
SPLIT = {1: "dev", 2: "dev", 3: "dev", 4: "test", 5: "test", 6: "fresh"}
SPECIALS = [("commercial_invoice", "long_table"), ("commercial_invoice", "lookalike_codes"),
            ("packing_list", "between_labels"), ("purchase_order", "blank_value"),
            ("commercial_invoice", "injection_text")]


def _render(pdf: Path) -> list[np.ndarray]:
    doc = pdfium.PdfDocument(str(pdf))
    pages = [np.array(doc[i].render(scale=300 / 72).to_pil().convert("RGB")) for i in range(len(doc))]
    doc.close()
    return pages


def _save_images(imgs: list[np.ndarray], dpi: int, out: Path, jpeg: bool) -> Path:
    if len(imgs) == 1:
        path = out.with_suffix(".jpg" if jpeg else ".png")
        im = Image.fromarray(imgs[0])
        im.save(path, quality=90, dpi=(dpi, dpi)) if jpeg else im.save(path, dpi=(dpi, dpi))
        return path
    path = out.with_suffix(".pdf")
    ims = [Image.fromarray(a) for a in imgs]
    ims[0].save(path, save_all=True, append_images=ims[1:], resolution=dpi)
    return path


def _sample(base_pdf: Path, truth: dict, condition: str, out_dir: Path, seed: int) -> dict:
    sid = f"{truth['doc_id']}__{condition}"
    if condition == "pdf_text":
        path = out_dir / f"{sid}.pdf"
        shutil.copy(base_pdf, path)
        t = copy.deepcopy(truth)
    elif condition == "mixed_pdf":
        pages = _render(base_pdf)
        scan = out_dir / f"{sid}_p2.pdf"
        Image.fromarray(pages[1]).save(scan, resolution=300)
        w = PdfWriter()
        w.add_page(PdfReader(base_pdf).pages[0])
        for p in PdfReader(scan).pages:
            w.add_page(p)
        path = out_dir / f"{sid}.pdf"
        with open(path, "wb") as fh:
            w.write(fh)
        scan.unlink()
        t = copy.deepcopy(truth)
    else:
        pages = _render(base_pdf)
        fields = copy.deepcopy(truth["fields"])
        out_imgs, dpi = [], 300
        for i, img in enumerate(pages):
            img2, fields, dpi = degrade(img, condition, seed * 100 + i, fields, 300, page=i)
            out_imgs.append(img2)
        path = _save_images(out_imgs, dpi, out_dir / sid, jpeg=condition == "noise_jpeg")
        if path.suffix == ".pdf" and dpi != 300:
            # a PDF page keeps its physical size, so the pipeline renders it back at 300 DPI
            k = 300 / dpi
            for f in fields.values():
                if f.get("box_px"):
                    f["box_px"] = [round(v * k, 1) for v in f["box_px"]]
        t = copy.deepcopy(truth)
        t["fields"] = fields
    t["condition"] = condition
    tpath = out_dir / f"{sid}.truth.json"
    tpath.write_text(json.dumps(t), encoding="utf-8")
    return {"id": sid, "file": path.name, "truth": tpath.name, "condition": condition,
            "doc_type": truth["doc_type"], "family": truth["family"], "split": SPLIT[truth["family"]],
            "special": truth.get("special")}


def build(out: Path, families: list[int] | None = None) -> list[dict]:
    out.mkdir(parents=True, exist_ok=True)
    base = out / "_base"
    manifest = []
    fams = families or FAMILIES
    for dt in TYPES:
        for fam in fams:
            for seed in SEEDS:
                pdf = generate_document(dt, fam, seed, base)
                truth = json.loads((base / f"{pdf.stem}.truth.json").read_text())
                for cond in CONDITIONS + ["pdf_text"]:
                    manifest.append(_sample(pdf, truth, cond, out, seed))
    for fam in fams:
        for dt, sp in SPECIALS:
            pdf = generate_document(dt, fam, 1, base, special=sp)
            truth = json.loads((base / f"{pdf.stem}.truth.json").read_text())
            manifest.append(_sample(pdf, truth, "clean", out, 1))
            if sp == "long_table":
                manifest.append(_sample(pdf, truth, "mixed_pdf", out, 1))
    (out / "manifest.json").write_text(json.dumps(manifest, indent=1), encoding="utf-8")
    return manifest


def _run_one(args) -> dict:
    data_dir, item, raw_dir, th, psm = args
    from ..engines import TesseractEngine
    from ..pipeline import process_file
    res = process_file(Path(data_dir) / item["file"], th=th, engine=TesseractEngine(psm=psm))
    js = json.loads(res.model_dump_json())
    (Path(raw_dir) / f"{item['id']}.json").write_text(json.dumps(js), encoding="utf-8")
    truth = json.loads((Path(data_dir) / item["truth"]).read_text())
    s = score_document(js, truth, item["condition"])
    s["special"] = item.get("special")
    s["peak_rss_mb"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024
    return s


def evaluate(data: Path, split: str, report: Path, th: Thresholds, psm: int, limit: int | None,
             workers: int = 2, tag: str = "") -> dict:
    manifest = json.loads((data / "manifest.json").read_text())
    items = [m for m in manifest if split == "all" or m["split"] == split]
    if limit:
        items = items[:limit]
    raw = report / "raw" / f"{split}{tag}"
    raw.mkdir(parents=True, exist_ok=True)
    os.environ.setdefault("OMP_THREAD_LIMIT", "1")
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=workers) as ex:
        scores = list(ex.map(_run_one, [(str(data), m, str(raw), th, psm) for m in items]))
    agg = aggregate([s for s in scores if not s.get("special")])
    agg["specials"] = {s["doc_id"] + "|" + s["condition"]: {
        k: v["outcome"] for k, v in s["fields"].items() if v["outcome"] not in ("correct", "correct_state")}
        for s in scores if s.get("special")}
    agg["wall_seconds"] = round(time.time() - t0, 1)
    agg["peak_rss_mb"] = round(max(s["peak_rss_mb"] for s in scores), 1)
    agg["config"] = {"split": split, "accept_word_conf": th.accept_word_conf, "lookalike_conf": th.lookalike_conf,
                     "psm": psm, "n_items": len(items)}
    report.mkdir(parents=True, exist_ok=True)
    (report / f"eval_{split}{tag}.json").write_text(json.dumps(agg, indent=1), encoding="utf-8")
    (report / f"scores_{split}{tag}.json").write_text(json.dumps(scores), encoding="utf-8")
    return agg


def run_cli(args) -> int:
    if args.build:
        m = build(args.build)
        print(f"built {len(m)} samples in {args.build}")
        return 0
    th = Thresholds(accept_word_conf=args.accept_conf if args.accept_conf is not None else Thresholds().accept_word_conf)
    agg = evaluate(args.data, args.split, args.report, th, args.psm or 11, args.limit)
    o = agg["overall"]
    print(json.dumps({k: o[k] for k in ("field_accuracy", "precision", "recall", "silent_error_rate",
                                         "state_accuracy", "abstention_rate")}, indent=1))
    return 0


def _pct(v) -> str:
    return "—" if v is None else f"{100 * v:.1f}%"


def write_markdown(agg: dict, sweep_rows: list[dict] | None, path: Path, title: str) -> None:
    o = agg["overall"]
    L = [f"# {title}", "",
         "**Data:** synthetic documents generated for this evaluation (truth exact by construction, not manually "
         "verified real-world truth). Results describe behaviour under controlled damage, not performance on real "
         "scans.", "",
         f"Documents: {agg['n_documents']} · pages: {agg['n_pages']} · fields scored: {o['n_fields']} "
         f"(readable values: {o['n_readable']}) · engine: Tesseract 5.3.4 `eng` (fast model), psm "
         f"{agg['config']['psm']}, acceptance threshold {agg['config']['accept_word_conf']}", "",
         "## Overall", "",
         "| Metric | Value |", "|---|---|",
         f"| Field accuracy (raw text exact) | {_pct(o['field_accuracy'])} |",
         f"| Precision of extracted values | {_pct(o['precision'])} |",
         f"| Recall | {_pct(o['recall'])} |", f"| F1 | {_pct(o['f1'])} |",
         f"| **Silent errors** (wrong value reported as extracted) | {o['silent_errors']} of {o['n_extracted']} "
         f"({_pct(o['silent_error_rate'])}) |",
         f"| Field-state accuracy | {_pct(o['state_accuracy'])} |",
         f"| Abstention (readable value held back as ambiguous/unreadable) | {_pct(o['abstention_rate'])} "
         f"(justified {o['abstain_justified']}, unnecessary {o['abstain_unnecessary']}) |",
         f"| Missed readable values | {o['missed']} |",
         f"| Evidence box IoU ≥ 0.5 (correct values) | {_pct(o['evidence_iou50'])} |",
         f"| Page CER / WER (reading order) | {_pct(agg['cer'])} / {_pct(agg['wer'])} |",
         f"| Table item rows (truth / predicted) | {agg['table_rows']['truth']} / {agg['table_rows']['pred']} |"]
    if agg.get("seconds_per_page"):
        L.append(f"| Seconds per page (median / p95), 2 CPU cores | {agg['seconds_per_page']['median']} / "
                 f"{agg['seconds_per_page']['p95']} |")
    L.append(f"| Peak memory per worker | {agg.get('peak_rss_mb')} MB |")
    L += ["", "## By condition", "", "| Condition | Field acc. | Silent errors | State acc. | Abstention | CER |",
          "|---|---|---|---|---|---|"]
    for c, v in agg["by_condition"].items():
        L.append(f"| {c} | {_pct(v['field_accuracy'])} | {v['silent_errors']} / {v['n_extracted']} | "
                 f"{_pct(v['state_accuracy'])} | {_pct(v['abstention_rate'])} | {_pct(agg['cer_by_condition'][c]['cer'])} |")
    L += ["", "## By document type", "", "| Type | Field acc. | Silent errors | State acc. | Abstention |",
          "|---|---|---|---|---|"]
    for c, v in agg["by_doc_type"].items():
        L.append(f"| {c} | {_pct(v['field_accuracy'])} | {v['silent_errors']} / {v['n_extracted']} | "
                 f"{_pct(v['state_accuracy'])} | {_pct(v['abstention_rate'])} |")
    L += ["", "## By field", "", "| Field | Scored | Field acc. | Precision | Recall | Silent errors | State acc. |",
          "|---|---|---|---|---|---|---|"]
    for c, v in agg["by_field"].items():
        L.append(f"| {c} | {v['n_fields']} | {_pct(v['field_accuracy'])} | {_pct(v['precision'])} | "
                 f"{_pct(v['recall'])} | {v['silent_errors']} | {_pct(v['state_accuracy'])} |")
    states = list(agg["state_confusion"])
    L += ["", "## Field-state confusion (rows: truth, columns: reported)", "",
          "| truth \\ reported | " + " | ".join(states) + " |", "|---" * (len(states) + 1) + "|"]
    for t in states:
        if sum(agg["state_confusion"][t].values()):
            L.append(f"| {t} | " + " | ".join(str(agg["state_confusion"][t][p]) for p in states) + " |")
    L += ["", "Truth `extracted` includes values deliberately damaged (stamp, crop) whose acceptable states are "
          "`unreadable`/`ambiguous`; state accuracy counts those as correct.", "",
          "## What the engine score meant", "", "| Score band | Values | Value correct |", "|---|---|---|"]
    for b, v in agg["score_bands"].items():
        L.append(f"| {b} | {v['n']} | {_pct(v['value_correct'])} |")
    if sweep_rows:
        L += ["", "## Threshold trade-off (replayed)", "", "| Threshold | Extracted | Silent errors | Silent-error rate "
              "| Held back | Recall |", "|---|---|---|---|---|---|"]
        for r in sweep_rows:
            L.append(f"| {r['threshold']} | {r['extracted']} | {r['silent_errors']} | {_pct(r['silent_error_rate'])} | "
                     f"{r['abstained']} | {_pct(r['recall'])} |")
    if agg.get("specials"):
        L += ["", "## Seeded special cases (non-correct outcomes only)", ""]
        for k, v in agg["specials"].items():
            L.append(f"- `{k}`: " + (", ".join(f"{f}={o}" for f, o in v.items()) if v else "all correct"))
    path.write_text("\n".join(L) + "\n", encoding="utf-8")
