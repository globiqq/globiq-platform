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
import sys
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
from .intervals import bootstrap
from .metrics import frac, score_page, summarize
from .report import write_markdown  # noqa: F401  (kept importable from here for existing callers)

TYPES = ["commercial_invoice", "packing_list", "bill_of_lading", "purchase_order"]
FAMILIES = [1, 2, 3, 4, 5, 6]
SEEDS = [1, 2, 3]
SPLIT = {1: "dev", 2: "dev", 3: "dev", 4: "test", 5: "test", 6: "test"}
# CLI split names -> manifest split. "validation" is the development split (families 1-3), the only one used for tuning.
SPLIT_ALIASES = {"validation": "dev", "dev": "dev", "test": "test", "holdout": "holdout", "all": "all"}
SPLIT_LABEL = {"dev": "validation", "test": "test", "holdout": "holdout", "all": "all-splits"}
# Held-out split (v0.8): test-split layout families with seeds no earlier run used. Built into its own folder, scored
# once, never used to choose anything. Same generator vocabulary, so it is not independent of dev/test in content.
HOLDOUT_FAMILIES = [4, 5, 6]
HOLDOUT_SEEDS = [11, 12, 13]
# v0.9: a second held-out set, built after the v0.8 held-out split had informed v0.9's priorities.
HOLDOUT2_SEEDS = [21, 22, 23]


def parse_seeds(text: str) -> list[int]:
    return [int(x) for x in text.split(",") if x.strip()]
SOURCES = ("synthetic", "real")
SMALL_RUN = 8  # documents; up to this many are scored in-process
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


def build(root: Path, families: list[int] | None = None, seeds: list[int] | None = None, split: str | None = None,
          specials: bool = True) -> list[dict]:
    out, truth_dir, base = root / "outgoing", root / "truth", root / "_base"
    for p in (out, truth_dir, base):
        p.mkdir(parents=True, exist_ok=True)
    manifest = []
    split_override = split
    for fam in families or FAMILIES:
        split = split_override or SPLIT[fam]
        for dt in TYPES:
            for seed in seeds or SEEDS:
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
        if not specials:
            continue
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
        t = (truth or {}).get("pages", {}).get(str(p["page_number"])) or {}
        items = t.get("items")  # None = no ground truth for this page; [] = ground truth says nothing is printed
        fr = None if field_refs is None else field_refs.get(p["page_number"], [])
        rec = score_page(p, items, fields=fr) if items else {"status": p["status"], "flags": p["quality_flags"]}
        rec["annotated"] = items is not None
        rec["expected_status"] = t.get("expected_status")
        rec["status"] = p["status"]
        rec["failure"] = (p.get("failure") or {}).get("code")
        pages.append(rec)
    return v, pages


def _field_refs(root: Path, item: dict) -> tuple[dict | None, int]:
    """Field references for a regular document from the generator truth; specials are not field-scored."""
    if item.get("special") or not all(k in item for k in ("doc_type", "family", "seed")):
        return None, 0
    p = root / "_base" / f"{item['doc_type']}_f{item['family']}_s{item['seed']}.truth.json"
    if not p.exists():
        return None, 0
    return field_refs_for_document(json.loads(p.read_text(encoding="utf-8")))


def _peak_rss_mb() -> float | None:
    if resource is None:
        return None
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024  # Linux reports KiB


def file_tag(source: str, tag: str = "") -> str:
    return tag if source == "synthetic" else f"{tag}_{source}"


def _skipped(item: dict, reason: str) -> dict:
    return {**item, "skipped": True, "skip_reason": reason, "valid": None, "warnings": [], "pages": [],
            "seconds_per_page": None, "n_pages": 0, "peak_rss_mb": None, "fields_unmapped": 0}


