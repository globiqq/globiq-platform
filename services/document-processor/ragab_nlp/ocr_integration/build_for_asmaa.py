"""Builds the SEPARATE package for the OCR/CV side: for_asmaa/ and for_asmaa.zip, from an explicit allowlist of files.

What goes in (and only this): the OCR-only responsibility statement, the approved handoff specification (v0.1), the JSON schemas and
examples, the standalone validator, the safe sample images with their requests and manifest, a README, and checksums.
What never goes in: any NLP/ML code, models, datasets, caches, credentials, private id maps, ground truth, source identifiers, or
machine-specific paths. `verify()` re-opens the finished zip and checks all of that from the outside.

Safety rules of the builder
  * It never overwrites or restructures anything in the main project: it only creates <out-root>/for_asmaa/ and for_asmaa.zip.
  * If <out-root>/for_asmaa already exists it refuses, unless --replace is given AND the folder carries a CHECKSUMS.sha256 written by
    this tool. Anything else could be someone else's work and is left alone.

Run (from the project root):
    python ragab_nlp/ocr_integration/build_for_asmaa.py
    python ragab_nlp/ocr_integration/build_for_asmaa.py --verify-only for_asmaa.zip
"""
import sys

sys.dont_write_bytecode = True

import argparse
import hashlib
import json
import re
import shutil
import subprocess
import tempfile
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import ocr_handoff_validator as V  # noqa: E402

PACKAGE = "for_asmaa"
CONTRACT = ROOT / "contracts" / "ocr_handoff"
TEMPLATES = HERE / "for_asmaa_templates"
DEFAULT_SAMPLES = ROOT / "evaluation" / "ocr_samples" / "staging" / "sample_inputs"
ALLOWED_PNG_CHUNKS = {"IHDR", "pHYs", "IDAT", "IEND"}
ZIP_DATE = (2026, 11, 21, 0, 0, 0)        # fixed so the zip is reproducible
MAX_TOTAL_BYTES = 60 * 1024 * 1024

FIXED_FILES = {                            # destination (inside the package) -> source
    "README.md": TEMPLATES / "README.md",
    "docs/OCR_RESPONSIBILITY.md": TEMPLATES / "OCR_RESPONSIBILITY.md",
    "docs/HANDOFF_SPEC.md": CONTRACT / "HANDOFF_SPEC.md",
    "docs/GUIDE_ADDENDUM_OCR_ONLY.md": CONTRACT / "GUIDE_ADDENDUM_OCR_ONLY.md",   # a PROPOSAL; verify() checks its banner
    "schemas/ocr_request.schema.json": CONTRACT / "ocr_request.schema.json",
    "schemas/ocr_response.schema.json": CONTRACT / "ocr_response.schema.json",
    "examples/example_request.json": CONTRACT / "example_request.json",
    "examples/example_response.json": CONTRACT / "example_response.json",
    "tools/ocr_handoff_validator.py": HERE / "ocr_handoff_validator.py",
    "sample_inputs/SAMPLES_README.md": TEMPLATES / "SAMPLES_README.md",
}
ALLOWED_PATHS = [re.compile(p) for p in (
    r"^README\.md$", r"^CHECKSUMS\.sha256$", r"^docs/(OCR_RESPONSIBILITY|HANDOFF_SPEC|GUIDE_ADDENDUM_OCR_ONLY)\.md$",
    r"^schemas/ocr_(request|response)\.schema\.json$", r"^examples/example_(request|response)\.json$",
    r"^tools/ocr_handoff_validator\.py$", r"^sample_inputs/(MANIFEST\.csv|SAMPLES_README\.md)$",
    r"^sample_inputs/d_[0-9a-f]{12}/(request\.json|p\d{4}\.png)$")]
# Text that must not appear in any shipped text file: machine paths, source/dataset identifiers, label columns, ML artifacts, secrets.
FORBIDDEN_TEXT = ["ragab_nlp", "nv_user", "منهج", "c:\\", "d:\\", "c:/", "d:/", "/users/", "/home/", "ayoubchlin", "company-document",
                  "huggingface", "datasets-server", "document_type", "id_to_source", "private/", "joblib", "tfidf", "logreg",
                  "api_key", "password", "secret", "hf_token", "bearer "]


class PackageError(Exception):
    pass


