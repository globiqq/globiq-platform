"""BE-M06 WP-M3-07 prerequisite on the existing disposable PostgreSQL runner."""

import argparse
from contextlib import ExitStack
from hashlib import sha256
import importlib
from importlib.metadata import version
from importlib.util import module_from_spec, spec_from_file_location
import json
import os
from pathlib import Path
import secrets
import sys
from tempfile import TemporaryDirectory
import unittest


HERE = Path(__file__).resolve().parent
spec = spec_from_file_location("wp_m3_05_runner", HERE.parent / "wp_m3_05/run.py")
extraction_runner = module_from_spec(spec)
spec.loader.exec_module(extraction_runner)
identity_runner = extraction_runner.identity_runner

from wp_m2_01 import IMAGE, MIGRATOR, RUNNER, ProofError, docker, lifecycle, need, verify_environment

PREDECESSOR = "0012_field_review"
TABLES = ("identity_scopereviewcoverage", "identity_scopereviewfielddecision")
SCOPE = "WP-M3-07_DISPOSABLE_POSTGRESQL_TEST_ONLY"
INVENTORY = "71295b5bbac07d3fe5642825cf1e20f352f837adf83bf6cd49068530ed1aefe3"
ATTESTATION = "5c925c32f82f66f4c072d62a29691e4dde3f9ebff70c4d2c25ae266723ac6ce6"


def qualified_inputs():
    root = identity_runner.ROOT
    docs = root / "docs/10-backend-implementation/source-of-truth"
    attestation = (docs / "WP-M3-07_MAPPING_ATTESTATION_R1.md").read_bytes()
    need(sha256(attestation).hexdigest() == ATTESTATION, "Mapping attestation bytes changed")
    history = (docs / "APPROVAL_LEDGER.md").read_text(encoding="utf-8").splitlines()
    rows = {line.split(" | ", 1)[0][2:]: line for line in history if line.startswith("| L-04")}
    inv_raw = (HERE / "fixture_inventory.json").read_bytes()
    need(sha256(inv_raw).hexdigest() == INVENTORY, "L-041 inventory bytes changed")
    inventory = json.loads(inv_raw)["fixtures"]
    need(len(inventory) == 5, "Unexpected number of GQ-02 fixtures")
    inputs = {}
    for row in inventory:
        path = row["path"]
        raw = (HERE / path).read_bytes()
        need(row["requested_qualification"] == SCOPE
             and sha256(raw).hexdigest() == row["sha256"]
             and all(row[k] in rows.get("L-041", "") for k in ("path", "fixture_id", "sha256")),
             "L-041 fixture pin missing or changed")
        f = json.loads(raw)
        need(f["fixture_id"] == row["fixture_id"] and f["requested_qualification"] == SCOPE
             and f["origin"] == "FIRST_PARTY_HAND_AUTHORED_FICTIONAL", "Fixture identity or scope mismatch")
        for dependency in row["b1_dependencies"]:
            need(sha256((HERE / dependency["path"]).read_bytes()).hexdigest() == dependency["sha256"],
                 "Cross-fixture evidence mismatch")
        inputs[Path(path).stem] = f
    m = inputs["shipment_line_mapping"]
    m_hash = sha256((HERE / "fixtures/shipment_line_mapping.json").read_bytes()).hexdigest()
    need(all(s in rows.get("L-042", "") for s in (
        "syn-m307-mapping-attestation-r1", ATTESTATION, m_hash, SCOPE,
    )) and "BE-M06" in rows.get("L-043", ""), "Separate mapping or scope review authorization missing")
    need(all(x.encode() in attestation for x in (
        "syn-m307-mapping-attestation-r1", m_hash, SCOPE, m["mapping_ref"], *(
            m["scope"][k] for k in ("shipment_ref", "lot_ref", "invoice_line_ref", "packing_line_ref")
        ),
    )), "Mapping attestation does not bind the fixture")
    for endpoint in m["source_side_bindings"]:
        need(all(x.encode() in attestation for x in (
            endpoint["source_version_ref"], endpoint["source_sha256"], *endpoint["selectors"],
        )), "Mapping attestation does not bind the exact endpoint")
    print(json.dumps({"image": IMAGE, "django": version("Django"), "psycopg": version("psycopg"),
                      "attestation_sha256": ATTESTATION,
                      "fixture_sha256": {x["fixture_id"]: x["sha256"] for x in inventory}}), flush=True)
    return inputs


