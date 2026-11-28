"""Real-world dataset layout and registration.

    <root>/dataset.json                       manifest: name, version, documents (checksum, type, split, pages)
    <root>/originals/<doc_id>.<ext>           the files as received, copied read-only, never modified
    <root>/pages/<doc_id>/p0001.png           page images derived from the original (PDF rendering, PNG conversion)
    <root>/ground_truth/<doc_id>.json         annotations (draft until a person verifies them)
    <root>/runs/<run_id>/predictions/...      OCR requests, responses and traces of one evaluation run
    <root>/runs/<run_id>/results/...          metrics, reports, run record
    <root>/runs/<run_id>/error_analysis/...   every critical error with its context
    <root>/heldout_runs.log                   append-only record of every held-out evaluation

A document's split (dev or heldout) is fixed when it is added and cannot be changed by these tools.
"""
from __future__ import annotations

import datetime as _dt
import hashlib
import json
import os
import shutil
import stat
from pathlib import Path

from PIL import Image

MANIFEST_VERSION = "globiq_realworld_dataset/1.0"
SPLITS = ("dev", "heldout")
DOC_TYPES = ("commercial_invoice", "proforma_invoice", "packing_list", "bill_of_lading", "air_waybill",
             "certificate_of_origin", "purchase_order", "customs_declaration", "letter_of_credit", "credit_note",
             "inspection_certificate", "health_certificate", "other")
IMAGE_EXT = (".png", ".jpg", ".jpeg", ".tif", ".tiff", ".bmp", ".webp")


class DatasetError(Exception):
    pass


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _manifest_path(root: Path) -> Path:
    return Path(root) / "dataset.json"


