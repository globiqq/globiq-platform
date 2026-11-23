"""Synthetic OCR evaluation in the handoff 0.1 format.

Documents are generated, rendered at 150 DPI (the renderer default in HANDOFF_SPEC.md), damaged, and packaged as
outgoing/<document_id>/request.json + pNNNN.png. Truth lives in truth/<document_id>.json, outside the folder the OCR
side reads. Split by layout family: 1-3 dev (tuning), 4-6 test (reported).
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import platform
import statistics
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

try:  # POSIX only; on Windows peak memory is not measured (reported as None)
    import resource
except ImportError:  # pragma: no cover - exercised on Windows
    resource = None

import numpy as np
import pypdfium2 as pdfium
from PIL import Image, ImageDraw, ImageFont

from ..config import Thresholds
from ..platform_paths import sans_font
from .degrade import CONDITIONS, EXPECTED_FLAG, degrade_page
from .fields import CRITICAL, field_refs_for_document
from .generator import generate_document
from .leakage import analyze as analyze_leakage
from .metrics import frac, score_page, summarize
from .report import write_markdown  # noqa: F401  (kept importable from here for existing callers)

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
    f = ImageFont.truetype(sans_font(), 15)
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


def score_response(resp: dict, req: dict, truth: dict,
                   field_refs: dict[int, list[dict]] | None = None) -> tuple[dict, list[dict]]:
    """Validator result and per-page scores for one response against the strings printed on its pages.

    `field_refs`: page_number -> critical-field references (fields.field_refs_for_document); None skips field scoring.
    """
    from ..vendor.ocr_handoff_validator import validate_response
    v = validate_response(resp, req)
    pages = []
    for p in resp["pages"]:
        t = truth["pages"][str(p["page_number"])]
        fr = None if field_refs is None else field_refs.get(p["page_number"], [])
        rec = score_page(p, t["items"], fields=fr) if t["items"] else {"status": p["status"], "flags": p["quality_flags"]}
        rec["expected_status"] = t["expected_status"]
        rec["status"] = p["status"]
        pages.append(rec)
    return v, pages


def _field_refs(root: Path, item: dict) -> tuple[dict | None, int]:
    """Field references for a regular document from the generator truth; specials are not field-scored."""
    if item.get("special"):
        return None, 0
    p = root / "_base" / f"{item['doc_type']}_f{item['family']}_s{item['seed']}.truth.json"
    if not p.exists():
        return None, 0
    return field_refs_for_document(json.loads(p.read_text(encoding="utf-8")))


def _peak_rss_mb() -> float | None:
    if resource is None:
        return None
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024  # Linux reports KiB


def _run_one(args) -> dict:
    root, item, th, previous = args
    from ..handoff import process_request
    req = json.loads((Path(root) / "outgoing" / item["document_id"] / "request.json").read_text())
    rdir = Path(root) / "incoming" / item["document_id"]
    if previous is not None:  # re-score a saved response; timing comes from the run that produced it
        resp = json.loads((rdir / "response.json").read_text())
        secs, rss = previous["seconds_per_page"] * max(1, len(resp["pages"])), previous.get("peak_rss_mb")
    else:
        # timed: process_request = request validation, PNG decoding, preprocessing, OCR, quality checks, response
        # validation, for all pages of the document. Not timed: PDF rendering and damage (build step), writing JSON.
        t0 = time.monotonic()
        resp = process_request(req, Path(root) / "outgoing", th=th)
        secs = time.monotonic() - t0
        rss = _peak_rss_mb()
        rdir.mkdir(parents=True, exist_ok=True)
        (rdir / "response.json").write_text(json.dumps(resp), encoding="utf-8")
    truth = json.loads((Path(root) / "truth" / f"{item['document_id']}.json").read_text())
    refs, unmapped = _field_refs(Path(root), item)
    v, pages = score_response(resp, req, truth, refs)
    return {**item, "valid": v["valid"], "warnings": [w["code"] for w in v["warnings"]], "pages": pages,
            "seconds_per_page": secs / max(1, len(resp["pages"])), "n_pages": len(resp["pages"]), "peak_rss_mb": rss,
            "fields_unmapped": unmapped}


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
    agg["by_condition"] = {c: _slim(summarize(pages([d for d in regular if d["condition"] == c])))
                           for c in CONDITIONS}
    agg["by_family"] = {f: _slim(summarize(pages([d for d in regular if d["family"] == f])))
                        for f in sorted({d["family"] for d in regular})}
    flags = ["rotated", "skewed", "blurry", "low_contrast", "cropped_edge", "occluded", "unreadable_region"]
    agg["flag_rates"], agg["flag_counts"] = {}, {}
    for c in CONDITIONS:
        ps = [p for d in regular if d["condition"] == c for p in d["pages"]]
        agg["flag_rates"][c] = {f: round(sum(f in p["flags"] for p in ps) / len(ps), 3) if ps else None for f in flags}
        agg["flag_counts"][c] = {"pages": len(ps), **{f: sum(f in p["flags"] for p in ps) for f in flags}}
    agg["expected_flag_detected"] = {c: agg["flag_rates"][c][f] for c, f in EXPECTED_FLAG.items()}
    agg["expected_flag_counts"] = {c: {"flag": f, **frac(agg["flag_counts"][c][f], agg["flag_counts"][c]["pages"])}
                                   for c, f in EXPECTED_FLAG.items()}
    agg["samples"] = {c: {"documents": sum(1 for d in regular if d["condition"] == c),
                          "pages": sum(len(d["pages"]) for d in regular if d["condition"] == c),
                          "text_pages": len(pages([d for d in regular if d["condition"] == c]))} for c in CONDITIONS}
    specials = [d for d in docs if d["special"]]
    agg["page_status"] = page_status(docs)
    agg["specials"] = {d["special"]: _slim(summarize(pages([x for x in specials if x["special"] == d["special"]])))
                       for d in specials if d["special"] != "page_statuses"}
    agg["fields_unmapped"] = sum(d.get("fields_unmapped", 0) for d in regular)
    agg["critical_field_errors"] = _critical_errors(regular)
    agg.update(_timing(regular, docs, rescore, workers))
    agg["leakage"] = analyze_leakage(root)
    agg["wall_seconds"] = round(time.time() - t0, 1)
    report.mkdir(parents=True, exist_ok=True)
    (report / f"ocr_eval_{split}{tag}.json").write_text(json.dumps(agg, indent=1), encoding="utf-8")
    (report / f"ocr_scores_{split}{tag}.json").write_text(json.dumps(docs), encoding="utf-8")
    return agg


def _slim(summary: dict) -> dict:
    """Per-field tables only in the overall summary; breakdowns keep the per-category field figures."""
    if "fields" in summary:
        summary["fields"] = {k: v for k, v in summary["fields"].items() if k != "by_field"}
    return summary


def page_status(docs: list[dict]) -> dict:
    """Expected vs returned page status over every page of every document (regular and seeded cases)."""
    regular = [d for d in docs if not d["special"]]
    specials = [d for d in docs if d["special"]]
    allp = [p for d in docs for p in d["pages"]]
    statuses = ["text_found", "no_text_found", "failed"]
    matrix = {e: {g: sum(1 for p in allp if p["expected_status"] == e and p["status"] == g) for g in statuses}
              for e in statuses}
    return {"pages": len(allp), "correct": sum(p["status"] == p["expected_status"] for p in allp),
            "pages_regular_documents": sum(len(d["pages"]) for d in regular),
            "pages_seeded_cases": sum(len(d["pages"]) for d in specials),
            "confusion": matrix,
            "per_class": {e: {"recall": frac(matrix[e][e], sum(matrix[e].values())),
                              "precision": frac(matrix[e][e], sum(matrix[x][e] for x in statuses))} for e in statuses},
            "cases": {f"{d['special']}/f{d['family']}/p{i}": (p["expected_status"], p["status"])
                      for d in specials if d["special"] == "page_statuses" for i, p in enumerate(d["pages"], 1)}}


def _critical_errors(regular: list[dict]) -> dict:
    """Every incorrect or missing critical value, with its document context; unflagged ones are listed first."""
    rows = []
    for d in regular:
        for n, p in enumerate(d["pages"], 1):
            for e in (p.get("fields") or {}).get("errors", []):
                if e["category"] in CRITICAL:
                    rows.append({"document_id": d["document_id"], "condition": d["condition"], "page": n, **e})
    incorrect = [r for r in rows if r["outcome"] == "incorrect"]
    unflagged = [r for r in incorrect if not r["flagged"]]
    return {"incorrect": len(incorrect), "incorrect_unflagged": len(unflagged),
            "incorrect_unflagged_not_whitespace_only": sum(1 for r in unflagged if not r["whitespace_only"]),
            "missing": sum(1 for r in rows if r["outcome"] == "missing"),
            "unflagged_by_condition": {c: sum(1 for r in unflagged if r["condition"] == c) for c in CONDITIONS},
            "unflagged_examples": _spread(unflagged, 40)}


def _spread(rows: list[dict], cap: int) -> list[dict]:
    """Examples spread over conditions and fields: per condition, one row per field first (non-space-only errors
    first), then the rest; conditions are taken in turn."""
    per: dict[str, list[dict]] = {}
    for c in CONDITIONS:
        rs = sorted((r for r in rows if r["condition"] == c), key=lambda r: (r["whitespace_only"], r["name"]))
        seen, first, rest = set(), [], []
        for r in rs:
            b = r["name"].split("#")[0]
            (rest if b in seen else first).append(r)
            seen.add(b)
        per[c] = first + rest
    out, k = [], 0
    while len(out) < cap and any(k < len(v) for v in per.values()):
        out += [v[k] for v in per.values() if k < len(v)]
        k += 1
    return out[:cap]


def _nearest_rank(sorted_vals: list[float], q: float) -> float:
    return sorted_vals[max(0, math.ceil(q * len(sorted_vals)) - 1)]


def _timing(regular: list[dict], docs: list[dict], rescore: bool, workers: int) -> dict:
    sp = sorted(d["seconds_per_page"] for d in regular)
    rss = [d["peak_rss_mb"] for d in docs if d.get("peak_rss_mb") is not None]
    out = {"seconds_per_page": {"median": round(statistics.median(sp), 2), "p95": round(_nearest_rank(sp, 0.95), 2)}
           if sp else None,
           "peak_rss_mb": round(max(rss), 1) if rss else None}
    pages = sum(d.get("n_pages", len(d["pages"])) for d in regular)
    total = sum(d["seconds_per_page"] * d.get("n_pages", len(d["pages"])) for d in regular)
    out["timing"] = {
        "unit": "document: mean seconds per page of one document (its process_request time / its page count)",
        "timed_section": "process_request: request validation, PNG decoding, preprocessing, OCR, quality checks, "
                         "response validation. Not timed: PDF rendering and damage (build step), writing JSON.",
        "per_page_latency_measured": False,
        "documents": len(sp), "pages": pages,
        "median": round(statistics.median(sp), 3) if sp else None,
        "p95_nearest_rank": round(_nearest_rank(sp, 0.95), 3) if sp else None,
        "max": round(sp[-1], 3) if sp else None,
        "pages_weighted_mean": round(total / pages, 3) if pages else None,
        "workers": workers, "omp_thread_limit": os.environ.get("OMP_THREAD_LIMIT"),
        "source": "saved run (rescore: timings copied from the run that produced the responses)" if rescore else "this run",
        "hardware": None if rescore else {"platform": platform.platform(), "processor": platform.processor() or None,
                                          "cpu_count": os.cpu_count(), "python": platform.python_version()},
    }
    return out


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
