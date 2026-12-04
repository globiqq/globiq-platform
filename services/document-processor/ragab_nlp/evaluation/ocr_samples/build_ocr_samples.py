"""Builds the SAFE sample images for the OCR/CV side from the dataset's `scans` config.

Rules (owner decision 8, handoff 0.1)
  * Only image bytes are shared, under newly generated opaque ids. Images are re-encoded to PNG with a metadata-free encoder.
  * Never shared and never written to the shareable folder: document_type, doc_id, split/row offsets, words (ground-truth text),
    boxes (field-label columns), profile, params (degradation settings), source URLs, dataset/config names.
  * Visible text inside the image is the OCR input itself and is acceptable.
  * Diversity and provenance are inspected FIRST. If the fetched sample is not diverse enough, nothing is built and the reason
    is reported (`--inspect-only` stops after inspection).
  * The samples are SYNTHETIC interface/testing samples, not real-world OCR benchmarks.

Private (stays in ragab_nlp/evaluation/ocr_samples/private/, never packaged): the opaque id -> source mapping and the
diversity inspection. The shareable result is staging/sample_inputs/ (an `outgoing/`-style folder: <id>/pNNNN.png,
<id>/request.json, MANIFEST.csv).

Run (from the project root, needs network):
    python ragab_nlp/evaluation/ocr_samples/build_ocr_samples.py --inspect-only
    python ragab_nlp/evaluation/ocr_samples/build_ocr_samples.py --documents 8
"""
import sys

sys.dont_write_bytecode = True

import argparse
import collections
import csv
import io
import json
import secrets
import shutil
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

import pymupdf

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "intake"))
sys.path.insert(0, str(ROOT / "ocr_integration"))
import intake_stage as I  # noqa: E402  (its api_get already retries HTTP 429 with backoff)
import ocr_handoff_validator as V  # noqa: E402

CONFIG = "scans"
PRIVATE = HERE / "private"
STAGING = HERE / "staging" / "sample_inputs"
DPI = 150
ALLOWED_PNG_CHUNKS = {"IHDR", "pHYs", "IDAT", "IEND"}
# Diversity gate (an operational choice made here, stated in the report): the fetched sample must show at least this much.
MIN_TYPES, MIN_PER_PROFILE, MIN_MULTIPAGE_DOCS = 8, 3, 2


def fetch_rows(split, windows, length, pause):
    info =I.api_get(f"{I.BASE}/rows", {"dataset": I.DATASET, "config": CONFIG, "split": split, "offset": 0, "length": 1})
    total = info["num_rows_total"]
    step = max(total // windows, 1)
    rows = []
    for w in range(windows):
        offset = min(w * step, total - length)
        data = I.api_get(f"{I.BASE}/rows", {"dataset": I.DATASET, "config": CONFIG, "split": split, "offset": offset, "length": length})
        for i, item in enumerate(data["rows"]):
            r = item["row"]
            rows.append({"split": split, "offset": offset + i, "doc_id": r["doc_id"], "document_type": r["document_type"], "page": r["page"],
                         "profile": r["profile"], "width": r["width"], "height": r["height"], "src": r["image"]["src"]})
        time.sleep(pause)
    return total, rows


def inspect(rows):
    docs = collections.defaultdict(set)
    for r in rows:
        docs[r["doc_id"]].add(r["page"])
    stats = {"rows": len(rows), "distinct_documents": len(docs),
             "types": dict(collections.Counter(r["document_type"] for r in rows)),
             "profiles": dict(collections.Counter(r["profile"] for r in rows)),
             "pages_index": dict(collections.Counter(r["page"] for r in rows)),
             "sizes": {f"{w}x{h}": n for (w, h), n in collections.Counter((r["width"], r["height"]) for r in rows).items()},
             "multipage_documents_fully_fetched": sum(1 for p in docs.values() if len(p) >= 2)}
    verdict = {"distinct_types": len(stats["types"]) >= MIN_TYPES,
               "both_profiles": len(stats["profiles"]) >= 2 and min(stats["profiles"].values()) >= MIN_PER_PROFILE,
               "multipage_documents": stats["multipage_documents_fully_fetched"] >= MIN_MULTIPAGE_DOCS}
    stats["gate"] = {"thresholds": {"min_types": MIN_TYPES, "min_rows_per_profile": MIN_PER_PROFILE, "min_multipage_documents": MIN_MULTIPAGE_DOCS},
                     "passed": verdict, "sufficiently_diverse": all(verdict.values())}
    return stats


def choose(rows, documents):
    """Greedy: one document per type (alternating profiles), then add two-page documents. Returns list of document groups."""
    by_doc = collections.OrderedDict()
    for r in sorted(rows, key=lambda r: (r["doc_id"], r["page"])):
        by_doc.setdefault(r["doc_id"], []).append(r)
    chosen, used_types, profile_count = [], set(), collections.Counter()
    multipage = [g for g in by_doc.values() if len(g) >= 2]
    for group in multipage[:2]:                          # keep two multi-page documents (different types when possible)
        if group[0]["document_type"] not in used_types:
            chosen.append(group)
            used_types.add(group[0]["document_type"])
            profile_count[group[0]["profile"]] += 1
    for group in by_doc.values():
        if len(chosen) >= documents:
            break
        t, p = group[0]["document_type"], group[0]["profile"]
        if t in used_types:
            continue
        if profile_count[p] > profile_count.most_common()[-1][1] + 1 and len(profile_count) > 1 and len(chosen) < documents - 1:
            continue                                      # keep both profiles represented
        chosen.append(group)
        used_types.add(t)
        profile_count[p] += 1
    return chosen[:documents]


def download(url, tries=5):
    for attempt in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "doc-agent-sample-builder"}), timeout=90) as resp:
                return resp.read()
        except urllib.error.HTTPError as err:
            if err.code == 429 or err.code >= 500:
                time.sleep(min(60, 2 ** (attempt + 1)))
                continue
            raise
    raise RuntimeError("download failed after retries")