def exercise(cluster, root, inputs, *, configure_suite=None):
    import django
    from django.conf import settings

    cluster.provision()
    cluster.verify_receipt(cluster.receipt)
    migrator, endpoint = identity_runner.database_for(cluster, MIGRATOR)
    runtime, runtime_endpoint = identity_runner.database_for(cluster, RUNNER)
    os.environ["GLOBIQ_SECRET_KEY"] = secrets.token_urlsafe(64)
    config = importlib.import_module("globiq.config.settings")
    settings.configure(**{
        **{key: getattr(config, key) for key in vars(config) if key.isupper()},
        "DATABASES": {"default": dict(migrator), "custody": dict(migrator)},
        "ALLOWED_HOSTS": ["testserver"],
        "CASE_AUTHORITY_KEY": secrets.token_urlsafe(64),
        "CASE_MANIFEST_PATH": str(extraction_runner.case_runner.FIXTURE),
        "DOCUMENT_AUTHORITY_KEY": secrets.token_urlsafe(64),
        "DOCUMENT_READ_AUTHORITY_KEY": secrets.token_urlsafe(64),
        "PROVENANCE_AUTHORITY_KEY": secrets.token_urlsafe(64),
        "EXTRACTION_AUTHORITY_KEY": secrets.token_urlsafe(64),
        "DOCUMENT_FIXTURE_ROOT": str(root),
    })
    django.setup()
    for sibling in ("wp_m3_02", "wp_m3_03", "wp_m3_05"):
        sys.path.insert(0, str(HERE.parent / sibling))
    from scope_review_cases import ScopeReviewCases

    with ExitStack() as adapters:
        suite = configure_suite(adapters, inputs) if configure_suite else ScopeReviewCases
        _exercise_suite(cluster, root, inputs, suite, migrator, endpoint, runtime, runtime_endpoint)


