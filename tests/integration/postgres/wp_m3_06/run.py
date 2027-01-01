"""Verify bounded O20/O21 using the existing disposable PostgreSQL lifecycle."""

import argparse
from contextlib import ExitStack
import hashlib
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

MIGRATION = "0012_field_review"
PREDECESSOR = "0011_extraction_jobs"
TABLES = ("identity_correctionproposal", "identity_reviewevent")
PINS = {
    "review_authority.json": ("wp-m3-06-review-authority-v1",
                              "2a31144083c9b1b6dc7c6b52c1ee1b637e21e9e1fd91b0576044c60d246261e5"),
    "field_evidence.json": ("wp-m3-06-field-evidence-v1",
                            "efcf82cec3e18d6b603f2e4bd2e0ea2e389d87e8467cf645b38f7cbef1670664"),
    "hold_coverage.json": ("wp-m3-06-hold-coverage-v1",
                           "377e0e2d011cd1cf1ea52a97146782adfc9f38d1c99cb5bd933f546242fa2a0f"),
}
INVENTORY = "f992bc65329bbde17082e8c7ef41760d73a5c8cf678c6f6ad9a95c83a150b906"
SCOPE = "WP-M3-06_DISPOSABLE_POSTGRESQL_TEST_ONLY"


def pinned_fixtures():
    def read(path, digest):
        data = (HERE / path).read_bytes()
        need(hashlib.sha256(data).hexdigest() == digest, f"Fixture integrity failed: {path}")
        return json.loads(data)

    inventory = read("fixture_inventory.json", INVENTORY)
    need({r["path"]: (r["fixture_id"], r["sha256"]) for r in inventory["fixtures"]}
         == {f"fixtures/{name}": pin for name, pin in PINS.items()}, "Fixture inventory differs from L-040")
    need(all(r["proposed_scope"] == SCOPE for r in inventory["fixtures"]), "Fixture scope mismatch")
    ledger = (identity_runner.ROOT / "docs/10-backend-implementation/source-of-truth/APPROVAL_LEDGER.md").read_text(
        encoding="utf-8",
    )
    rows = [row for row in ledger.splitlines() if row.startswith("| L-040 |")]
    need(len(rows) == 1 and all(s in rows[0] for s in (
        SCOPE, INVENTORY, "APPROVED_FOR_TEST_SCOPE_ONLY", *(v for pin in PINS.values() for v in pin),
    )), "L-040 authorization is absent or inconsistent")
    result = {}
    for name, (fid, digest) in PINS.items():
        value = read(f"fixtures/{name}", digest)
        need(value["fixture_id"] == fid and value["purpose"] == SCOPE and value["is_synthetic"] is True,
             "Fixture identity or scope mismatch")
        result[Path(name).stem] = value
    return result


