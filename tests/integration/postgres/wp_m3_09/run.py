"""Disposable PostgreSQL verification for the exact S2 Findings slice."""

import argparse
from contextlib import ExitStack
import importlib
import json
import os
from pathlib import Path
import secrets
import sys
from tempfile import TemporaryDirectory
import unittest

POSTGRES_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(POSTGRES_DIR))
from wp_m3_08.run import extraction_runner, identity_runner, qualified_oracles
from wp_m2_01 import IMAGE, MIGRATOR, RUNNER, ProofError, docker, lifecycle, need, verify_environment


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
        sys.path.insert(0, str(POSTGRES_DIR / sibling))
    from globiq.capabilities.trade_execution.comparison.models import ComparisonRun
    from globiq.capabilities.trade_execution.findings.models import Finding
    from globiq.capabilities.trade_execution.links.models import VersionScopeLink
    from wp_m3_09.finding_cases import FindingCases
    from s2.run_b2 import configure_suite
    from scope_review_cases import bind_people, snapshot
    from source_cases import seed
    from globiq.platform.authorization import case_authority, document_authority, document_read_authority
    from globiq.platform.authorization import extraction_authority, provenance_authority

    fixture_dir = identity_runner.ROOT / "tests/fixtures/synthetic/invoice_pl"
    fixture_ids = FindingCases.custody_fixtures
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
        configure_suite(cleanup, inputs)
        cleanup.callback(os.environ.pop, "GLOBIQ_SECRET_KEY", None)
        switch(migrator, MIGRATOR, endpoint)
        call_command("makemigrations", check_changes=True, dry_run=True, interactive=False)
        call_command("migrate", interactive=False, verbosity=0)
        table = Finding._meta.db_table
        need(table == "identity_finding", "Unexpected Finding table")

        def history():
            return (snapshot(), *(list(model.objects.order_by("pk").values())
                                  for model in (VersionScopeLink, ComparisonRun)))

        before = history()
        identity_runner.sign_in_fixture.clear()
        call_command("migrate", "identity", "0015_comparison_run", interactive=False, verbosity=0)
        need(table not in connection.introspection.table_names() and before == history(),
             "Empty Finding reversal changed predecessor history")
        call_command("migrate", interactive=False, verbosity=0)
        need(table in connection.introspection.table_names() and before == history(),
             "Finding reapply changed predecessor history")

        names = sorted(n for n in vars(FindingCases) if n.startswith("test_"))
        # Each product case needs its own isolated tenant and actor identities.
        # Reusing one O22 seed duplicates usernames and violates the unique account constraint.
        fixtures = seed(names)
        people = {name: bind_people(fixtures[name]) for name in names}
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
            f"proof.identity_comparisonrun, proof.{table} TO {RUNNER};",
            database=cluster.name,
        )
        switch(runtime, RUNNER, runtime_endpoint)
        FindingCases.root, FindingCases.fixture_dir = root, fixture_dir
        FindingCases.fixtures, FindingCases.inputs = fixtures, inputs
        FindingCases.people, FindingCases.cluster = people, cluster
        result = unittest.TextTestRunner(verbosity=2).run(
            unittest.TestSuite(FindingCases(name) for name in names)
        )
        print(json.dumps({"tests": result.testsRun, "failures": len(result.failures),
                          "errors": len(result.errors), "skips": len(result.skipped)}), flush=True)
        need(result.wasSuccessful() and not result.skipped and result.testsRun == len(names),
             "Mandatory Findings case failed, skipped or did not run")

        switch(migrator, MIGRATOR, endpoint)
        rows = list(Finding.objects.order_by("pk").values())
        need(bool(rows), "Populated reversal proof requires committed Finding history")
        before = history()
        identity_runner.sign_in_fixture.clear()
        try:
            call_command("migrate", "identity", "0015_comparison_run", interactive=False, verbosity=0)
        except RuntimeError as exc:
            need(str(exc) == "Finding history exists; reversal refused", "Unexpected Finding reversal failure")
        else:
            raise ProofError("Populated Finding migration reversed")
        need(before == history() and rows == list(Finding.objects.order_by("pk").values()),
             "Refused Finding reversal changed history")
        print("0016: clean apply, drift check, empty reverse/reapply, populated-history reversal refused", flush=True)



def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-id", required=True)
    args = parser.parse_args()
    try:
        verify_environment(args.run_id)
        sys.path.insert(0, str(POSTGRES_DIR / "wp_m3_07" / "s2"))
        from s2.run_b2 import qualified_inputs
        inputs = qualified_inputs()
        qualified_oracles()
    except ProofError as exc:
        print(exc)
        return 2

    def proof(cluster):
        with TemporaryDirectory(prefix="wp-m3-09-findings-") as tmp:
            root = Path(tmp)
            try:
                exercise(cluster, root, inputs)
            finally:
                root.chmod(0o700)

    docker("pull", IMAGE, timeout=180)
    errors = lifecycle(args.run_id, proof)
    print(json.dumps({"wp": "WP-M3-09 O27/O28", "cleanup_and_run_errors": errors}), flush=True)
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main())
