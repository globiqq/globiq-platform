"""B3/S2 O22 proof under the existing disposable PostgreSQL lifecycle."""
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

HERE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(HERE))
sys.path.insert(1, str(HERE / "s2"))
from run import extraction_runner, identity_runner
from s2.run_b2 import configure_suite, qualified_inputs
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
        sys.path.insert(0, str(HERE.parent / sibling))
    from o22.s2.link_cases import LinkS2Cases
    from globiq.capabilities.trade_execution.links.models import VersionScopeLink
    from scope_review_cases import bind_people, snapshot
    from source_cases import seed
    from globiq.platform.authorization import case_authority, document_authority, document_read_authority
    from globiq.platform.authorization import extraction_authority, provenance_authority

    fixture_dir = identity_runner.ROOT / "tests/fixtures/synthetic/invoice_pl"
    raw_pins = {d["git_path"]: d["sha256"] for f in inputs.values() for d in f["source_dependencies"]}
    for path, digest in raw_pins.items():
        need(sha256((identity_runner.ROOT / path).read_bytes()).hexdigest() == digest, "L-018 source bytes changed")
    for fixture_id in LinkS2Cases.custody_fixtures:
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
        names = LinkS2Cases.o22_test_names()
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

        history = snapshot()
        table = VersionScopeLink._meta.db_table
        need(table == "identity_versionscopelink", "Unexpected reset dependency")
        identity_runner.sign_in_fixture.clear()
        call_command("migrate", "identity", "0013_scope_review", interactive=False, verbosity=0)
        need(table not in connection.introspection.table_names() and history == snapshot(), "Empty reversal mismatch")
        call_command("migrate", interactive=False, verbosity=0)
        need(history == snapshot(), "Reapply changed predecessor history")
        with connection.cursor() as cursor:
            constraints = connection.introspection.get_constraints(cursor, table)
            for side in ("invoice", "packing"):
                for parent in ("version", "coverage"):
                    need(constraints[f"link_{side}_{parent}_fk"]["foreign_key"], "Missing exact-scope FK")
        cluster.admin("GRANT SELECT, INSERT ON proof.identity_scopereviewcoverage, "
                      f"proof.identity_scopereviewfielddecision, proof.{table} TO {RUNNER};", database=cluster.name)
        switch(runtime, RUNNER, runtime_endpoint)
        LinkS2Cases.root, LinkS2Cases.fixture_dir, LinkS2Cases.fixtures = root, fixture_dir, fixtures
        LinkS2Cases.inputs, LinkS2Cases.people, LinkS2Cases.cluster = inputs, people, cluster
        result = unittest.TextTestRunner(verbosity=2).run(unittest.TestSuite(LinkS2Cases(n) for n in names))
        print(json.dumps({"tests": result.testsRun, "failures": len(result.failures),
                          "errors": len(result.errors), "skips": len(result.skipped)}), flush=True)
        need(result.wasSuccessful() and not result.skipped and result.testsRun == len(names),
             "Mandatory O22 case failed, skipped or did not run")
        switch(migrator, MIGRATOR, endpoint)
        history = snapshot()
        rows = list(VersionScopeLink.objects.order_by("pk").values())
        need(bool(rows), "Populated reversal proof requires a committed link")
        identity_runner.sign_in_fixture.clear()
        try:
            call_command("migrate", "identity", "0013_scope_review", interactive=False, verbosity=0)
        except RuntimeError as exc:
            need(str(exc) == "Scope link history exists; reversal refused", "Unexpected reversal failure")
        else:
            raise ProofError("Populated link migration reversed")
        need(history == snapshot() and list(VersionScopeLink.objects.order_by("pk").values()) == rows,
             "Populated reversal changed history")
        print("0014: clean apply, drift check, four composite FKs, empty reverse/reapply, populated refusal", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-id", required=True)
    args = parser.parse_args()
    try:
        verify_environment(args.run_id)
        inputs = qualified_inputs()
    except (ProofError, OSError, ValueError, KeyError) as exc:
        print(exc)
        return 2

    def proof(cluster):
        with TemporaryDirectory(prefix="wp-m3-07-b3-s2-") as tmp:
            root = Path(tmp)
            try:
                exercise(cluster, root, inputs)
            finally:
                root.chmod(0o700)

    docker("pull", IMAGE, timeout=180)
    errors = lifecycle(args.run_id, proof)
    print(json.dumps({"wp": "WP-M3-07 B3 S2", "cleanup_and_run_errors": errors}), flush=True)
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main())