def exercise(cluster, root, inputs):
    import django
    from django.conf import settings
    from django.core.management import call_command
    from django.db import connection, connections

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
    from extraction_cases import ExtractionCases
    from review_cases import ReviewCases, bind_people, snapshot
    from source_cases import seed
    from globiq.capabilities.trade_execution.documents.staging import EXTRACTION_FIXTURES
    from globiq.platform.authorization import case_authority, document_authority, document_read_authority
    from globiq.platform.authorization import extraction_authority, provenance_authority

    fixture_dir = identity_runner.ROOT / "tests/fixtures/synthetic/invoice_pl"
    for fixture_id in EXTRACTION_FIXTURES:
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
        cleanup.callback(connections.close_all)
        switch(migrator, MIGRATOR, endpoint)
        call_command("makemigrations", check_changes=True, dry_run=True, interactive=False)
        call_command("migrate", interactive=False, verbosity=0)
        names = unittest.defaultTestLoader.getTestCaseNames(ReviewCases)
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
            oid = setup(cluster, role)
            cleanup.callback(runner.remove_role, cluster, role, oid)

        switch(runtime, RUNNER, runtime_endpoint)
        example = ExtractionCases()
        example.root, example.fixture_dir, example.fixtures = root, fixture_dir, {"runTest": fixtures["migration"]}
        example.setUp()
        doc = example.version()
        request, attempt = example.prepare(doc)
        example.process(request, doc, attempt)

        switch(migrator, MIGRATOR, endpoint)
        history = snapshot(include_review=False)
        need(all(history), "Existing document, extraction and audit evidence must be populated")
        identity_runner.sign_in_fixture.clear()
        call_command("migrate", "identity", PREDECESSOR, interactive=False, verbosity=0)
        need(not set(TABLES).intersection(connection.introspection.table_names())
             and snapshot(include_review=False) == history, "Empty reverse changed history")
        call_command("migrate", interactive=False, verbosity=0)
        need(set(TABLES).issubset(connection.introspection.table_names())
             and snapshot(include_review=False) == history, "Reapply changed history")
        with connection.cursor() as cursor:
            expected_fks = {
                "identity_correctionproposal": {"correction_exact_candidate_fk", "correction_exact_version_fk",
                                                "correction_actor_fk"},
                "identity_reviewevent": {"review_exact_proposal_fk", "review_exact_version_fk", "review_actor_fk"},
            }
            for table, expected in expected_fks.items():
                observed = connection.introspection.get_constraints(cursor, table)
                need(expected <= {name for name, info in observed.items() if info["foreign_key"]},
                     "Review SQL scope constraints missing")
        print("Migration 0012: clean apply, no model drift, exact-scope FKs, empty reverse/reapply, history preserved")

        switch(runtime, RUNNER, runtime_endpoint)
        with connection.cursor() as cursor:
            cursor.execute("SELECT has_table_privilege(current_user, 'identity_reviewevent', 'INSERT')")
            need(cursor.fetchone() == (False,), "Review INSERT must require an isolated runner grant")
        cluster.admin(f"GRANT SELECT, INSERT ON proof.{TABLES[0]}, proof.{TABLES[1]} TO {RUNNER};",
                      database=cluster.name)
        ReviewCases.root, ReviewCases.fixture_dir, ReviewCases.fixtures = root, fixture_dir, fixtures
        ReviewCases.inputs, ReviewCases.people, ReviewCases.cluster = inputs, people, cluster
        result = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(ReviewCases))
        print(json.dumps({
            "wp": "WP-M3-06", "tests": result.testsRun, "failures": len(result.failures), "errors": len(result.errors),
            "skips": len(result.skipped),
        }), flush=True)
        need(result.wasSuccessful() and not result.skipped and result.testsRun == len(names),
             "A mandatory WP-M3-06 test failed, skipped or did not run")

        switch(migrator, MIGRATOR, endpoint)
        history = snapshot()
        need(all(history), "Populated reversal must exercise reviews and proposals")
        identity_runner.sign_in_fixture.clear()
        try:
            call_command("migrate", "identity", PREDECESSOR, interactive=False, verbosity=0)
        except RuntimeError as exc:
            need(str(exc) == "Review evidence exists; reversal refused", "Wrong populated reversal failure")
        else:
            raise ProofError("Populated review migration reversed")
        need(snapshot() == history, "Populated reversal changed history")
        print("Migration 0012: populated reverse refused and full protected snapshot unchanged", flush=True)
        print(json.dumps({
            "evidence": ["EXECUTED_PRODUCT", "EXECUTED_TEST_FIXTURE"],
            "not_run": ["live review authority and O35 commissioning", "human QA", "full Stage 11"],
        }), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-id", required=True)
    args = parser.parse_args()
    try:
        inputs = pinned_fixtures()
        verify_environment(args.run_id)
    except ProofError as exc:
        print(exc)
        return 2
    print(json.dumps({
        "image": IMAGE, "django": version("Django"), "psycopg": version("psycopg"), "fixture_pins": PINS,
        "inventory": INVENTORY,
    }), flush=True)

    def proof(cluster):
        with TemporaryDirectory(prefix="wp-m3-06-review-") as tmp:
            root = Path(tmp)
            try:
                exercise(cluster, root, inputs)
            finally:
                root.chmod(0o700)

    docker("pull", IMAGE, timeout=180)
    errors = lifecycle(args.run_id, proof)
    print(json.dumps({"wp": "WP-M3-06", "cleanup_and_run_errors": errors}), flush=True)
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main())