def _run_one(args) -> dict:
    """Score one document. A document that cannot be scored is returned as skipped, with the reason; never dropped."""
    root, item, th, previous, rescore = args
    from ..handoff import process_request
    root = Path(root)
    req_path = root / "outgoing" / item["document_id"] / "request.json"
    rdir = root / "incoming" / item["document_id"]
    if not req_path.exists():
        return _skipped(item, "request.json not found")
    req = json.loads(req_path.read_text(encoding="utf-8"))
    if rescore:  # re-score a saved response; timing comes from the run that produced it
        if not (rdir / "response.json").exists():
            return _skipped(item, "no saved response to re-score")
        resp = json.loads((rdir / "response.json").read_text(encoding="utf-8"))
        prev_sp = (previous or {}).get("seconds_per_page")
        secs = None if prev_sp is None else prev_sp * max(1, len(resp["pages"]))
        rss = (previous or {}).get("peak_rss_mb")
    else:
        # timed: process_request = request validation, PNG decoding, preprocessing, OCR, quality checks, response
        # validation, for all pages of the document. Not timed: PDF rendering and damage (build step), writing JSON.
        t0 = time.monotonic()
        try:
            resp = process_request(req, root / "outgoing", th=th)
        except ValueError as e:  # the request itself was rejected
            return _skipped(item, f"request rejected: {e}")
        except Exception as e:  # noqa: BLE001 - reported, not hidden
            return _skipped(item, f"OCR error: {type(e).__name__}")
        secs = time.monotonic() - t0
        rss = _peak_rss_mb()
        rdir.mkdir(parents=True, exist_ok=True)
        (rdir / "response.json").write_text(json.dumps(resp), encoding="utf-8")
    tpath = root / "truth" / f"{item['document_id']}.json"
    truth = json.loads(tpath.read_text(encoding="utf-8")) if tpath.exists() else None
    refs, unmapped = _field_refs(root, item)
    v, pages = score_response(resp, req, truth, refs)
    n = len(resp["pages"])
    return {**item, "skipped": False, "valid": v["valid"], "warnings": [w["code"] for w in v["warnings"]],
            "pages": pages, "seconds_per_page": None if secs is None else secs / max(1, n), "n_pages": n,
            "peak_rss_mb": rss, "fields_unmapped": unmapped, "has_truth_file": truth is not None}