def sha256_file(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def png_chunks(data):
    pos, out = 8, []
    while pos < len(data):
        length = int.from_bytes(data[pos:pos + 4], "big")
        out.append(data[pos + 4:pos + 8].decode("ascii"))
        pos += 12 + length
    return out


def collect(samples_dir):
    """Returns {destination: source Path} for everything that will be packaged."""
    files = dict(FIXED_FILES)
    samples_dir = Path(samples_dir)
    if not (samples_dir / "MANIFEST.csv").is_file():
        raise PackageError(f"no sample set found at {samples_dir} (MANIFEST.csv missing); build it with build_ocr_samples.py first")
    files["sample_inputs/MANIFEST.csv"] = samples_dir / "MANIFEST.csv"
    for doc in sorted(p for p in samples_dir.iterdir() if p.is_dir()):
        for f in sorted(doc.iterdir()):
            files[f"sample_inputs/{doc.name}/{f.name}"] = f
    missing = [d for d, s in files.items() if not Path(s).is_file()]
    if missing:
        raise PackageError(f"missing source files: {missing}")
    return files


def build(out_root, samples_dir=DEFAULT_SAMPLES, replace=False):
    out_root = Path(out_root)
    folder, archive = out_root / PACKAGE, out_root / f"{PACKAGE}.zip"
    files = collect(samples_dir)
    for dest in files:
        if not any(p.match(dest) for p in ALLOWED_PATHS):
            raise PackageError(f"{dest} is not on the allowlist")
    if folder.exists():
        if not replace:
            raise PackageError(f"{folder} already exists; refusing to touch it (use --replace only for a folder this tool built)")
        if not (folder / "CHECKSUMS.sha256").is_file():
            raise PackageError(f"{folder} exists but was not built by this tool (no CHECKSUMS.sha256); it is left untouched")
        shutil.rmtree(folder)
    if archive.exists() and not replace:
        raise PackageError(f"{archive} already exists; refusing to overwrite it")
    for dest, src in files.items():
        target = folder / dest
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, target)
    sums = [f"{sha256_file(folder / d)}  {d}" for d in sorted(files)]
    (folder / "CHECKSUMS.sha256").write_text("\n".join(sums) + "\n", encoding="utf-8", newline="\n")
    names = sorted(list(files) + ["CHECKSUMS.sha256"])
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as z:
        for name in names:
            info = zipfile.ZipInfo(f"{PACKAGE}/{name}", ZIP_DATE)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            z.writestr(info, (folder / name).read_bytes())
    return {"folder": str(folder), "zip": str(archive), "files": names}


