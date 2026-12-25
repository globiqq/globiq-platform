"""Integrity of the saved Wave-1 artifacts (skipped when notebooks have not been executed yet)."""
import hashlib
import json

import pytest

from globiq_search import config as cfg
from globiq_search import evalset as E

EVAL = cfg.ARTIFACTS / "evaluation"
PROJ = cfg.ARTIFACTS / "projections"
LEX = cfg.ARTIFACTS / "lexical"
pytestmark = pytest.mark.skipif(not (EVAL / "evaluation_manifest.json").exists(), reason="notebooks not executed")


def test_projection_manifest_matches_files():
    manifest = json.loads((PROJ / "projection_manifest.json").read_text(encoding="utf-8"))
    for grain, meta in manifest["projections"].items():
        assert hashlib.sha256((PROJ / meta["file"]).read_bytes()).hexdigest() == meta["sha256"], grain


def test_evaluation_manifest_matches_files_and_fingerprint(drafted, config):
    manifest = json.loads((EVAL / "evaluation_manifest.json").read_text(encoding="utf-8"))
    for name, digest in manifest["files"].items():
        assert hashlib.sha256((EVAL / name).read_bytes()).hexdigest() == digest, name
    queries, qrels = drafted
    release_fp = json.loads((cfg.ARTIFACTS / "release" / "release_fingerprint.json").read_text(encoding="utf-8"))["research_release_fingerprint"]
    assert E.dataset_fingerprint(queries, qrels, release_fp) == manifest["dataset_fingerprint"]
    assert manifest["judgment_status"] == "provisional_generated" and manifest["test_set_frozen"] is False


def test_dev_and_test_files_are_disjoint_by_query_and_family():
    dev, test = cfg.read_jsonl(EVAL / "queries_dev.jsonl"), cfg.read_jsonl(EVAL / "queries_test.jsonl")
    assert not {q["query_id"] for q in dev} & {q["query_id"] for q in test}
    assert not {q["family"] for q in dev} & {q["family"] for q in test}
    assert {q["split"] for q in dev} == {"dev"} and {q["split"] for q in test} == {"test"}
    qd, qt = cfg.read_jsonl(EVAL / "qrels_dev.jsonl"), cfg.read_jsonl(EVAL / "qrels_test.jsonl")
    assert {r["query_id"] for r in qd} <= {q["query_id"] for q in dev}
    assert {r["query_id"] for r in qt} <= {q["query_id"] for q in test}


def test_no_owner_approval_was_fabricated():
    assert not (EVAL / "approval.json").exists()
    assert (EVAL / "approval.template.json").exists()


@pytest.mark.skipif(not (LEX / "frozen_lexical_config.json").exists(), reason="notebook 03 not executed")
def test_frozen_config_records_pending_held_out_and_matches_dataset():
    frozen = json.loads((LEX / "frozen_lexical_config.json").read_text(encoding="utf-8"))
    manifest = json.loads((EVAL / "evaluation_manifest.json").read_text(encoding="utf-8"))
    assert frozen["dataset_fingerprint"] == manifest["dataset_fingerprint"]
    assert frozen["qrels_approved_by_owner"] is False and "PENDING" in frozen["held_out_status"]
    assert not list(LEX.glob("*test*metrics*"))        # no held-out metrics were produced
