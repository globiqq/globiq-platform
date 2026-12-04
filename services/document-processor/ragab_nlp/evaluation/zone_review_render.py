"""Render selected text-based PDFs with the zones and label matches drawn on top, for MANUAL review (Phase 1.1).

Not an automated test: it produces PNG images that a person looks at to judge whether zone detection (U2) and label
matching (U3) did sensible things. Findings are written down separately (evaluation/results/manual_review_zones_labels.md).

  colours : red = title region | blue = above_table | green = table | orange = below_table | grey = body |
            purple = footer | magenta = page_marker | yellow = repeated (page furniture)
  text    : the label id of every label match, next to its block

Documents come from the Reading cache in the OS temp folder and their PDFs from the Intake folder there
(<temp>/ragab_nlp_intake/<document_id>.pdf); nothing is downloaded. Images are written to --out-dir (outside the project).

Run (from the project root):
    python ragab_nlp/evaluation/zone_review_render.py --out-dir <folder for the PNG files>
"""
import sys

sys.dont_write_bytecode = True

import argparse
import json
import tempfile
from pathlib import Path

import pymupdf

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "intake"))
sys.path.insert(0, str(ROOT / "reading"))
sys.path.insert(0, str(ROOT / "understanding"))
import classification_eval as CE  # noqa: E402
import pipeline  # noqa: E402

COLOURS = {"table": (0.1, 0.6, 0.1), "above_table": (0.1, 0.2, 0.9), "below_table": (0.95, 0.5, 0.0), "body": (0.5, 0.5, 0.5),
           "footer": (0.5, 0.1, 0.6), "page_marker": (0.9, 0.1, 0.8), "repeated": (0.85, 0.75, 0.0)}
TITLE = (0.9, 0.05, 0.05)

# (type, language hint or None, minimum pages, preferred cache file stem or None): a spread of types, languages and layouts
SELECTION = [("invoice", "en", 1, None), ("invoice", "fr", 1, None), ("account_statement", "en", 2, None),
             ("account_statement", None, 1, "train__account_statement__487"), ("inventory_report", "fr", 2, None),
             ("receipt", "fr", 2, None), ("goods_received_note", "fr", 1, None), ("packing_slip", "en", 1, None),
             ("quote", "fr", 1, None), ("purchase_order", "fr", 1, None), ("shipping_order", "en", 1, None),
             ("credit_note", "en", 1, None), ("work_order", "en", 1, None), ("employment_certificate", "fr", 1, None)]


def pick(cfg):
    chosen, used = [], set()
    files = sorted(CE.CACHE.glob("*.json"))
    for label, lang, pages, stem in SELECTION:
        for f in files:
            t = f.stem.split("__")[1]
            if t != label or f.stem in used or (stem and f.stem != stem):
                continue
            rd = json.loads(f.read_text(encoding="utf-8"))
            pdf = Path(tempfile.gettempdir()) / "ragab_nlp_intake" / f"{rd['document_id']}.pdf"
            if not pdf.exists() or rd.get("page_count", 0) < pages:
                continue
            res = pipeline.understand(rd, cfg)
            if lang and res["language"]["hint"] != lang:
                continue
            used.add(f.stem)
            chosen.append((f.stem, rd, res, pdf))
            break
    return chosen


def render(stem, reading, result, pdf, out_dir):
    doc = pymupdf.open(pdf)
    paths = []
    for pr in result["pages"][:2]:
        page = doc[pr["page_number"] - 1]
        rb = {p["page_number"]: p for p in reading["pages"]}[pr["page_number"]]
        zones = {z["block_order"]: z for z in pr["zones"]}
        labels = {}
        for m in pr["label_matches"]:
            labels.setdefault(m["block_order"], []).append(m["label_id"])
        for t in rb.get("tables", []):
            page.draw_rect(pymupdf.Rect(t["bbox"]), color=(0.1, 0.6, 0.1), width=1.5, dashes="[3 3] 0")
        for b in rb["blocks"]:
            z = zones.get(b["order"])
            if not z:
                continue
            colour = TITLE if z["title_region"] else COLOURS[z["zone"]]
            r = pymupdf.Rect(b["bbox"])
            page.draw_rect(r, color=colour, width=1.8 if z["title_region"] else 0.8)
            tag = z["zone"] + ("+TITLE" if z["title_region"] else "") + (" | " + ",".join(labels[b["order"]]) if b["order"] in labels else "")
            page.insert_text((r.x0, max(r.y0 - 1.5, 7)), tag, fontsize=5.5, color=colour)
        out = Path(out_dir) / f"{stem}_p{pr['page_number']}.png"
        page.get_pixmap(matrix=pymupdf.Matrix(1.6, 1.6)).save(str(out))
        paths.append(out)
    return paths


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out-dir", required=True)
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    Path(args.out_dir).mkdir(parents=True, exist_ok=True)
    cfg = pipeline.load_config(type_method="rules_baseline")
    for stem, reading, result, pdf in pick(cfg):
        tr = result["type_resolution"]
        for p in render(stem, reading, result, pdf, args.out_dir):
            print(p, "|", stem, "| answer:", tr["detected_type"] or "unresolved", "| language:", result["language"]["hint"])


if __name__ == "__main__":
    main()