def verify(zip_path, compare_sources=True, samples_dir=DEFAULT_SAMPLES):
    """Checks a finished zip from the outside. Returns {"ok", "problems", "files", "summary"}."""
    problems = []
    zip_path = Path(zip_path)
    with zipfile.ZipFile(zip_path) as z:
        bad = z.testzip()
        if bad:
            problems.append(f"corrupt zip member: {bad}")
        infos = [i for i in z.infolist() if not i.is_dir()]
        names = [i.filename for i in infos]
        if len(names) != len(set(names)):
            problems.append("duplicate entries in the zip")
        for n in names:
            if n.startswith("/") or ".." in n.split("/") or ":" in n or "\\" in n:
                problems.append(f"unsafe path in zip: {n}")
            if not n.startswith(f"{PACKAGE}/"):
                problems.append(f"entry outside {PACKAGE}/: {n}")
        rel = [n[len(PACKAGE) + 1:] for n in names if n.startswith(f"{PACKAGE}/")]
        for r in rel:
            if not any(p.match(r) for p in ALLOWED_PATHS):
                problems.append(f"not on the allowlist: {r}")
        if sum(i.file_size for i in infos) > MAX_TOTAL_BYTES:
            problems.append("package is larger than the size limit")
        tmp = Path(tempfile.mkdtemp(prefix="pkgcheck_"))
        try:
            z.extractall(tmp)
        finally:
            pass
    root = tmp / PACKAGE
    try:
        # checksums
        listed = {}
        for line in (root / "CHECKSUMS.sha256").read_text(encoding="utf-8").splitlines():
            digest, _, name = line.partition("  ")
            listed[name] = digest
        actual = {r for r in rel if r != "CHECKSUMS.sha256"}
        if set(listed) != actual:
            problems.append(f"CHECKSUMS.sha256 does not list exactly the shipped files (diff: {sorted(set(listed) ^ actual)})")
        for name, digest in listed.items():
            if (root / name).is_file() and sha256_file(root / name) != digest:
                problems.append(f"checksum mismatch: {name}")
        # forbidden text, JSON validity, PNG metadata
        for r in rel:
            path = root / r
            if r.endswith(".png"):
                chunks = set(png_chunks(path.read_bytes()))
                if not chunks <= ALLOWED_PNG_CHUNKS:
                    problems.append(f"{r}: PNG carries unexpected chunks {sorted(chunks - ALLOWED_PNG_CHUNKS)}")
                continue
            text = path.read_text(encoding="utf-8")
            low = text.lower()
            for bad in FORBIDDEN_TEXT:
                if bad in low:
                    problems.append(f"{r}: contains forbidden text {bad!r}")
            if r.endswith(".json"):
                try:
                    json.loads(text)
                except ValueError as exc:
                    problems.append(f"{r}: invalid JSON ({exc})")
        # the addendum must be clearly marked as a proposal that changes nothing; the other docs must say who governs what
        banners = {"docs/GUIDE_ADDENDUM_OCR_ONLY.md": ["PROPOSAL ONLY", "does not modify or replace the original shared OCR/CV guide"],
                   "docs/HANDOFF_SPEC.md": ["no document silently overrides another", "Unchanged."],
                   "docs/OCR_RESPONSIBILITY.md": ["does not edit or replace the original shared OCR/CV guide", "specification governs"],
                   "README.md": ["no document in this package overrides another"]}
        for doc, needles in banners.items():
            if (root / doc).is_file():
                body = (root / doc).read_text(encoding="utf-8")
                for needle in needles:
                    if needle not in body:
                        problems.append(f"{doc}: missing required statement {needle!r}")
        # manifest <-> requests <-> images
        docs = sorted({r.split("/")[1] for r in rel if r.startswith("sample_inputs/d_")})
        manifest_rows = []
        manifest = root / "sample_inputs" / "MANIFEST.csv"
        if manifest.is_file():
            lines = manifest.read_text(encoding="utf-8").splitlines()
            if lines[0] != "document_id,page_number,image_file,width_px,height_px":
                problems.append("MANIFEST.csv has an unexpected header (extra columns could expose more than intended)")
            manifest_rows = [l.split(",") for l in lines[1:] if l]
        request_pages = set()
        for d in docs:
            req_file = root / "sample_inputs" / d / "request.json"
            if not req_file.is_file():
                problems.append(f"{d}: request.json missing")
                continue
            req = json.loads(req_file.read_text(encoding="utf-8"))
            if req.get("document_id") != d:
                problems.append(f"{d}: request document_id differs from its folder name")
            for p in req.get("pages", []):
                request_pages.add((d, str(p["page_number"]), p["image_file"], str(p["image"]["width"]), str(p["image"]["height"])))
        if {tuple(r) for r in manifest_rows} != request_pages:
            problems.append("MANIFEST.csv and the request files do not describe the same pages")
        shipped_png = {r[len("sample_inputs/"):] for r in rel if r.endswith(".png")}
        if shipped_png != {row[2] for row in manifest_rows}:
            problems.append("the PNG files and MANIFEST.csv do not match")
        # byte-equality with the approved sources
        if compare_sources:
            for dest, src in FIXED_FILES.items():
                if (root / dest).is_file() and Path(src).is_file() and (root / dest).read_bytes() != Path(src).read_bytes():
                    problems.append(f"{dest} differs from its source ({src.name})")
        # the packaged validator works on its own against the packaged examples and every sample request
        script = str(root / "tools" / "ocr_handoff_validator.py")
        runs = [["--request", str(root / "examples" / "example_request.json"), "--response", str(root / "examples" / "example_response.json")]]
        runs += [["--request", str(root / "sample_inputs" / d / "request.json"), "--images-root", str(root / "sample_inputs")] for d in docs]
        for args in runs:
            out = subprocess.run([sys.executable, "-I", script, *args], capture_output=True, text=True, cwd=str(tmp))
            if out.returncode != 0:
                problems.append(f"packaged validator failed on {Path(args[1]).parent.name}: {out.stdout.strip()[:300]}")
        summary = {"files": len(rel), "sample_documents": len(docs), "sample_images": len(shipped_png),
                   "bytes_uncompressed": sum(i.file_size for i in infos), "zip_bytes": zip_path.stat().st_size,
                   "validator_runs": len(runs)}
        return {"ok": not problems, "problems": problems, "files": sorted(rel), "summary": summary}
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    parser = argparse.ArgumentParser(description="Build (or verify) the for_asmaa package.")
    parser.add_argument("--out-root", default=str(ROOT.parent), help="folder that will contain for_asmaa/ and for_asmaa.zip")
    parser.add_argument("--samples", default=str(DEFAULT_SAMPLES))
    parser.add_argument("--replace", action="store_true", help="replace a folder/zip that this tool built earlier")
    parser.add_argument("--verify-only", metavar="ZIP")
    args = parser.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if args.verify_only:
        result = verify(args.verify_only)
    else:
        try:
            built = build(args.out_root, args.samples, args.replace)
        except PackageError as exc:
            print(f"refused: {exc}")
            sys.exit(1)
        print(f"built {built['folder']} and {built['zip']} ({len(built['files'])} files)")
        result = verify(built["zip"])
    print(json.dumps(result["summary"], indent=2))
    for name in result["files"]:
        print("  ", name)
    if not result["ok"]:
        print("PROBLEMS:")
        for p in result["problems"]:
            print("  -", p)
        sys.exit(1)
    print("VERIFIED: allowlist, checksums, no forbidden text, PNG metadata, manifest, validator runs, source equality")


if __name__ == "__main__":
    main()
