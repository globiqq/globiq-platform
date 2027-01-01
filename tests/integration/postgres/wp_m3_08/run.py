"""Disposable O23 proof using the existing O22 synthetic authority and PostgreSQL lifecycle."""
import argparse
from contextlib import ExitStack
import importlib
import json
import os
from pathlib import Path
import secrets
import sys
from hashlib import sha256
from tempfile import TemporaryDirectory
import unittest

WP_DIR = Path(__file__).resolve().parent
POSTGRES_DIR = WP_DIR.parent
WP07_DIR = POSTGRES_DIR / "wp_m3_07"
O22_DIR = WP07_DIR / "o22"
for sibling in ("wp_m3_02", "wp_m3_03", "wp_m3_05"):
    sys.path.insert(0, str(POSTGRES_DIR / sibling))
for path in (POSTGRES_DIR, WP07_DIR, O22_DIR):
    sys.path.insert(0, str(path))

from run import extraction_runner, identity_runner, qualified_inputs
from wp_m2_01 import IMAGE, MIGRATOR, RUNNER, ProofError, docker, lifecycle, need, verify_environment


ORACLE_PINS = {
    "tests/fixtures/synthetic/invoice_pl/scenarios.json":
        "88b407ad6946f2fd79c2d73ecf095ef203b2bfebd4b6cd59907476cbb703580f",
    "tests/fixtures/synthetic/invoice_pl/IV-01.expected_extraction.json":
        "b04bc85f9f8f930c261a9a526ed16f9443b5b119583ee4a6e74c167cd566d06e",
    "tests/fixtures/synthetic/invoice_pl/PV-01.expected_extraction.json":
        "562cbd93e526972d9e7ca2faa6d7be8e83ce70059457f8417946ce21f599b532",
    "tests/fixtures/synthetic/invoice_pl/IV-03.expected_extraction.json":
        "0d67ff73b2a4fb7d32b62e428d16ec846f627180147063352e3efe50a08aaf98",
    "tests/fixtures/synthetic/invoice_pl/PV-03.expected_extraction.json":
        "ea5ce0a626ea4e88dcdaa28d01bfca03d0fcc4260589fa426d12c9c338692f1a",
    "tests/fixtures/synthetic/invoice_pl/IV-04.expected_extraction.json":
        "9fab961dea9f90889dd1cba57bb6f4e640a7d246852691dc1d2de13ec6772ebc",
    "tests/fixtures/synthetic/invoice_pl/PV-04.expected_extraction.json":
        "f6bf832fa2172be094de3922f67e8dc4e57fe18778caac474c0078623e62863c",
    "tests/fixtures/synthetic/invoice_pl/IV-05.expected_extraction.json":
        "807d4aca9c1932f80de53720e053b6b5d84b30993056c11f0a687297ad56f711",
    "tests/fixtures/synthetic/invoice_pl/PV-05.expected_extraction.json":
        "61706474a785cbb4b5319f96c60ee5197e6614623ebdfca54df3b450afd5060d",
}


def qualified_oracles():
    root = identity_runner.ROOT
    for path, digest in ORACLE_PINS.items():
        need(sha256((root / path).read_bytes()).hexdigest() == digest,
             f"L-018 scenario oracle bytes changed: {path}")
    print(json.dumps({"l018_oracle_sha256": ORACLE_PINS}), flush=True)