def to_clean_png(data, path):
    """Decodes the source image and writes a fresh PNG: no EXIF/text chunks survive. Returns (width, height)."""
    pix = pymupdf.Pixmap(data)
    if pix.alpha or pix.colorspace.n != 3:
        pix = pymupdf.Pixmap(pymupdf.csRGB, pix)
    pix.set_dpi(DPI, DPI)
    pix.save(str(path))
    return pix.width, pix.height


def png_chunks(path):
    data = Path(path).read_bytes()
    pos, out = 8, []
    while pos < len(data):
        length = int.from_bytes(data[pos:pos + 4], "big")
        out.append(data[pos + 4:pos + 8].decode("ascii"))
        pos += 12 + length
    return out


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--split", default="train")
    parser.add_argument("--windows", type=int, default=40, help="metadata windows spread over the split")
    parser.add_argument("--window-length", type=int, default=4)
    parser.add_argument("--documents", type=int, default=8)
    parser.add_argument("--pause", type=float, default=1.0)
    parser.add_argument("--inspect-only", action="store_true")
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    total, rows = fetch_rows(args.split, args.windows, args.window_length, args.pause)
    stats = inspect(rows)
    PRIVATE.mkdir(parents=True, exist_ok=True)
    report = {"generated": datetime.now(timezone.utc).isoformat(timespec="seconds"), "config": CONFIG, "split": args.split,
              "split_rows": total, "windows": args.windows, "window_length": args.window_length, "inspection": stats}
    (PRIVATE / "inspection.json").write_text(json.dumps(report, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(stats, indent=1))
    if args.inspect_only or not stats["gate"]["sufficiently_diverse"]:
        if not args.inspect_only:
            print("NOT BUILT: the fetched sample is not diverse enough (see gate). Nothing was written to the shareable folder.")
        return

    chosen = choose(rows, args.documents)
    if STAGING.exists():
        shutil.rmtree(STAGING)
    STAGING.mkdir(parents=True)
    private_map, manifest = {}, []
    for group in chosen:
        doc = "d_" + secrets.token_hex(6)
        pages = []
        for r in group:
            number = r["page"] + 1                       # dataset pages are 0-based; the interface is 1-based
            out = STAGING / doc / f"p{number:04d}.png"
            out.parent.mkdir(parents=True, exist_ok=True)
            w, h = to_clean_png(download(r["src"]), out)
            assert set(png_chunks(out)) <= ALLOWED_PNG_CHUNKS, png_chunks(out)
            pages.append({"page_number": number, "image_file": f"{doc}/p{number:04d}.png",
                          "image": {"format": "png", "width": w, "height": h, "dpi": DPI}, "rotation_applied_deg": 0})
            manifest.append([doc, number, f"{doc}/p{number:04d}.png", w, h])
            time.sleep(0.5)
        request = {"schema_version": V.REQUEST_SCHEMA, "document_id": doc, "pages": pages}
        check = V.validate_request(request)
        assert check["valid"], check
        (STAGING / doc / "request.json").write_text(json.dumps(request, indent=2), encoding="utf-8")
        private_map[doc] = [{"split": r["split"], "offset": r["offset"], "source_doc_id": r["doc_id"], "document_type": r["document_type"],
                             "profile": r["profile"], "source_page_index": r["page"]} for r in group]
    with open(STAGING / "MANIFEST.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["document_id", "page_number", "image_file", "width_px", "height_px"])
        w.writerows(manifest)
    assert V.check_images({"pages": [p for d in sorted(STAGING.glob("d_*/request.json")) for p in json.loads(d.read_text(encoding="utf-8"))["pages"]]},
                          STAGING)["valid"]
    (PRIVATE / "id_to_source.json").write_text(json.dumps(private_map, indent=1, ensure_ascii=False), encoding="utf-8")
    sizes = {str(p.relative_to(STAGING)): p.stat().st_size for p in STAGING.rglob("*.png")}
    print(f"BUILT {len(chosen)} documents, {len(sizes)} images, {sum(sizes.values()) / 1e6:.1f} MB in {STAGING}")
    print("types:", collections.Counter(g[0]["document_type"] for g in chosen), "profiles:", collections.Counter(g[0]["profile"] for g in chosen))


if __name__ == "__main__":
    main()