def evaluate(root: Path, split: str, report: Path, th: Thresholds = Thresholds(), limit: int | None = None,
             workers: int = 2, tag: str = "", rescore: bool = False, source: str = "synthetic") -> dict:
    """Run OCR on one split of one data source and score it. With `rescore`, reuse the saved responses and timings.

    `split`: dev | validation (same as dev) | test | all.  `source`: synthetic | real (manifest field `source`,
    default synthetic). Synthetic and real documents are never aggregated together.
    """
    if split not in SPLIT_ALIASES:
        raise ValueError(f"unknown split {split!r}")
    if source not in SOURCES:
        raise ValueError(f"unknown source {source!r}")
    msplit = SPLIT_ALIASES[split]
    tag = file_tag(source, tag)  # real-document runs never overwrite the synthetic result files
    manifest = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
    items = [m for m in manifest if (msplit == "all" or m.get("split") == msplit)
             and m.get("source", "synthetic") == source][:limit]
    prev: dict = {}
    prev_path = report / f"ocr_scores_{msplit}{tag}.json"
    if rescore and prev_path.exists():  # timings of the run that produced the saved responses
        prev = {d["document_id"]: d for d in json.loads(prev_path.read_text(encoding="utf-8"))}
    os.environ.setdefault("OMP_THREAD_LIMIT", "1")
    t0 = time.time()
    jobs = [(str(root), m, th, prev.get(m["document_id"]), rescore) for m in items]
    if len(jobs) > SMALL_RUN:
        with ProcessPoolExecutor(max_workers=workers) as ex:
            docs = list(ex.map(_run_one, jobs))
    else:  # a few documents: worker processes would only add start-up time
        docs = [_run_one(j) for j in jobs]
    skipped = [d for d in docs if d.get("skipped")]
    all_docs, docs = docs, [d for d in docs if not d.get("skipped")]
    regular = [d for d in docs if not d.get("special")]
    pages = lambda ds: [p for d in ds for p in d["pages"] if p.get("ref_chars")]
    conds = [c for c in CONDITIONS if any(d.get("condition") == c for d in regular)]
    agg = {"config": {"split": msplit, "split_requested": split, "source": source, "label": f"{source}-{SPLIT_LABEL[msplit]}",
                      "accept_word_conf": th.accept_word_conf, "dpi": DPI, "documents": len(docs)},
           "all_responses_valid": all(d["valid"] for d in docs),
           "validator_warnings": sorted({w for d in docs for w in d["warnings"]}),
           "overall": summarize(pages(regular))}
    agg["by_condition"] = {c: _slim(summarize(pages([d for d in regular if d.get("condition") == c])))
                           for c in conds}
    agg["by_family"] = {f: _slim(summarize(pages([d for d in regular if d.get("family") == f])))
                        for f in sorted({d["family"] for d in regular if "family" in d})}
    flags = ["rotated", "skewed", "blurry", "low_contrast", "cropped_edge", "occluded", "unreadable_region"]
    agg["flag_rates"], agg["flag_counts"] = {}, {}
    for c in conds:
        ps = [p for d in regular if d.get("condition") == c for p in d["pages"]]
        agg["flag_rates"][c] = {f: round(sum(f in p["flags"] for p in ps) / len(ps), 3) if ps else None for f in flags}
        agg["flag_counts"][c] = {"pages": len(ps), **{f: sum(f in p["flags"] for p in ps) for f in flags}}
    agg["expected_flag_detected"] = {c: agg["flag_rates"][c][f] for c, f in EXPECTED_FLAG.items() if c in conds}
    agg["expected_flag_counts"] = {c: {"flag": f, **frac(agg["flag_counts"][c][f], agg["flag_counts"][c]["pages"])}
                                   for c, f in EXPECTED_FLAG.items() if c in conds}
    agg["samples"] = {c: {"documents": sum(1 for d in regular if d.get("condition") == c),
                          "pages": sum(len(d["pages"]) for d in regular if d.get("condition") == c),
                          "text_pages": len(pages([d for d in regular if d.get("condition") == c]))} for c in conds}
    specials = [d for d in docs if d.get("special")]
    agg["page_status"] = page_status(docs)
    agg["specials"] = {d["special"]: _slim(summarize(pages([x for x in specials if x["special"] == d["special"]])))
                       for d in specials if d["special"] != "page_statuses"}
    agg["fields_unmapped"] = sum(d.get("fields_unmapped", 0) for d in regular)
    agg["critical_field_errors"] = _critical_errors(regular)
    agg.update(_timing(regular, docs, rescore, workers))
    agg["leakage"] = analyze_leakage(root) if source == "synthetic" and msplit in ("dev", "test") else None
    agg["confusion_pairs"] = agg["overall"].pop("_confusion_pairs", [])
    agg["groups"] = groups(regular, conds)
    agg["intervals"] = bootstrap([[p for p in d["pages"] if p.get("ref_chars")] for d in regular])
    agg["dataset"] = dataset_info(items, all_docs, skipped, msplit, source)
    agg["reliability"] = reliability(all_docs)
    agg["not_available"] = not_available(agg, docs)
    agg["wall_seconds"] = round(time.time() - t0, 1)
    report.mkdir(parents=True, exist_ok=True)
    (report / f"ocr_eval_{msplit}{tag}.json").write_text(json.dumps(agg, indent=1), encoding="utf-8")
    (report / f"ocr_scores_{msplit}{tag}.json").write_text(json.dumps(all_docs), encoding="utf-8")
    return agg


def _slim(summary: dict) -> dict:
    """Per-field tables only in the overall summary; breakdowns keep the per-category field figures."""
    summary.pop("_confusion_pairs", None)
    if "fields" in summary:
        summary["fields"] = {k: v for k, v in summary["fields"].items() if k != "by_field"}
    return summary