def exercise(cluster, root, inputs, *, scenario="s1"):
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
        sys.path.insert(0, str(POSTGRES_DIR / sibling))
    from globiq.capabilities.trade_execution.comparison.models import ComparisonRun
    from scope_review_cases import bind_people, snapshot
    from source_cases import seed
    from globiq.capabilities.trade_execution.documents.staging import EXTRACTION_FIXTURES
    from globiq.platform.authorization import case_authority, document_authority, document_read_authority
    from globiq.platform.authorization import extraction_authority, provenance_authority

    fixture_dir = identity_runner.ROOT / "tests/fixtures/synthetic/invoice_pl"
    need(sha256((fixture_dir / "scenarios.json").read_bytes()).hexdigest()
         == "88b407ad6946f2fd79c2d73ecf095ef203b2bfebd4b6cd59907476cbb703580f",
         "L-018 O23 scenario oracle bytes changed")
    raw_pins = {d["git_path"]: d["sha256"] for f in inputs.values() for d in f["source_dependencies"]}
    for path, digest in raw_pins.items():
        need(sha256((identity_runner.ROOT / path).read_bytes()).hexdigest() == digest, "L-018 source bytes changed")
    if scenario == "s2":
        from wp_m3_08.s2_cases import ComparisonS2Cases as suite
        from s2.run_b2 import configure_suite
        fixture_ids = suite.custody_fixtures
    else:
        from comparison_cases import ComparisonCases as suite
        fixture_ids = EXTRACTION_FIXTURES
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
        if scenario == "s2":
            configure_suite(cleanup, inputs)
        cleanup.callback(os.environ.pop, "GLOBIQ_SECRET_KEY", None)
        switch(migrator, MIGRATOR, endpoint)
        call_command("makemigrations", check_changes=True, dry_run=True, interactive=False)
        call_command("migrate", interactive=False, verbosity=0)
        table = ComparisonRun._meta.db_table
        need(table == "identity_comparisonrun", "Unexpected comparison table")
        history = snapshot()
        identity_runner.sign_in_fixture.clear()
        call_command("migrate", "identity", "0014_version_scope_link", interactive=False, verbosity=0)
        need(table not in connection.introspection.table_names() and history == snapshot(),
             "Empty comparison reversal changed predecessor history")
        call_command("migrate", interactive=False, verbosity=0)
        need(table in connection.introspection.table_names() and history == snapshot(),
             "Comparison reapply changed predecessor history")

        comparison_names = sorted(n for n in vars(suite) if n.startswith("test_"))
        # Each product case needs its own isolated tenant and actor identities.
        # Reusing one O22 seed duplicates usernames and violates the unique account constraint.
        fixtures = seed(comparison_names)
        people = {name: bind_people(fixtures[name]) for name in comparison_names}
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

        cluster.admin(
            "GRANT SELECT, INSERT ON proof.identity_scopereviewcoverage, "
            "proof.identity_scopereviewfielddecision, proof.identity_versionscopelink, "
            f"proof.{table} TO {RUNNER};",
            database=cluster.name,
        )
        switch(runtime, RUNNER, runtime_endpoint)
        suite.root, suite.fixture_dir = root, fixture_dir
        suite.fixtures, suite.inputs = fixtures, inputs
        suite.people, suite.cluster = people, cluster
        result = unittest.TextTestRunner(verbosity=2).run(
            unittest.TestSuite(suite(name) for name in comparison_names)
        )
        if scenario == "s2":
            print(json.dumps({"tests": result.testsRun, "failures": len(result.failures),
                              "errors": len(result.errors), "skips": len(result.skipped)}), flush=True)
        need(result.wasSuccessful() and not result.skipped and result.testsRun == len(comparison_names),
             "Mandatory O23 case failed, skipped or did not run")

        switch(migrator, MIGRATOR, endpoint)
        rows = list(ComparisonRun.objects.order_by("pk").values())
        need(bool(rows), "Populated reversal proof requires committed comparison history")
        before = snapshot()
        identity_runner.sign_in_fixture.clear()
        try:
            call_command("migrate", "identity", "0014_version_scope_link", interactive=False, verbosity=0)
        except RuntimeError as exc:
            need(str(exc) == "Comparison run history exists; reversal refused", "Unexpected comparison reversal failure")
        else:
            raise ProofError("Populated comparison migration reversed")
        need(before == snapshot() and rows == list(ComparisonRun.objects.order_by("pk").values()),
             "Refused comparison reversal changed history")
        print("0015: clean apply, drift check, empty reverse/reapply, populated-history reversal refused", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--scenario", choices=("s1", "s2"), default="s1")
    args = parser.parse_args()
    try:
        verify_environment(args.run_id)
        if args.scenario == "s2":
            # The shared B2 adapter imports its test peers by bare module name.
            sys.path.insert(0, str(WP07_DIR / "s2"))
            from s2.run_b2 import qualified_inputs as qualified_s2_inputs
            inputs = qualified_s2_inputs()
        else:
            inputs = qualified_inputs()
        qualified_oracles()
    except ProofError as exc:
        print(exc)
        return 2

    def proof(cluster):
        with TemporaryDirectory(prefix="wp-m3-08-o23-") as tmp:
            root = Path(tmp)
            try:
                exercise(cluster, root, inputs, scenario=args.scenario)
            finally:
                root.chmod(0o700)

    docker("pull", IMAGE, timeout=180)
    errors = lifecycle(args.run_id, proof)
    print(json.dumps({"wp": "WP-M3-08 O23", "scenario": args.scenario, "cleanup_and_run_errors": errors}), flush=True)
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main())