def _write_manifest(root: Path, m: dict) -> None:
    tmp = _manifest_path(root).with_suffix(".json.tmp")
    tmp.write_text(json.dumps(m, indent=1, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, _manifest_path(root))


SOURCES = ("real", "synthetic")


def init_dataset(root: Path, name: str, version: str, source: str = "real") -> dict:
    """`source`: 'real' for real documents; 'synthetic' only for checking the evaluator itself (every report of a
    synthetic dataset says so)."""
    root = Path(root)
    if source not in SOURCES:
        raise ValueError(f"source must be one of {SOURCES}")
    if _manifest_path(root).exists():
        raise DatasetError(f"{root} already holds a dataset")
    for sub in ("originals", "pages", "ground_truth", "runs"):
        (root / sub).mkdir(parents=True, exist_ok=True)
    m = {"schema_version": MANIFEST_VERSION, "name": name, "version": version, "source": source,
         "created": _dt.datetime.now(_dt.timezone.utc).isoformat(timespec="seconds"), "documents": []}
    _write_manifest(root, m)
    return m


def manifest_hash(m: dict) -> str:
    return hashlib.sha256(json.dumps(m, sort_keys=True).encode()).hexdigest()


def _render_pages(src: Path, kind: str, out_dir: Path, dpi: int, max_side: int | None) -> list[dict]:
    out_dir.mkdir(parents=True, exist_ok=True)
    frames: list[tuple[Image.Image, int]] = []
    if kind == "pdf":
        import pypdfium2 as pdfium  # already a project dependency (evaluation extra)
        pdf = pdfium.PdfDocument(str(src))
        try:
            for i in range(len(pdf)):
                frames.append((pdf[i].render(scale=dpi / 72).to_pil().convert("RGB"), dpi))
        finally:
            pdf.close()
    else:
        with Image.open(src) as im:
            file_dpi = im.info.get("dpi", (dpi, dpi))[0] or dpi
            for k in range(getattr(im, "n_frames", 1)):
                im.seek(k)
                frames.append((im.convert("RGB"), int(round(float(file_dpi)))))
    pages = []
    for n, (img, page_dpi) in enumerate(frames, start=1):
        rec = {"page": n}
        if max_side and max(img.size) > max_side:
            rec["downscaled_from"] = list(img.size)
            f = max_side / max(img.size)
            img = img.resize((round(img.width * f), round(img.height * f)), Image.LANCZOS)
            page_dpi = max(1, round(page_dpi * f))
        path = out_dir / f"p{n:04d}.png"
        img.save(path)
        rec.update(image=str(path.relative_to(out_dir.parent.parent)).replace(os.sep, "/"), width=img.width,
                   height=img.height, dpi=page_dpi)
        pages.append(rec)
    return pages


def add_document(root: Path, path: Path, *, doc_type: str, split: str, language: str, quality: list[str],
                 doc_id: str | None = None, dpi: int = 300, max_side: int | None = None, note: str = "") -> dict:
    """Register one original document: copy it read-only, render its pages, write a draft ground-truth skeleton."""
    root, path = Path(root), Path(path)
    m = load_dataset(root, verify=False)
    if split not in SPLITS:
        raise ValueError(f"split must be one of {SPLITS}")
    if doc_type not in DOC_TYPES:
        raise ValueError(f"doc_type must be one of {DOC_TYPES}")
    ext = path.suffix.lower()
    kind = "pdf" if ext == ".pdf" else "image" if ext in IMAGE_EXT else None
    if kind is None:
        raise ValueError(f"unsupported file type {ext!r}")
    digest = sha256_file(path)
    if any(d["sha256"] == digest for d in m["documents"]):
        raise ValueError("this file is already in the dataset")
    doc_id = doc_id or f"r_{digest[:12]}"
    if any(d["doc_id"] == doc_id for d in m["documents"]):
        raise ValueError(f"doc_id {doc_id} is already in the dataset")
    dest = root / "originals" / f"{doc_id}{ext}"
    shutil.copyfile(path, dest)
    os.chmod(dest, stat.S_IRUSR | stat.S_IRGRP | stat.S_IROTH)
    if sha256_file(dest) != digest:
        raise DatasetError("copy of the original does not match its checksum")
    pages = _render_pages(dest, kind, root / "pages" / doc_id, dpi, max_side)
    doc = {"doc_id": doc_id, "original": f"originals/{doc_id}{ext}", "original_name": path.name, "sha256": digest,
           "kind": kind, "doc_type": doc_type, "language": language, "quality": list(quality), "split": split,
           "added": _dt.datetime.now(_dt.timezone.utc).isoformat(timespec="seconds"), "note": note, "pages": pages}
    m["documents"].append(doc)
    _write_manifest(root, m)
    from .ground_truth import skeleton
    gt_path = root / "ground_truth" / f"{doc_id}.json"
    if not gt_path.exists():
        gt_path.write_text(json.dumps(skeleton(doc), indent=1, ensure_ascii=False), encoding="utf-8")
    return doc


def load_dataset(root: Path, verify: bool = True) -> dict:
    """The manifest; with `verify`, every original's checksum is checked first (a changed original stops the run)."""
    root = Path(root)
    if not _manifest_path(root).exists():
        raise DatasetError(f"no dataset.json in {root}")
    m = json.loads(_manifest_path(root).read_text(encoding="utf-8"))
    if m.get("schema_version") != MANIFEST_VERSION:
        raise DatasetError(f"unsupported manifest version {m.get('schema_version')!r}")
    m.setdefault("source", "real")
    if verify:
        for d in m["documents"]:
            p = root / d["original"]
            if not p.is_file():
                raise DatasetError(f"original of {d['doc_id']} is missing")
            if sha256_file(p) != d["sha256"]:
                raise DatasetError(f"checksum of the original of {d['doc_id']} does not match the manifest")
    return m


def documents(m: dict, split: str) -> list[dict]:
    if split not in SPLITS + ("all",):
        raise ValueError(f"split must be one of {SPLITS + ('all',)}")
    return [d for d in m["documents"] if split == "all" or d["split"] == split]
