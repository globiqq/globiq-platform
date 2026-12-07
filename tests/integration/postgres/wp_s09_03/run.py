"""Verify the Stage 09 Phase 03 reviewer read routes on the hosted disposable database (extends the accepted O25/O26/O28 scenario)."""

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
    from django.contrib.auth import get_user_model
    from globiq.platform.authorization import case_authority, document_authority, document_read_authority
    from globiq.platform.authorization import extraction_authority, provenance_authority
    from globiq.platform.identity.membership.models import Membership, Role
    from globiq.platform.identity.models import AccountSecurity, Person
    from s2.run_b2 import configure_suite
    from scope_review_cases import bind_people
    from source_cases import seed
    from wp_s09_03.reader_cases import ReaderApiCases

    fixture_dir = identity_runner.ROOT / "tests/fixtures/synthetic/invoice_pl"
    for fixture_id in ReaderApiCases.custody_fixtures:
        name = f"{fixture_id}.content.json"
        (root / name).write_bytes((fixture_dir / name).read_bytes())
        (root / name).chmod(0o400)
    root.chmod(0o500)

    with ExitStack() as cleanup:
        cleanup.callback(os.environ.pop, "GLOBIQ_SECRET_KEY", None)
        configure_suite(cleanup, inputs)
        identity_runner.verify_connection(connection, cluster, MIGRATOR, endpoint)
        call_command("makemigrations", check_changes=True, dry_run=True, interactive=False)
        call_command("migrate", interactive=False, verbosity=0)
        names = sorted(n for n in vars(ReaderApiCases) if n.startswith("test_"))
        fixtures = seed(names)
        people = {name: bind_people(fixtures[name]) for name in names}
        for name in names:
            actors = fixtures[name][3]
            AccountSecurity.objects.filter(user_id=actors["viewer"].user_id).update(
                evidence="QUALIFIED", person=Person.objects.create(),
            )
            owner = actors["owner"]
            user = get_user_model().objects.create(username=f"projection-reviewer-{owner.user_id}",
                                                   password=owner.user.password)
            AccountSecurity.objects.create(user=user, evidence="QUALIFIED", person=Person.objects.create())
            actors["detail_reviewer"] = Membership.objects.create(
                organization_id=owner.organization_id, user=user, status="ACTIVE", role=Role.REVIEWER,
            )
        for role, runner, setup in (
            (case_authority.CUSTODIAN, extraction_runner.case_runner, extraction_runner.case_runner.setup_roles),
            (document_authority.CUSTODIAN, extraction_runner.intake_runner, extraction_runner.intake_runner.setup_role),
            (document_read_authority.CUSTODIAN, extraction_runner.source_runner, extraction_runner.source_runner.setup_role),
            (provenance_authority.CUSTODIAN, extraction_runner.provenance_runner,
             extraction_runner.provenance_runner.setup_role),
            (extraction_authority.CUSTODIAN, extraction_runner, extraction_runner.setup_role),
        ):
            cleanup.callback(runner.remove_role, cluster, role, setup(cluster, role))
        cleanup.callback(connections.close_all)
        cluster.admin(
            "GRANT SELECT, INSERT ON proof.identity_scopereviewcoverage, "
            "proof.identity_scopereviewfielddecision, proof.identity_versionscopelink, "
            f"proof.identity_comparisonrun, proof.identity_finding TO {RUNNER};",
            database=cluster.name,
        )
        connection.close()
        connection.settings_dict.update(runtime)
        settings.DATABASES["default"] = connection.settings_dict
        identity_runner.verify_connection(connection, cluster, RUNNER, runtime_endpoint)
        ReaderApiCases.root, ReaderApiCases.fixture_dir = root, fixture_dir
        ReaderApiCases.fixtures, ReaderApiCases.inputs = fixtures, inputs
        ReaderApiCases.people, ReaderApiCases.cluster = people, cluster
        result = unittest.TextTestRunner(verbosity=2).run(
            unittest.TestSuite(ReaderApiCases(name) for name in names)
        )
        print(json.dumps({"tests": result.testsRun, "failures": len(result.failures),
                          "errors": len(result.errors), "skips": len(result.skipped)}), flush=True)
        need(result.wasSuccessful() and not result.skipped and result.testsRun == len(names),
             "Mandatory reviewer-read case failed, skipped or did not run")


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
        with TemporaryDirectory(prefix="wp-s09-03-reads-") as tmp:
            root = Path(tmp)
            try:
                exercise(cluster, root, inputs)
            finally:
                root.chmod(0o700)

    docker("pull", IMAGE, timeout=180)
    errors = lifecycle(args.run_id, proof)
    print(json.dumps({"wp": "Stage 09 Phase 03 reviewer read routes", "cleanup_and_run_errors": errors}), flush=True)
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main())
