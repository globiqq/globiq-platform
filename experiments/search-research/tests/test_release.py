import shutil
from pathlib import Path

import pytest

from globiq_search.release import (diff_hashes, lf_bytes, repo_file_hashes, resolve_release, sha256_lf, sha256_raw,
                                   verify_release)


def test_real_release_verifies(data_root, config):
    report = verify_release(data_root, config)
    assert report["all_passed"], report["failed_checks"]
    assert report["release_id"] == config["documented_release_id"]
    assert report["counts"]["products"] == 279 and report["counts"]["listings"] == 932
    assert report["pointer_sha256_lf"] == config["documented_pointer_sha256_lf"]


def test_lf_hash_differs_from_raw_hash_only_when_crlf_present(tmp_path):
    crlf, lf = tmp_path / "a.txt", tmp_path / "b.txt"
    crlf.write_bytes(b"x\r\ny\r\n")
    lf.write_bytes(b"x\ny\n")
    assert sha256_raw(crlf) != sha256_raw(lf) and sha256_lf(crlf) == sha256_lf(lf)
    assert lf_bytes(crlf) == b"x\ny\n"


def test_tampering_with_an_artifact_is_detected(data_root, config, tmp_path):
    for rel in ("data/synthetic", "schemas"):
        shutil.copytree(data_root / rel, tmp_path / rel)
    info = resolve_release(tmp_path, config)
    target = info["directory"] / "markets.json"
    data = target.read_bytes()
    target.write_bytes(data.replace(b"Bahamas", b"Bahamaz", 1))
    report = verify_release(tmp_path, config)
    assert not report["all_passed"]
    assert "artifact_hash_and_size[markets.json]" in report["failed_checks"]


def test_repo_hash_diff_helpers():
    before = {"a": "1", "b": "2"}
    after = {"a": "1", "b": "3", "c": "4"}
    assert diff_hashes(before, after) == {"added": ["c"], "removed": [], "modified": ["b"]}


def test_source_repository_unchanged_by_loading_and_verifying(data_root, config):
    release_dir = resolve_release(data_root, config)["directory"]
    before = {p.name: sha256_raw(p) for p in release_dir.iterdir()}
    verify_release(data_root, config)
    after = {p.name: sha256_raw(p) for p in release_dir.iterdir()}
    assert before == after
