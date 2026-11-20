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
SPLIT = {1: "dev", 2: "dev", 3: "dev", 4: "test", 5: "test"}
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
        t = copy.deepcopy(truth)
        t["fields"] = fields
    t["condition"] = condition
    tpath = out_dir / f"{sid}.truth.json"
    tpath.write_text(json.dumps(t), encoding="utf-8")
    return {"id": sid, "file": path.name, "truth": tpath.name, "condition": condition,
            "doc_type": truth["doc_type"], "family": truth["family"], "split": SPLIT[truth["family"]],
            "special": truth.get("special")}


def build(out: Path) -> list[dict]:
    out.mkdir(parents=True, exist_ok=True)
    base = out / "_base"
    manifest = []
    for dt in TYPES:
        for fam in FAMILIES:
            for seed in SEEDS:
                pdf = generate_document(dt, fam, seed, base)
                truth = json.loads((base / f"{pdf.stem}.truth.json").read_text())
                for cond in CONDITIONS + ["pdf_text"]:
                    manifest.append(_sample(pdf, truth, cond, out, seed))
    for fam in FAMILIES:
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
