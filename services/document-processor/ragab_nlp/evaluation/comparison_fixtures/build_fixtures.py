"""Build the SYNTHETIC comparison fixtures: PDFs and one manifest per case.

Writes (never into source-code folders, never over historical audit samples or earlier NLP results):
    evaluation/comparison_fixtures/pdfs/<doc id>.pdf               deterministic PDFs (same specification -> same bytes)
    evaluation/comparison_fixtures/manifests/<case id>.json        relationship declaration + intended result + SHA-256 of both PDFs
    evaluation/comparison_fixtures/manifests/FIXTURE_INDEX.json    list of every case, document and digest

Run (from the project root):
    python evaluation/comparison_fixtures/build_fixtures.py            # builds what is missing, REFUSES to overwrite a PDF whose bytes would change
    python evaluation/comparison_fixtures/build_fixtures.py --check    # rebuilds in memory and verifies the committed PDFs are byte-identical
"""
import sys

sys.dont_write_bytecode = True

import argparse
import hashlib
import json
import shutil
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import fixture_catalog as FC  # noqa: E402
import fixture_pdf_builder as PB  # noqa: E402

PDFS = HERE / "pdfs"
MANIFESTS = HERE / "manifests"
REFUSED_SRC = ROOT / "evaluation" / "manual_review" / "demo_pdfs" / "demo_D_safe_refusal.pdf"
REFUSED_ID = "REFUSED_DEMO_D"


def sha256_file(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def render_all(target):
    target.mkdir(parents=True, exist_ok=True)
    out = {}
    for doc_id, (dtype, make) in FC.DOCUMENTS.items():
        PB.render(make(), str(target / (doc_id + ".pdf")))
        out[doc_id] = dtype
    shutil.copyfile(REFUSED_SRC, target / (REFUSED_ID + ".pdf"))
    out[REFUSED_ID] = "non_trade_document (existing safe-refusal demo PDF, copied unchanged)"
    return out


def doc_record(doc_id, role, types):
    p = PDFS / (doc_id + ".pdf")
    return {"role": role, "doc_id": doc_id, "file": "pdfs/%s.pdf" % doc_id, "sha256": sha256_file(p), "bytes": p.stat().st_size, "intended_document_type": types[doc_id], "synthetic": True}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    if args.check:
        with tempfile.TemporaryDirectory(prefix="cmp_fixture_check_") as tmp:
            render_all(Path(tmp))
            bad = [d for d in FC.DOCUMENTS if not (PDFS / (d + ".pdf")).exists() or sha256_file(PDFS / (d + ".pdf")) != sha256_file(Path(tmp) / (d + ".pdf"))]
        print("fixture PDFs byte-identical to a fresh rendering: %s" % ("YES (%d files)" % len(FC.DOCUMENTS) if not bad else "NO: " + ", ".join(bad)))
        return 1 if bad else 0
    PDFS.mkdir(exist_ok=True)
    MANIFESTS.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="cmp_fixture_build_") as tmp:
        types = render_all(Path(tmp))
        for doc_id in types:
            new, old = Path(tmp) / (doc_id + ".pdf"), PDFS / (doc_id + ".pdf")
            if old.exists() and sha256_file(old) != sha256_file(new):
                print("REFUSED: %s would change its bytes (an earlier fixture is never overwritten). Delete it yourself if that is intended." % old.name)
                return 1
            if not old.exists():
                shutil.copyfile(new, old)
    index = []
    for c in FC.CASES:
        rel = ({"mode": "synthetic_fixture_assumed", "statement": "The fixture author declares these SYNTHETIC documents to be one test transaction (trusted test-fixture assumption). "
                "This is NOT proof that their contents match; the engine still compares the extracted values."} if c["relationship"] == "fixture" else
               {"mode": "unresolved", "statement": "No relationship is declared for this case on purpose."})
        manifest = {"manifest_version": "1.0", "fixture_id": "cmp-fixtures-0.1", "case_id": c["case_id"], "synthetic": True, "pair_id": c["pair_id"], "intent": c["intent"], "tags": c["tags"],
                    "relationship": rel, "documents": [doc_record(c["A"], "first", types), doc_record(c["B"], "second", types)], "expected": c["expected"],
                    "expected_note": "INTENDED result written before running anything; run_comparison_cases.py reports every difference from what the engine really returned."}
        (MANIFESTS / (c["case_id"] + ".json")).write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        index.append({"case_id": c["case_id"], "pair_id": c["pair_id"], "relationship": c["relationship"], "documents": [d["doc_id"] for d in manifest["documents"]], "sha256": [d["sha256"] for d in manifest["documents"]], "tags": c["tags"]})
    (MANIFESTS / "FIXTURE_INDEX.json").write_text(json.dumps({"fixture_id": "cmp-fixtures-0.1", "synthetic": True, "documents": {d: sha256_file(PDFS / (d + ".pdf")) for d in types}, "cases": index}, indent=2) + "\n", encoding="utf-8")
    print("built %d documents and %d case manifests under %s" % (len(types), len(FC.CASES), HERE))
    return 0


if __name__ == "__main__":
    sys.exit(main())
