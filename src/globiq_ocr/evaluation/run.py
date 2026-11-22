"""Synthetic OCR evaluation in the handoff 0.1 format.

Documents are generated, rendered at 150 DPI (the renderer default in HANDOFF_SPEC.md), damaged, and packaged as
outgoing/<document_id>/request.json + pNNNN.png. Truth lives in truth/<document_id>.json, outside the folder the OCR
side reads. Split by layout family: 1-3 dev (tuning), 4-6 test (reported).
"""
from __future__ import annotations

import hashlib
import json
import os
import resource
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pypdfium2 as pdfium
from PIL import Image, ImageDraw, ImageFont

from ..config import Thresholds
from .degrade import CONDITIONS, EXPECTED_FLAG, degrade_page
from .generator import generate_document
from .metrics import score_page, summarize

TYPES = ["commercial_invoice", "packing_list", "bill_of_lading", "purchase_order"]
FAMILIES = [1, 2, 3, 4, 5, 6]
SEEDS = [1, 2, 3]
SPLIT = {1: "dev", 2: "dev", 3: "dev", 4: "test", 5: "test", 6: "test"}
DPI = 150
GEN_SPECIALS = [("commercial_invoice", "lookalike_codes"), ("commercial_invoice", "injection_text"),
                ("commercial_invoice", "long_table")]


def _doc_id(*parts) -> str:
    return "d_" + hashlib.sha256("|".join(map(str, parts)).encode()).hexdigest()[:12]


def _render(pdf: Path) -> list[np.ndarray]:
    doc = pdfium.PdfDocument(str(pdf))
    pages = [np.array(doc[i].render(scale=DPI / 72).to_pil().convert("RGB")) for i in range(len(doc))]
    doc.close()
    return pages


def _scaled_items(truth: dict, page: int) -> list[dict]:
    k = DPI / 300
    return [{"text": it["text"], "box_px": [round(v * k, 1) for v in it["box_px"]]}
            for it in (truth["items"][page] if page < len(truth["items"]) else [])]


def _faint_page(seed: int) -> tuple[np.ndarray, list[dict]]:
    img = Image.new("RGB", (1241, 1754), (243, 243, 243))
    d = ImageDraw.Draw(img)
    f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 15)
    lines = [(60, 120, "Authorized signature"), (60, 230, "Thank you for your business"),
             (640, 230, f"Account: {2211884582 + seed}"), (60, 1640, f"Receipt R-{7800 + seed}"), (1000, 1660, "Page 2 / 2")]
    items = []
    for x, y, t in lines:
        d.text((x, y), t, fill=(115, 115, 115), font=f)
        l, tp, r, b = d.textbbox((x, y), t, font=f)
        items.append({"text": t, "box_px": [float(l), float(tp), float(r), float(b)]})
    return np.array(img), items


def _write(out: Path, truth_dir: Path, doc_id: str, pages: list[tuple[int, np.ndarray | bytes, int]], meta: dict,
           page_truth: dict) -> dict:
    d = out / doc_id
    d.mkdir(parents=True, exist_ok=True)
    req = {"schema_version": "ocr_request/0.1", "document_id": doc_id, "pages": []}
    for n, img, dpi in pages:
        rel = f"{doc_id}/p{n:04d}.png"
        if isinstance(img, bytes):
            (out / rel).write_bytes(img)
            w, h = 1241, 1754
        else:
            Image.fromarray(img).save(out / rel)
            h, w = img.shape[:2]
        req["pages"].append({"page_number": n, "image_file": rel,
                             "image": {"format": "png", "width": w, "height": h, "dpi": dpi},
                             "rotation_applied_deg": 0})
    (d / "request.json").write_text(json.dumps(req, indent=1), encoding="utf-8")
    (truth_dir / f"{doc_id}.json").write_text(json.dumps({**meta, "document_id": doc_id, "pages": page_truth}),
                                              encoding="utf-8")
    return {"document_id": doc_id, **meta}


