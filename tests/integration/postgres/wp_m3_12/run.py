"""Verify the integrated S2 golden path and qualified S1 supersession on the hosted disposable database."""

import argparse
from contextlib import ExitStack
from hashlib import sha256
import importlib
from importlib.metadata import version
import json
import os
from pathlib import Path
import secrets
import sys
from tempfile import TemporaryDirectory
import unittest

POSTGRES_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(POSTGRES_DIR))
from wp_m3_08.run import extraction_runner, identity_runner, qualified_inputs as qualified_s1_inputs, qualified_oracles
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
    from django.contrib.auth.hashers import make_password
    from globiq.platform.authorization import case_authority, document_authority, document_read_authority
    from globiq.platform.authorization import extraction_authority, provenance_authority
    from globiq.platform.identity.membership.models import AdminGrant, Membership, Organization, Role
    from globiq.platform.identity.models import AccountSecurity, Person
    from s2.run_b2 import configure_suite
    from scope_review_cases import bind_people
    from intake_cases import LOGIN_VALUE
    from wp_m3_12.golden_path_cases import GoldenPathCases, QualifiedSupersessionCases

    fixture_dir = identity_runner.ROOT / "tests/fixtures/synthetic/invoice_pl"
    for fixture_id in (*GoldenPathCases.custody_fixtures, "IV-01", "IV-02", "PV-01"):
        name = f"{fixture_id}.content.json"
        (root / name).write_bytes((fixture_dir / name).read_bytes())
        (root / name).chmod(0o400)
    root.chmod(0o500)

    with ExitStack() as cleanup:
        cleanup.callback(os.environ.pop, "GLOBIQ_SECRET_KEY", None)
        identity_runner.verify_connection(connection, cluster, MIGRATOR, endpoint)
        call_command("makemigrations", check_changes=True, dry_run=True, interactive=False)
        call_command("migrate", interactive=False, verbosity=0)
        s2_names = sorted(name for name in vars(GoldenPathCases) if name.startswith("test_"))
        s1_names = ["test_iv02_product_intake_preserves_the_s1_history"]
        actors_by_case, people = {}, {}
        encoded = make_password(LOGIN_VALUE)
        for index, name in enumerate((*s2_names, *s1_names), start=1):
            org = Organization.objects.create(slug=f"synthetic-golden-{index}", name="Fictional Golden Tenant")
            other = Organization.objects.create(slug=f"synthetic-neighbor-{index}", name="Fictional Golden Neighbor")
            actors = {}
            for label, role in (
                ("owner", Role.CONTRIBUTOR), ("reviewer", Role.REVIEWER), ("viewer", Role.VIEWER),
                ("admin", None), ("foreign", Role.CONTRIBUTOR),
            ):
                user = get_user_model().objects.create(username=f"synthetic-golden-{index}-{label}", password=encoded)
                AccountSecurity.objects.create(user=user)
                member = Membership.objects.create(
                    organization=other if label == "foreign" else org, user=user, status="ACTIVE", role=role,
                )
                if label == "admin":
                    AdminGrant.objects.create(membership=member)
                actors[label] = member
            actors_by_case[name] = actors
            # Existing helper binds maker/alternate person identities. The
            # three empty positions are never used by the identity adapter.
            people[name] = bind_people((None, None, None, actors))
            AccountSecurity.objects.filter(user_id=actors["viewer"].user_id).update(
                evidence="QUALIFIED", person=Person.objects.create(),
            )
            user = get_user_model().objects.create(username=f"golden-detail-reviewer-{index}", password=encoded)
            AccountSecurity.objects.create(user=user, evidence="QUALIFIED", person=Person.objects.create())
            actors["detail_reviewer"] = Membership.objects.create(
                organization=org, user=user, status="ACTIVE", role=Role.REVIEWER,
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
        for suite in (GoldenPathCases, QualifiedSupersessionCases):
            suite.root, suite.fixture_dir = root, fixture_dir
            suite.actors_by_case, suite.people, suite.cluster = actors_by_case, people, cluster

        def run_cases(suite, names, classification):
            suite.inputs = inputs[classification]
            result = unittest.TextTestRunner(verbosity=2).run(
                unittest.TestSuite(suite(name) for name in names)
            )
            print(json.dumps({"classification": classification, "tests": result.testsRun,
                              "failures": len(result.failures), "errors": len(result.errors),
                              "skips": len(result.skipped)}), flush=True)
            return result.wasSuccessful() and not result.skipped and result.testsRun == len(names)

        with ExitStack() as s2_adapters:
            configure_suite(s2_adapters, inputs["INTEGRATED_S2"])
            s2_ok = run_cases(GoldenPathCases, s2_names, "INTEGRATED_S2")
        s1_ok = run_cases(QualifiedSupersessionCases, s1_names, "QUALIFIED_S1_SUPERSESSION")
        need(s2_ok and s1_ok, "Mandatory golden-path or supersession case failed, skipped or did not run")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-id", required=True)
    args = parser.parse_args()
    try:
        verify_environment(args.run_id)
        sys.path.insert(0, str(POSTGRES_DIR / "wp_m3_07" / "s2"))
        from s2.run_b2 import qualified_inputs
        inputs = {"INTEGRATED_S2": qualified_inputs(), "QUALIFIED_S1_SUPERSESSION": qualified_s1_inputs()}
        qualified_oracles()
        root = identity_runner.ROOT
        pin_paths = {
            "tests/integration/postgres/wp_m3_01/fixtures/cases.json":
                "575b85eae060d403e908161b849a00817a1c2afb3bbe57396b2beba613c46087",
            "tests/fixtures/synthetic/invoice_pl/IV-01.content.json":
                "1302f028f0fca6467d082422ae2e7e13f390b2227548bc1017059da438e87b26",
            "tests/fixtures/synthetic/invoice_pl/IV-02.content.json":
                "ed36d27597a2413a7548333059bec2b68e958ee9860c0e087d9435e4e5d1f963",
            "tests/fixtures/synthetic/invoice_pl/PV-01.content.json":
                "f40e5d173f197f84f920a21594bd2815756b2a6229561cde8cb9fefb7538f6da",
        }
        for path, digest in pin_paths.items():
            need(sha256((root / path).read_bytes()).hexdigest() == digest, "Changed source/case fixture pin")
        print(json.dumps({"python": sys.version.split()[0], "django": version("Django"),
                          "psycopg": version("psycopg"), "image": IMAGE, "additional_pins": pin_paths}), flush=True)
    except ProofError as exc:
        print(exc)
        return 2

    def proof(cluster):
        with TemporaryDirectory(prefix="wp-m3-12-golden-") as tmp:
            root = Path(tmp)
            try:
                exercise(cluster, root, inputs)
            finally:
                root.chmod(0o700)

    docker("pull", IMAGE, timeout=180)
    errors = lifecycle(args.run_id, proof)
    print(json.dumps({"wp": "WP-M3-12", "cleanup_and_run_errors": errors}), flush=True)
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main())
