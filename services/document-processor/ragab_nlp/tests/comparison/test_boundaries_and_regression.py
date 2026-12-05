"""Boundaries and regression safety (requirement 13): the comparison module must not change, import from the wrong direction, or reach beyond its scope.

* `stage_source_hashes.json` is a SHA-256 snapshot of every source, configuration, schema and model file of the seven existing stages (Intake ... Output) taken when Document Comparison 0.1 was
  completed. The test fails if any of them changes afterwards. When a stage is changed ON PURPOSE, review the change, then refresh the snapshot yourself:
      python ragab_nlp/tests/comparison/test_boundaries_and_regression.py --update
  (the snapshot cannot prove that nothing changed BEFORE it was taken; the implementation report states what that claim rests on).
* The seven stages' own tests are the real regression suite: python -m pytest ragab_nlp/tests -q -p no:cacheprovider --ignore=ragab_nlp/tests/comparison
"""
import sys

sys.dont_write_bytecode = True

import ast
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SNAPSHOT = HERE / "stage_source_hashes.json"
STAGE_DIRS = ("intake", "reading", "understanding", "extraction", "interpretation", "evidence", "output")
CONFIG_EXCLUDED = {"comparison_rules.json"}  # the ONLY new configuration file of this phase


def _sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def snapshot():
    files = {}
    for d in STAGE_DIRS:
        for p in sorted((ROOT / d).rglob("*")):
            if p.is_file() and "__pycache__" not in p.parts and p.suffix in (".py", ".json", ".joblib", ".md", ".txt"):
                files[p.relative_to(ROOT).as_posix()] = _sha(p)
    for p in sorted((ROOT / "config").glob("*.json")):
        if p.name not in CONFIG_EXCLUDED:
            files[p.relative_to(ROOT).as_posix()] = _sha(p)
    return files


def test_the_seven_stages_and_their_configuration_are_unchanged():
    want = json.loads(SNAPSHOT.read_text(encoding="utf-8"))["files"]
    got = snapshot()
    changed = sorted(f for f in want if f in got and want[f] != got[f])
    removed = sorted(f for f in want if f not in got)
    added = sorted(f for f in got if f not in want)
    assert not (changed or removed or added), "stage files differ from the snapshot. changed=%s removed=%s added=%s" % (changed[:5], removed[:5], added[:5])


def test_the_pair_catalogue_is_untouched_and_closed():
    cfg = json.loads((ROOT / "config" / "comparison_pairs.json").read_text(encoding="utf-8"))
    assert cfg["pairs_closed"] is True and len(cfg["pairs"]) == 5
    assert [p["id"] for p in cfg["pairs"]] == ["invoice_packing_slip", "invoice_shipping_order", "packing_slip_shipping_order", "credit_note_invoice", "grn_po"]
    assert "config/comparison_pairs.json" in json.loads(SNAPSHOT.read_text(encoding="utf-8"))["files"]  # covered by the unchanged-files snapshot


def test_classification_threshold_and_primary_method_are_unchanged():
    pol = json.loads((ROOT / "understanding" / "classification" / "ml" / "artifacts" / "primary" / "decision_policy.json").read_text(encoding="utf-8"))
    assert "0.26" in json.dumps(pol)


FORBIDDEN_IMPORTS = {"sklearn", "joblib", "numpy", "scipy", "torch", "tensorflow", "pymupdf", "fitz", "requests", "urllib", "http", "socket", "django", "rest_framework", "pandas"}
STAGE_MODULES = {"intake_stage", "reading_stage", "evidence_stage", "evidence_render", "extraction_stage", "interpretation_stage", "understanding_stage", "ml_type_resolver"}


def _imports(path):
    tree = ast.parse(path.read_text(encoding="utf-8"))
    out = set()
    for n in ast.walk(tree):
        if isinstance(n, ast.Import):
            out |= {a.name.split(".")[0] for a in n.names}
        elif isinstance(n, ast.ImportFrom) and n.module:
            out.add(n.module.split(".")[0])
    return out


def test_comparison_code_uses_no_ml_pdf_network_or_backend_library():
    bad = {}
    for p in (ROOT / "comparison").rglob("*.py"):
        hit = _imports(p) & FORBIDDEN_IMPORTS
        if hit:
            bad[p.name] = hit
    assert not bad, bad


def test_comparison_reads_only_stage_07_output_not_earlier_stage_code():
    for p in (ROOT / "comparison").rglob("*.py"):
        assert not (_imports(p) & (STAGE_MODULES - {"evidence_stage"})), p.name
    # the only stage code used is Stage 07's own verifier (and, through it, Stage 06's resolver): read-only reuse
    users = [p.name for p in (ROOT / "comparison").rglob("*.py") if {"output_stage"} & _imports(p)]
    assert users == ["input_validation.py"]


def test_stage_code_never_imports_the_comparison_package():
    for d in STAGE_DIRS:
        for p in (ROOT / d).rglob("*.py"):
            if "__pycache__" in p.parts:
                continue
            assert "comparison" not in _imports(p), p


def test_comparison_package_is_laid_out_after_the_stages_with_one_responsibility_per_folder():
    for sub in ("contracts", "models", "pairing", "normalization", "rules", "engine", "validation", "reporting"):
        d = ROOT / "comparison" / sub
        assert d.is_dir() and any(d.iterdir()), sub
    assert not (ROOT / "comparison" / "pdfs").exists()  # no fixtures or generated results among the source code
    assert not list((ROOT / "comparison").rglob("*.pdf")) and not list((ROOT / "comparison").rglob("*_result*.json"))


def test_no_forbidden_decision_words_in_the_rule_catalogue():
    text = (ROOT / "config" / "comparison_rules.json").read_text(encoding="utf-8").lower()
    for word in ('"approved"', '"verified"', '"certified"'):
        assert word not in text


if __name__ == "__main__":
    if "--update" in sys.argv:
        SNAPSHOT.write_text(json.dumps({"description": "SHA-256 of every file of the seven NLP stages and their configuration when Document Comparison 0.1 was completed. See test_boundaries_and_regression.py.",
                                        "files": snapshot()}, indent=1, sort_keys=True) + "\n", encoding="utf-8")
        print("snapshot written: %d files" % len(snapshot()))
    else:
        print("run with --update to refresh the snapshot, or with pytest to check it")
