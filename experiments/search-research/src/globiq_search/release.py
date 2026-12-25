"""Read-only resolution, fingerprinting and independent validation of the immutable marketplace release.

Why this module exists
----------------------
The data repository ships ``python -m src.synthetic.marketplace_release validate``. That command also
re-verifies upstream Trade Intelligence inputs that are git-ignored (``data/processed``) and it compares raw
bytes against hashes that were produced with LF line endings. On a Windows checkout with
``core.autocrlf=true`` the working-tree bytes differ, so the official command cannot run here. This module
re-implements the checks that matter for a *consumer* of the release (pointer, manifest, per-artifact
SHA-256/size, JSON Schema, counts) and reports raw-byte and LF-normalized results separately. It never
writes to the data repository.
"""
from __future__ import annotations

import hashlib
import json
import subprocess
from pathlib import Path

from jsonschema import Draft202012Validator
from referencing import Registry, Resource

MODULES = ("markets", "products", "companies", "company_roles", "company_products",
           "listings", "rfqs", "offers", "identity_registries", "planning_mappings")

STAGE_SCHEMAS = {
    "company": "schemas/company_stage.proposed.schema.json",
    "listing": "schemas/listing_stage.execution.v1.2.schema.json",
    "quote": "schemas/rfq_offer_stage.execution.v1.schema.json",
    "rfq": "schemas/rfq.execution.v1.schema.json",
    "offer": "schemas/offer.execution.v1.schema.json",
}
MODULE_SCHEMA = "schemas/marketplace_release_artifacts.v1.schema.json"
VALIDATION_SCHEMA = "schemas/marketplace_release_validation.v1.schema.json"
MANIFEST_SCHEMA = "schemas/marketplace_release_manifest.v1.schema.json"


