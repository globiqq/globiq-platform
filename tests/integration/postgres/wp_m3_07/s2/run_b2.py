"""B2 ScopeReviewCoverage on a run-owned PostgreSQL 17.11 database."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

HERE = Path(__file__).resolve().parent.parent
sys.path.append(str(HERE))
from run import exercise, identity_runner
from wp_m2_01 import IMAGE, ProofError, docker, lifecycle, need, verify_environment

SCOPE = "WP-M3-07_S2_DISPOSABLE_POSTGRESQL_TEST_ONLY"
INVENTORY = "09fd34dd86d3aca94b5e7b9cbd2251373146e226e21fd8375a641606f2bd4b10"
ATTESTATION = "67c4d590e2b883e98e822f0c13e4953e5996f207e9557f2002de38c20aa1d2da"


def verify(path, expected):
    raw = path.read_bytes()
    need(sha256(raw).hexdigest() == expected, f"Changed pinned bytes: {path.name}")
    return raw


def qualified_inputs():
    root = identity_runner.ROOT
    docs = root / "docs/10-backend-implementation/source-of-truth"
    ledger = (docs / "APPROVAL_LEDGER.md").read_text(encoding="utf-8").splitlines()
    rows = {row.split(" | ")[0][2:]: row for row in ledger if row.startswith("| L-05")}
    qualification = (docs / "WP-M3-07_S2_GQ02_QUALIFICATION_L-050.md").read_text(encoding="utf-8")
    attestation = verify(docs / "WP-M3-07_MAPPING_ATTESTATION_S2_R1_L-051.md", ATTESTATION).decode()
    need(ATTESTATION in rows.get("L-051", "") and SCOPE in rows.get("L-050", "")
         and SCOPE in attestation and "FOUNDER_MAPPING_ATTESTATION_APPROVED_FOR_SYNTHETIC_TEST_ONLY" in attestation,
         "Missing qualified S2 authority")
    directory = HERE / "fixtures/s2"
    inv = json.loads(verify(directory / "fixture_inventory_s2.json", INVENTORY))
    inputs = {}
    for row in inv["fixtures"]:
        path, fid, digest = (row[k] for k in ("path", "fixture_id", "sha256"))
        need(all(k in qualification and k in rows["L-050"] for k in (path, fid, digest)),
             "Missing L-050 fixture binding")
        fixture = json.loads(verify(directory / path, digest))
        need(fixture["fixture_id"] == fid and fixture["requested_qualification"] == SCOPE
             and fixture["source_dependencies"] == inv["source_fixture_dependencies"], "Unbound S2 fixture")
        for dep in row["b1_dependencies"]:
            need(json.loads(verify(directory / dep["path"], dep["sha256"]))["fixture_id"] == dep["fixture_id"],
                 "S2 cross-fixture ID mismatch")
        inputs[Path(path).stem] = fixture
    need(set(inputs) == {"shipment_line_mapping", "scope_review_evidence", "maker_review_authority",
                         "o35_pair_coverage", "link_authority"}, "Unexpected S2 fixture set")
    l018 = (root / "tests/fixtures/synthetic/invoice_pl/FIXTURE_INVENTORY.csv").read_text(encoding="utf8")
    for pin in inv["source_fixture_dependencies"] + inv["reference_oracles"]:
        path, digest = pin["git_path"], pin["sha256"]
        verify(root / path, digest)
        need(any(path in line and digest in line and "L-018" in line for line in l018.splitlines()),
             "Missing L-018 pin")
    draft = inv["draft_attestation"]
    verify(root / draft["git_path"], draft["sha256"])
    mapping = inputs["shipment_line_mapping"]
    map_hash = sha256((directory / "shipment_line_mapping.json").read_bytes()).hexdigest()
    need(all(s in attestation for s in (map_hash, mapping["mapping_ref"], mapping["attestation_ref"],
         *(mapping["scope"][key] for key in ("shipment_ref", "lot_ref", "invoice_line_ref", "packing_line_ref")))),
         "Attestation does not bind Mapping B")
    for bind in mapping["source_side_bindings"]:
        need(all(x in attestation for x in (bind["source_version_ref"], bind["source_sha256"], *bind["selectors"])),
             "Attestation does not bind the exact mapped endpoint")
    print(json.dumps({"image": IMAGE, "inventory_sha256": INVENTORY, "attestation_sha256": ATTESTATION,
                      "fixture_sha256": {row["fixture_id"]: row["sha256"] for row in inv["fixtures"]}}), flush=True)
    return inputs


def configure_suite(adapters, inputs):
    from globiq.capabilities.trade_execution.documents import staging
    from globiq.platform.authorization import scope_review_authority as auth
    from s2_cases import ScopeReviewS2Cases

    directory = HERE / "fixtures/s2"
    mapping = inputs["shipment_line_mapping"]
    fixtures, lines = {}, {}
    for pin, bind in zip(mapping["source_dependencies"], mapping["source_side_bindings"], strict=True):
        fixture_id = pin["fixture_id"].removesuffix("-content")
        need(fixture_id not in staging.EXTRACTION_FIXTURES, "S2 must remain absent from committed intake scope")
        raw = verify(identity_runner.ROOT / pin["git_path"], bind["source_sha256"])
        fixtures[fixture_id] = staging.Fixture(pin["family"], pin["version_number"], len(raw), pin["sha256"])
        lines[fixture_id] = bind["line_ref"]
    need(set(fixtures) == {"IV-03", "PV-03"}, "Unexpected S2 scope")
    adapters.enter_context(patch.dict(staging.EXTRACTION_FIXTURES, fixtures))
    adapters.enter_context(patch.multiple(
        auth, ENDPOINT_LINES=lines, ATTESTATION_REF=mapping["attestation_ref"], ATTESTATION_DIGEST=ATTESTATION,
        MAPPING_DIGEST=sha256((directory / "shipment_line_mapping.json").read_bytes()).hexdigest(),
        EVIDENCE_DIGEST=sha256((directory / "scope_review_evidence.json").read_bytes()).hexdigest(),
    ))
    return ScopeReviewS2Cases


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-id", required=True)
    args = parser.parse_args()
    try:
        verify_environment(args.run_id)
        inputs = qualified_inputs()
    except (ProofError, OSError, ValueError, KeyError) as exc:
        print(f"Blocked S2 inputs or environment: {exc}", flush=True)
        return 2

    def proof(cluster):
        with TemporaryDirectory(prefix="wp-m3-07-b2-s2-") as directory:
            root = Path(directory)
            try:
                exercise(cluster, root, inputs, configure_suite=configure_suite)
            finally:
                root.chmod(0o700)

    docker("pull", IMAGE, timeout=180)
    errors = lifecycle(args.run_id, proof)
    print(json.dumps({"wp": "WP-M3-07 B2 S2", "cleanup_and_run_errors": errors}), flush=True)
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main())