def build(root: Path, families: list[int] | None = None) -> list[dict]:
    out, truth_dir, base = root / "outgoing", root / "truth", root / "_base"
    for p in (out, truth_dir, base):
        p.mkdir(parents=True, exist_ok=True)
    manifest = []
    for fam in families or FAMILIES:
        split = SPLIT[fam]
        for dt in TYPES:
            for seed in SEEDS:
                pdf = generate_document(dt, fam, seed, base)
                truth = json.loads((base / f"{pdf.stem}.truth.json").read_text())
                rendered = _render(pdf)
                for cond in CONDITIONS:
                    doc_id = _doc_id(dt, fam, seed, cond)
                    pages, ptruth = [], {}
                    for i, img in enumerate(rendered):
                        img2, items, dpi = degrade_page(img, cond, seed * 100 + i, _scaled_items(truth, i), DPI)
                        pages.append((i + 1, img2, dpi))
                        ptruth[i + 1] = {"items": items, "expected_status": "text_found"}
                    manifest.append(_write(out, truth_dir, doc_id, pages, {"doc_type": dt, "family": fam, "seed": seed,
                                           "condition": cond, "special": None, "split": split}, ptruth))
        # seeded cases (clean rendering)
        for dt, sp in GEN_SPECIALS:
            pdf = generate_document(dt, fam, 1, base, special=sp)
            truth = json.loads((base / f"{pdf.stem}.truth.json").read_text())
            rendered = _render(pdf)
            if sp == "long_table":  # only page 2 is sent: page numbers start above 1
                pages = [(2, rendered[1], DPI)]
                ptruth = {2: {"items": _scaled_items(truth, 1), "expected_status": "text_found"}}
                sp = "skipped_page_1"
            else:
                pages = [(i + 1, im, DPI) for i, im in enumerate(rendered)]
                ptruth = {i + 1: {"items": _scaled_items(truth, i), "expected_status": "text_found"}
                          for i in range(len(rendered))}
            manifest.append(_write(out, truth_dir, _doc_id(dt, fam, sp), pages, {"doc_type": dt, "family": fam, "seed": 1,
                                   "condition": "clean", "special": sp, "split": split}, ptruth))
        pdf = generate_document("packing_list", fam, 9, base)
        first = _render(pdf)[0]
        truth = json.loads((base / f"{pdf.stem}.truth.json").read_text())
        blank = np.full_like(first, 255)
        faint, faint_items = _faint_page(fam)
        corrupt = b"\x89PNG\r\n\x1a\n" + b"\x00" * 64
        manifest.append(_write(out, truth_dir, _doc_id("status", fam), [(1, first, DPI), (2, blank, DPI), (3, faint, DPI),
                                                                          (4, corrupt, DPI)],
                               {"doc_type": "packing_list", "family": fam, "seed": 9, "condition": "clean",
                                "special": "page_statuses", "split": split},
                               {1: {"items": _scaled_items(truth, 0), "expected_status": "text_found"},
                                2: {"items": [], "expected_status": "no_text_found"},
                                3: {"items": faint_items, "expected_status": "text_found"},
                                4: {"items": [], "expected_status": "failed"}}))
    (root / "manifest.json").write_text(json.dumps(manifest, indent=1), encoding="utf-8")
    return manifest


def score_response(resp: dict, req: dict, truth: dict) -> tuple[dict, list[dict]]:
    """Validator result and per-page scores for one response against the strings printed on its pages."""
    from ..vendor.ocr_handoff_validator import validate_response
    v = validate_response(resp, req)
    pages = []
    for p in resp["pages"]:
        t = truth["pages"][str(p["page_number"])]
        rec = score_page(p, t["items"]) if t["items"] else {"status": p["status"], "flags": p["quality_flags"]}
        rec["expected_status"] = t["expected_status"]
        rec["status"] = p["status"]
        pages.append(rec)
    return v, pages


def _run_one(args) -> dict:
    root, item, th, previous = args
    from ..handoff import process_request
    req = json.loads((Path(root) / "outgoing" / item["document_id"] / "request.json").read_text())
    rdir = Path(root) / "incoming" / item["document_id"]
    if previous is not None:  # re-score a saved response; timing comes from the run that produced it
        resp = json.loads((rdir / "response.json").read_text())
        secs, rss = previous["seconds_per_page"] * max(1, len(resp["pages"])), previous["peak_rss_mb"]
    else:
        t0 = time.monotonic()
        resp = process_request(req, Path(root) / "outgoing", th=th)
        secs = time.monotonic() - t0
        rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024
        rdir.mkdir(parents=True, exist_ok=True)
        (rdir / "response.json").write_text(json.dumps(resp), encoding="utf-8")
    truth = json.loads((Path(root) / "truth" / f"{item['document_id']}.json").read_text())
    v, pages = score_response(resp, req, truth)
    return {**item, "valid": v["valid"], "warnings": [w["code"] for w in v["warnings"]], "pages": pages,
            "seconds_per_page": secs / max(1, len(resp["pages"])), "peak_rss_mb": rss}