# --------------------------------------------------------------------------- hashing
def sha256_raw(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def lf_bytes(path: Path) -> bytes:
    """File bytes with CRLF folded to LF (the form in which the release hashes were produced)."""
    return Path(path).read_bytes().replace(b"\r\n", b"\n")


def sha256_lf(path: Path) -> str:
    return hashlib.sha256(lf_bytes(path)).hexdigest()


def repo_file_hashes(data_root: Path) -> dict[str, str]:
    """SHA-256 of every file in the data repository except .git and bytecode caches (read-only)."""
    data_root = Path(data_root)
    out = {}
    for path in sorted(data_root.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(data_root).as_posix()
        if rel.startswith(".git/") or "__pycache__" in rel:
            continue
        out[rel] = sha256_raw(path)
    return out


def diff_hashes(before: dict[str, str], after: dict[str, str]) -> dict[str, list[str]]:
    return {
        "added": sorted(set(after) - set(before)),
        "removed": sorted(set(before) - set(after)),
        "modified": sorted(k for k in set(before) & set(after) if before[k] != after[k]),
    }


# --------------------------------------------------------------------------- git (read-only)
def _git(data_root: Path, *args: str) -> str:
    result = subprocess.run(["git", "--no-optional-locks", "-C", str(data_root), *args],
                            capture_output=True, text=True, encoding="utf-8", errors="replace", check=False)
    return result.stdout.strip() if result.returncode == 0 else f"<git error: {result.stderr.strip()}>"


def git_info(data_root: Path) -> dict:
    return {
        "head": _git(data_root, "rev-parse", "HEAD"),
        "branch": _git(data_root, "rev-parse", "--abbrev-ref", "HEAD"),
        "remote_origin": _git(data_root, "config", "--get", "remote.origin.url"),
        "core_autocrlf": _git(data_root, "config", "--get", "core.autocrlf"),
        "status_porcelain": [line for line in _git(data_root, "status", "--porcelain").splitlines() if line],
    }


# --------------------------------------------------------------------------- release resolution
def read_json(path: Path):
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)


def resolve_release(data_root: Path, config: dict) -> dict:
    data_root = Path(data_root)
    pointer_path = data_root / config["release_pointer"]
    pointer = read_json(pointer_path)
    directory = data_root / pointer["artifact_directory"]
    return {"pointer_path": pointer_path, "pointer": pointer, "directory": directory,
            "release_id": pointer["release_id"], "manifest_path": directory / "marketplace_release_manifest.json"}


def build_schema_validators(data_root: Path):
    """Offline JSON Schema validators for the ten modules (mirrors the data repository's own registry)."""
    data_root = Path(data_root)
    documents = []
    for key, rel in STAGE_SCHEMAS.items():
        doc = read_json(data_root / rel)
        doc.setdefault("$id", f"urn:globiq:canonical:{key}")
        documents.append(doc)
    local = [read_json(data_root / rel) for rel in (MODULE_SCHEMA, VALIDATION_SCHEMA, MANIFEST_SCHEMA)]
    documents.extend(local)
    for doc in documents:
        Draft202012Validator.check_schema(doc)
    registry = Registry().with_resources((doc["$id"], Resource.from_contents(doc)) for doc in documents)
    registry = registry.with_resource("urn:globiq:canonical:quote", Resource.from_contents(documents[2]))
    module = local[0]
    return {name: Draft202012Validator({"$ref": module["$id"] + "#/$defs/" + name}, registry=registry)
            for name in MODULES}


def _check(checks: list, name: str, passed: bool, detail: str = "") -> None:
    checks.append({"check": name, "passed": bool(passed), "detail": detail})


def verify_release(data_root: Path, config: dict, *, validate_schema: bool = True) -> dict:
    """Independent consumer-side verification. Returns a JSON-serialisable report (never raises on mismatch)."""
    data_root = Path(data_root)
    info = resolve_release(data_root, config)
    pointer, directory = info["pointer"], info["directory"]
    checks: list[dict] = []

    _check(checks, "pointer_release_id_matches_documented", pointer["release_id"] == config["documented_release_id"],
           pointer["release_id"])
    _check(checks, "artifact_directory_is_release_id", directory.name == pointer["release_id"], directory.name)
    _check(checks, "fingerprint_suffix_matches_release_id",
           pointer["deterministic_content_fingerprint"].split(":")[1] == pointer["release_id"].split("-")[1],
           pointer["deterministic_content_fingerprint"])
    _check(checks, "release_flags",
           pointer["is_synthetic"] is True and pointer["status"] == "validated" and pointer["fixture_only"] is False
           and pointer["full_marketplace_release"] is True and pointer["backend_importable"] is False
           and pointer["public_deployment"] is False,
           "synthetic, validated, not fixture, not backend-importable, not public")

    pointer_lf, manifest_lf = sha256_lf(info["pointer_path"]), sha256_lf(info["manifest_path"])
    _check(checks, "pointer_sha256_lf_matches_documented", pointer_lf == config["documented_pointer_sha256_lf"], pointer_lf)
    _check(checks, "pointer_equals_immutable_manifest_lf", pointer_lf == manifest_lf, f"{pointer_lf} vs {manifest_lf}")

    artifact_rows = []
    for name, stamp in pointer["artifacts"].items():
        path = directory / name
        exists = path.is_file()
        lf = sha256_lf(path) if exists else None
        raw = sha256_raw(path) if exists else None
        size_lf = len(lf_bytes(path)) if exists else None
        row = {"artifact": name, "exists": exists, "expected_sha256": stamp["sha256"], "sha256_lf": lf,
               "sha256_raw": raw, "lf_hash_matches": lf == stamp["sha256"], "raw_hash_matches": raw == stamp["sha256"],
               "expected_size": stamp["size_bytes"], "size_lf": size_lf,
               "size_matches_lf": size_lf == stamp["size_bytes"]}
        artifact_rows.append(row)
        _check(checks, f"artifact_hash_and_size[{name}]", exists and row["lf_hash_matches"] and row["size_matches_lf"],
               f"lf_hash={row['lf_hash_matches']} raw_hash={row['raw_hash_matches']} size_lf={row['size_matches_lf']}")

    records = {}
    envelope_ok = True
    for module in MODULES:
        doc = read_json(directory / f"{module}.json")
        records[module] = doc["records"]
        envelope_ok &= (doc.get("artifact") == module and doc.get("fixture_only") is False
                        and doc.get("population_id") == pointer["population_id"] and doc.get("schema_version") == "1.0.0")
    _check(checks, "module_envelopes", envelope_ok, "artifact name, population_id, fixture_only=false, schema 1.0.0")

    if validate_schema:
        validators = build_schema_validators(data_root)
        for module in MODULES:
            doc = read_json(directory / f"{module}.json")
            errors = list(validators[module].iter_errors(doc))
            _check(checks, f"json_schema[{module}]", not errors, f"{len(errors)} error(s)" + (f": {errors[0].message[:120]}" if errors else ""))

    counts = {m: len(records[m]) for m in ("products", "companies", "listings", "markets", "company_roles",
                                            "company_products", "rfqs", "offers")}
    for key, expected in config["expected_counts"].items():
        _check(checks, f"count[{key}]", counts[key] == expected, f"{counts[key]} (expected {expected})")
    statuses: dict[str, int] = {}
    for listing in records["listings"]:
        statuses[listing["status"]] = statuses.get(listing["status"], 0) + 1
    _check(checks, "listing_status_distribution", statuses == config["expected_listing_status"], json.dumps(statuses, sort_keys=True))

    fingerprint_input = json.dumps({"pointer_sha256_lf": pointer_lf,
                                    "artifacts": {r["artifact"]: r["sha256_lf"] for r in artifact_rows}},
                                   sort_keys=True).encode()
    research_fingerprint = "sha256:" + hashlib.sha256(fingerprint_input).hexdigest()

    return {
        "release_id": pointer["release_id"],
        "population_id": pointer["population_id"],
        "pointer_sha256_lf": pointer_lf,
        "pointer_sha256_raw": sha256_raw(info["pointer_path"]),
        "deterministic_content_fingerprint": pointer["deterministic_content_fingerprint"],
        "approval_package_fingerprint": pointer["approval_package_fingerprint"],
        "research_release_fingerprint": research_fingerprint,
        "counts": counts,
        "listing_status": statuses,
        "artifacts": artifact_rows,
        "checks": checks,
        "all_passed": all(c["passed"] for c in checks),
        "failed_checks": [c["check"] for c in checks if not c["passed"]],
    }