def page_status(docs: list[dict]) -> dict:
    """Expected vs returned page status over every page of every document (regular and seeded cases)."""
    regular = [d for d in docs if not d["special"]]
    specials = [d for d in docs if d["special"]]
    allp = [p for d in docs for p in d["pages"]]
    known = [p for p in allp if p.get("expected_status")]
    statuses = ["text_found", "no_text_found", "failed"]
    matrix = {e: {g: sum(1 for p in known if p["expected_status"] == e and p["status"] == g) for g in statuses}
              for e in statuses}
    return {"pages": len(allp), "pages_with_expected_status": len(known),
            "correct": sum(p["status"] == p["expected_status"] for p in known),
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
    regular = [d for d in regular if d.get("seconds_per_page") is not None]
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


PAGE_FLAGS = ["rotated", "skewed", "blurry", "low_contrast", "cropped_edge", "occluded", "unreadable_region"]


def _seconds_per_page(docs: list[dict]) -> float | None:
    """Page-weighted mean of the per-document seconds per page (documents without a timing are left out)."""
    t = [d for d in docs if d.get("seconds_per_page") is not None]
    n = sum(d.get("n_pages", len(d["pages"])) for d in t)
    return round(sum(d["seconds_per_page"] * d.get("n_pages", len(d["pages"])) for d in t) / n, 3) if n else None


def _group(docs: list[dict]) -> dict:
    ps = [p for d in docs for p in d["pages"]]
    text = [p for p in ps if p.get("ref_chars")]
    return {"documents": len(docs), "pages": len(ps), "text_pages": len(text),
            "failed_pages": sum(1 for p in ps if p["status"] == "failed"),
            "unannotated_pages": sum(1 for p in ps if p.get("annotated") is False),
            "seconds_per_page": _seconds_per_page(docs), "summary": _compact(_slim(summarize(text)))}


def _compact(summary: dict) -> dict:
    """Group summaries keep confusion totals only; the pair tables live in the overall summary."""
    c = summary.get("confusion")
    if c:
        summary["confusion"] = {k: c[k] for k in ("matched", "substitutions", "deletions", "insertions", "errors")}
    return summary


def _cer(g: dict):
    return ((g["summary"].get("text") or {}).get("chars_collapse") or {}).get("rate")


def groups(regular: list[dict], conds: list[str]) -> dict:
    """Breakdowns of the regular (non-seeded) documents.

    doc_type: from the manifest metadata. condition: the damage the generator applied (dataset evidence).
    detected_flag: page-level quality flags the pipeline itself raised (its own assessment, available on any data).
    """
    types = sorted({d.get("doc_type") or "unknown" for d in regular})
    by_type = {t: _group([d for d in regular if (d.get("doc_type") or "unknown") == t]) for t in types}
    by_cond = {c: _group([d for d in regular if d.get("condition") == c]) for c in conds}
    by_flag = {}
    for f in PAGE_FLAGS + ["none"]:
        sel = [{**d, "pages": [p for p in d["pages"] if (f in p.get("flags", []) if f != "none" else not p.get("flags"))]}
               for d in regular]
        sel = [d for d in sel if d["pages"]]
        if sel:
            g = _group(sel)
            g["seconds_per_page"] = None  # documents with flagged and unflagged pages cannot be timed per flag
            by_flag[f] = g
    ranked = sorted((t for t in types if _cer(by_type[t]) is not None), key=lambda t: _cer(by_type[t]))
    ranking = {"by": "line CER, whitespace collapsed (lower is better)", "order": ranked,
               "best": ranked[0] if len(ranked) > 1 else None, "worst": ranked[-1] if len(ranked) > 1 else None}
    return {"doc_type": by_type, "doc_type_ranking": ranking, "condition": by_cond, "detected_flag": by_flag}


def dataset_info(selected: list[dict], all_docs: list[dict], skipped: list[dict], msplit: str, source: str) -> dict:
    ok = [d for d in all_docs if not d.get("skipped")]
    ps = [p for d in ok for p in d["pages"]]
    return {"source": source, "split": msplit, "label": f"{source}-{SPLIT_LABEL[msplit]}",
            "split_note": {"dev": "validation = development split (layout families 1-3); the only split used for tuning",
                           "test": "test = old test split (layout families 4-6, seeds 1-3); seen by earlier versions and used "
                                   "to diagnose the v0.8 line splitting, so not independent for v0.8",
                           "holdout": "holdout = held-out split (layout families 4-6, seeds 11-13); built for v0.8, scored "
                                      "once with the frozen configuration, never used to choose anything",
                           "all": "both splits together: for checks only, not for reporting results"}[msplit],
            "documents_selected": len(selected), "documents_scored": len(ok), "documents_skipped": len(skipped),
            "skipped": [{"document_id": d["document_id"], "reason": d["skip_reason"]} for d in skipped],
            "documents_regular": sum(1 for d in ok if not d.get("special")),
            "documents_seeded_cases": sum(1 for d in ok if d.get("special")),
            "documents_without_truth_file": sum(1 for d in ok if d.get("has_truth_file") is False),
            "pages_processed": len(ps), "pages_annotated": sum(1 for p in ps if p.get("annotated")),
            "pages_unannotated": sum(1 for p in ps if p.get("annotated") is False),
            "pages_with_text_truth": sum(1 for p in ps if p.get("ref_chars")),
            "pages_scored": sum(1 for d in ok if not d.get("special") for p in d["pages"] if p.get("ref_chars")),
            "doc_types": sorted({d.get("doc_type") or "unknown" for d in ok})}


def reliability(all_docs: list[dict]) -> dict:
    ok = [d for d in all_docs if not d.get("skipped")]
    ps = [p for d in ok for p in d["pages"]]
    failed = [p for p in ps if p["status"] == "failed"]
    expected = sum(1 for p in failed if p.get("expected_status") == "failed")
    codes: dict[str, int] = {}
    for p in failed:
        codes[p.get("failure") or "unknown"] = codes.get(p.get("failure") or "unknown", 0) + 1
    return {"unit": "pages (all scored documents, seeded cases included)",
            "pages": len(ps), "succeeded": frac(len(ps) - len(failed), len(ps)), "failed": frac(len(failed), len(ps)),
            "failed_expected": expected, "failed_unexpected": len(failed) - expected, "failure_codes": codes,
            "documents_skipped": sum(1 for d in all_docs if d.get("skipped"))}


def not_available(agg: dict, docs: list[dict]) -> list[dict]:
    """Metrics that cannot be measured with this data or pipeline, with the reason. Shown as N/A in every report."""
    na = [{"metric": "Per-page processing time (max, p95 per page)",
           "reason": "process_request handles a whole document; only its total time is measured. Times are reported "
                     "per document (mean seconds per page); for one-page documents this equals the page time."},
          {"metric": "OCR accuracy before vs after preprocessing",
           "reason": "the pipeline has no switch to run OCR without its preprocessing; adding one would change the OCR "
                     "logic, which is out of scope. A valid comparison needs that switch and a fresh OCR run."}]
    ds = agg["dataset"]
    if ds["source"] == "synthetic":
        na.append({"metric": "Real-document accuracy",
                   "reason": "this run evaluates synthetic documents only; no figure here is a real-world accuracy."})
    if ds["pages_unannotated"]:
        na.append({"metric": f"Accuracy on {ds['pages_unannotated']} page(s) without ground truth",
                   "reason": "no ground-truth text: counted in processing time and failure rate only."})
    if not agg["overall"].get("fields"):
        na.append({"metric": "Critical field metrics",
                   "reason": "need field-level ground truth (the synthetic generator's truth files); none found."})
    else:
        na.append({"metric": "Document date as a critical field",
                   "reason": "only shipped_on_board_date is labelled as a date field in the generator truth."})
    if not agg["overall"].get("pages"):
        na.append({"metric": "All text, detection and field metrics",
                   "reason": "no page with ground-truth text was scored."})
    return na


def run_cli(args) -> int:
    if args.build:
        if args.split == "holdout":  # its own folder; regular documents only
            seeds = parse_seeds(args.seeds) if getattr(args, "seeds", None) else HOLDOUT_SEEDS
            n = len(build(args.build, HOLDOUT_FAMILIES, seeds, split="holdout", specials=False))
        else:
            n = len(build(args.build))
        print(f"built {n} documents in {args.build}")
        return 0
    if args.data is None:
        print("evaluate: --data is required unless --build is given", file=sys.stderr)
        return 2
    from .report_files import write_all
    from .report_model import to_console
    th = Thresholds(accept_word_conf=args.accept_conf) if args.accept_conf is not None else Thresholds()
    source = getattr(args, "source", "synthetic")
    agg = evaluate(args.data, args.split, args.report, th, args.limit, rescore=args.rescore, source=source)
    msplit, ft = SPLIT_ALIASES[args.split], file_tag(source)
    docs = json.loads((args.report / f"ocr_scores_{msplit}{ft}.json").read_text(encoding="utf-8"))
    detailed = args.report / f"ocr_eval_{msplit}{ft}.md"
    write_markdown(agg, detailed, f"OCR evaluation — {source}, {msplit} split")  # detailed report (previous format)
    files = write_all(agg, docs, args.report, charts=not getattr(args, "no_charts", False))
    if getattr(args, "format", "table") == "json":  # previous stdout format
        o = agg["overall"]
        print(json.dumps({k: o.get(k) for k in ("line_cer", "order_cer", "text_coverage", "block_exact", "box_iou50")},
                         indent=1))
    else:
        out = files["text"] + f"Reports written to: {files['folder']}\n" \
              f"Detailed report: {detailed}\nCharts: {files['chart_note']}\n"
        sys.stdout.write(to_console(out, sys.stdout.encoding))
    return 0