def evaluate(root: Path, split: str, report: Path, th: Thresholds = Thresholds(), limit: int | None = None,
             workers: int = 2, tag: str = "", rescore: bool = False) -> dict:
    """Run OCR on the split and score it. With `rescore`, reuse the saved responses and timings of the last run."""
    manifest = json.loads((root / "manifest.json").read_text())
    items = [m for m in manifest if split == "all" or m["split"] == split][:limit]
    prev: dict = {}
    if rescore:
        prev = {d["document_id"]: d for d in json.loads((report / f"ocr_scores_{split}{tag}.json").read_text())}
    os.environ.setdefault("OMP_THREAD_LIMIT", "1")
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=workers) as ex:
        docs = list(ex.map(_run_one, [(str(root), m, th, prev.get(m["document_id"]) if rescore else None)
                                       for m in items]))
    regular = [d for d in docs if not d["special"]]
    pages = lambda ds: [p for d in ds for p in d["pages"] if p.get("ref_chars")]
    agg = {"config": {"split": split, "accept_word_conf": th.accept_word_conf, "dpi": DPI, "documents": len(docs)},
           "all_responses_valid": all(d["valid"] for d in docs),
           "validator_warnings": sorted({w for d in docs for w in d["warnings"]}),
           "overall": summarize(pages(regular))}
    agg["by_condition"] = {c: summarize(pages([d for d in regular if d["condition"] == c]))
                           for c in CONDITIONS}
    agg["by_family"] = {f: summarize(pages([d for d in regular if d["family"] == f]))
                        for f in sorted({d["family"] for d in regular})}
    flags = ["rotated", "skewed", "blurry", "low_contrast", "cropped_edge", "occluded", "unreadable_region"]
    agg["flag_rates"] = {}
    for c in CONDITIONS:
        ps = [p for d in regular if d["condition"] == c for p in d["pages"]]
        agg["flag_rates"][c] = {f: round(sum(f in p["flags"] for p in ps) / len(ps), 3) if ps else None for f in flags}
    agg["expected_flag_detected"] = {c: agg["flag_rates"][c][f] for c, f in EXPECTED_FLAG.items()}
    specials = [d for d in docs if d["special"]]
    agg["page_status"] = {"pages": sum(len(d["pages"]) for d in docs),
                          "correct": sum(p["status"] == p["expected_status"] for d in docs for p in d["pages"]),
                          "cases": {f"{d['special']}/f{d['family']}/p{i}": (p["expected_status"], p["status"])
                                    for d in specials if d["special"] == "page_statuses" for i, p in enumerate(d["pages"], 1)}}
    agg["specials"] = {d["special"]: summarize(pages([x for x in specials if x["special"] == d["special"]]))
                       for d in specials if d["special"] != "page_statuses"}
    sp = sorted(d["seconds_per_page"] for d in regular)
    agg["seconds_per_page"] = {"median": round(sp[len(sp) // 2], 2), "p95": round(sp[int(0.95 * (len(sp) - 1))], 2)} if sp else None
    agg["peak_rss_mb"] = round(max(d["peak_rss_mb"] for d in docs), 1)
    agg["wall_seconds"] = round(time.time() - t0, 1)
    report.mkdir(parents=True, exist_ok=True)
    (report / f"ocr_eval_{split}{tag}.json").write_text(json.dumps(agg, indent=1), encoding="utf-8")
    (report / f"ocr_scores_{split}{tag}.json").write_text(json.dumps(docs), encoding="utf-8")
    return agg


def _pct(v) -> str:
    return "—" if v is None else f"{100 * v:.1f}%"


def write_markdown(agg: dict, path: Path, title: str) -> None:
    o = agg["overall"]
    lc = o.get("low_conf", {})
    L = [f"# {title}", "",
         "Synthetic documents generated for this evaluation, rendered at 150 DPI and packaged as handoff 0.1 requests. "
         "Truth is exact by construction, not manually verified real-world truth.", "",
         f"Documents: {agg['config']['documents']} · text pages scored: {o['pages']} · all responses VALID with the "
         f"project validator: **{agg['all_responses_valid']}** · validator warnings: {', '.join(agg['validator_warnings']) or 'none'}", "",
         "## Overall", "", "| Metric | Value |", "|---|---|",
         f"| Character error rate, line by line (order-independent) | {_pct(o['line_cer'])} |",
         f"| Character / word error rate of the page in reading order | {_pct(o['order_cer'])} / {_pct(o['order_wer'])} |",
         f"| Printed strings covered by a returned line | {_pct(o['text_coverage'])} |",
         f"| Lines read exactly right | {_pct(o['block_exact'])} |",
         f"| Line boxes overlapping the true position (IoU ≥ 0.5) | {_pct(o['box_iou50'])} |",
         f"| Lines with no printed text under them | {o['spurious_blocks']} |",
         f"| Lines flagged `low_confidence` | {_pct(lc.get('share_flagged'))} |",
         f"| Wrong lines that carry the flag (errors caught) | {_pct(lc.get('errors_caught'))} ({lc.get('flagged_wrong')} of "
         f"{(lc.get('flagged_wrong') or 0) + (lc.get('wrong_unflagged') or 0)}) |",
         f"| Flagged lines that are actually wrong (flag precision) | {_pct(lc.get('flag_precision'))} |",
         f"| Page status correct (all pages incl. seeded cases) | {agg['page_status']['correct']} of {agg['page_status']['pages']} |",
         f"| Seconds per page, median / p95 (2 CPU cores) | {agg['seconds_per_page']['median']} / {agg['seconds_per_page']['p95']} |",
         f"| Peak memory per worker | {agg['peak_rss_mb']} MB |", "",
         "## By condition", "", "| Condition | Line CER | Order CER | Coverage | Exact lines | Errors caught by flag | Expected page flag set |",
         "|---|---|---|---|---|---|---|"]
    for c, v in agg["by_condition"].items():
        exp = agg["expected_flag_detected"].get(c)
        L.append(f"| {c} | {_pct(v['line_cer'])} | {_pct(v['order_cer'])} | {_pct(v['text_coverage'])} | "
                 f"{_pct(v['block_exact'])} | {_pct((v.get('low_conf') or {}).get('errors_caught'))} | "
                 f"{'—' if exp is None else _pct(exp)} |")
    flags = list(next(iter(agg["flag_rates"].values())))
    L += ["", "## Page flag rates (share of pages carrying each flag)", "",
          "| Condition | " + " | ".join(flags) + " |", "|---" * (len(flags) + 1) + "|"]
    for c, v in agg["flag_rates"].items():
        L.append(f"| {c} | " + " | ".join(_pct(v[f]) for f in flags) + " |")
    L += ["", "## By layout family", "", "| Family | Line CER | Coverage | Exact lines |", "|---|---|---|---|"]
    for f, v in agg["by_family"].items():
        L.append(f"| {f} | {_pct(v['line_cer'])} | {_pct(v['text_coverage'])} | {_pct(v['block_exact'])} |")
    L += ["", "## What the line confidence meant", "", "| Confidence | Lines | Read exactly right |", "|---|---|---|"]
    for k, v in o["confidence_bands"].items():
        L.append(f"| {k} | {v['blocks']} | {_pct(v['exact'])} |")
    L += ["", "## Seeded cases", ""]
    for k, (exp, got) in agg["page_status"]["cases"].items():
        L.append(f"- `{k}`: expected `{exp}`, got `{got}`")
    for k, v in agg["specials"].items():
        L.append(f"- `{k}`: line CER {_pct(v['line_cer'])}, coverage {_pct(v['text_coverage'])}, exact lines {_pct(v['block_exact'])}")
    stamp = agg["by_condition"].get("stamp", {})
    L.append(f"- strings under a stamp whose line carries the `occluded` flag: {_pct(stamp.get('occluded_items_flagged'))}")
    path.write_text("\n".join(L) + "\n", encoding="utf-8")


def run_cli(args) -> int:
    if args.build:
        print(f"built {len(build(args.build))} documents in {args.build}")
        return 0
    th = Thresholds(accept_word_conf=args.accept_conf) if args.accept_conf is not None else Thresholds()
    agg = evaluate(args.data, args.split, args.report, th, args.limit, rescore=args.rescore)
    write_markdown(agg, args.report / f"ocr_eval_{args.split}.md", f"OCR evaluation — {args.split} split")
    o = agg["overall"]
    print(json.dumps({k: o[k] for k in ("line_cer", "order_cer", "text_coverage", "block_exact", "box_iou50")}, indent=1))
    return 0