def _exercise_suite(cluster, root, inputs, suite, migrator, endpoint, runtime, runtime_endpoint):
    from django.conf import settings
    from django.core.management import call_command
    from django.db import connection, connections
    from extraction_cases import ExtractionCases
    from scope_review_cases import bind_people, snapshot
    from source_cases import seed
    from globiq.capabilities.trade_execution.documents.staging import EXTRACTION_FIXTURES
    from globiq.platform.authorization import case_authority, document_authority, document_read_authority
    from globiq.platform.authorization import extraction_authority, provenance_authority

    fixture_dir = identity_runner.ROOT / "tests/fixtures/synthetic/invoice_pl"
    raw_pins = {d["git_path"]: d["sha256"] for f in inputs.values() for d in f["source_dependencies"]}
    for path, digest in raw_pins.items():
        need(sha256((identity_runner.ROOT / path).read_bytes()).hexdigest() == digest, "L-018 source bytes changed")
    fixture_ids = getattr(suite, "custody_fixtures", EXTRACTION_FIXTURES)
    for fixture_id in fixture_ids:
        name = f"{fixture_id}.content.json"
        (root / name).write_bytes((fixture_dir / name).read_bytes())
        (root / name).chmod(0o400)
    root.chmod(0o500)

    def switch(database, role, observed_endpoint):
        connection.close()
        connection.settings_dict.update(database)
        settings.DATABASES["default"] = connection.settings_dict
        identity_runner.verify_connection(connection, cluster, role, observed_endpoint)

    with ExitStack() as cleanup:
        cleanup.callback(os.environ.pop, "GLOBIQ_SECRET_KEY", None)
        switch(migrator, MIGRATOR, endpoint)
        call_command("makemigrations", check_changes=True, dry_run=True, interactive=False)
        call_command("migrate", interactive=False, verbosity=0)
        names = unittest.defaultTestLoader.getTestCaseNames(suite)
        fixtures = seed(names)
        people = {name: bind_people(data) for name, data in fixtures.items()}
        for role, runner, setup in (
            (case_authority.CUSTODIAN, extraction_runner.case_runner, extraction_runner.case_runner.setup_roles),
            (document_authority.CUSTODIAN, extraction_runner.intake_runner, extraction_runner.intake_runner.setup_role),
            (document_read_authority.CUSTODIAN, extraction_runner.source_runner,
             extraction_runner.source_runner.setup_role),
            (provenance_authority.CUSTODIAN, extraction_runner.provenance_runner,
             extraction_runner.provenance_runner.setup_role),
            (extraction_authority.CUSTODIAN, extraction_runner, extraction_runner.setup_role),
        ):
            cleanup.callback(runner.remove_role, cluster, role, setup(cluster, role))
        cleanup.callback(connections.close_all)

        switch(runtime, RUNNER, runtime_endpoint)
        example = ExtractionCases()
        example.root, example.fixture_dir, example.fixtures = root, fixture_dir, {"runTest": fixtures["migration"]}
        example.setUp()
        version_row = example.version(suite.invoice_fixture)
        req, att = example.prepare(version_row)
        example.process(req, version_row, att)

        switch(migrator, MIGRATOR, endpoint)
        history = snapshot(include_coverage=False)
        need(bool(history["identity_fieldcandidate"]), "Migration proof needs populated predecessor data")
        identity_runner.sign_in_fixture.clear()
        call_command("migrate", "identity", PREDECESSOR, interactive=False, verbosity=0)
        need(not set(TABLES).intersection(connection.introspection.table_names())
             and snapshot(include_coverage=False) == history, "Empty reverse changed history")
        call_command("migrate", interactive=False, verbosity=0)
        need(set(TABLES).issubset(connection.introspection.table_names())
             and snapshot(include_coverage=False) == history, "Reapply changed predecessor evidence")
        with connection.cursor() as cursor:
            for table, required in zip(TABLES, (
                {"scope_review_version_fk", "scope_review_attempt_fk", "scope_review_member_fk"},
                {"scope_review_decision_parent_fk", "scope_review_decision_candidate_fk"},
            ), strict=True):
                c = connection.introspection.get_constraints(cursor, table)
                need(required <= {name for name, v in c.items() if v["foreign_key"]}, "Scope constraints missing")
        print("Migration 0013 clean apply, no drift, composite FKs, empty reverse/reapply and preserved history")

        switch(runtime, RUNNER, runtime_endpoint)
        with connection.cursor() as cursor:
            cursor.execute("SELECT has_table_privilege(current_user, %s, 'INSERT')", (TABLES[0],))
            need(cursor.fetchone() == (False,), "Scope coverage requires explicit disposable runner privilege")
        cluster.admin(f"GRANT SELECT, INSERT ON proof.{TABLES[0]}, proof.{TABLES[1]} TO {RUNNER};",
                      database=cluster.name)
        suite.root, suite.fixture_dir, suite.fixtures = root, fixture_dir, fixtures
        suite.inputs, suite.people, suite.cluster = inputs, people, cluster
        result = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(suite))
        print(json.dumps({"tests": result.testsRun, "failures": len(result.failures),
                          "errors": len(result.errors), "skips": len(result.skipped)}), flush=True)
        need(result.wasSuccessful() and not result.skipped and result.testsRun == len(names),
             "Mandatory scope review case failed, skipped or did not run")

        switch(migrator, MIGRATOR, endpoint)
        history = snapshot()
        need(all(history[table] for table in TABLES), "Populated rollback proof needs actual evidence")
        identity_runner.sign_in_fixture.clear()
        try:
            call_command("migrate", "identity", PREDECESSOR, interactive=False, verbosity=0)
        except RuntimeError as exc:
            need(str(exc) == "Scope review evidence exists; reversal refused", "Unexpected reversal failure")
        else:
            raise ProofError("Populated scope review migration reversed")
        need(snapshot() == history, "Populated reversal changed evidence")
        print("Migration 0013 populated reversal refused; full evidence snapshot unchanged", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-id", required=True)
    args = parser.parse_args()
    try:
        verify_environment(args.run_id)
        inputs = qualified_inputs()
    except ProofError as exc:
        print(exc)
        return 2

    def proof(cluster):
        with TemporaryDirectory(prefix="wp-m3-07-scope-review-") as tmp:
            root = Path(tmp)
            try:
                exercise(cluster, root, inputs)
            finally:
                root.chmod(0o700)

    docker("pull", IMAGE, timeout=180)
    errors = lifecycle(args.run_id, proof)
    print(json.dumps({"wp": "WP-M3-07 BE-M06 prerequisite", "cleanup_and_run_errors": errors}), flush=True)
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main())
