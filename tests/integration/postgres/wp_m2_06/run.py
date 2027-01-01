"""Run WP-M2-06 only in the existing verified disposable PostgreSQL lifecycle."""

import argparse
import hashlib
import importlib
from importlib.metadata import version
from importlib.util import module_from_spec, spec_from_file_location
import json
import os
from pathlib import Path
import secrets
import sys
import unittest

HERE = Path(__file__).resolve().parent
FIXTURE = HERE / "fixtures/isolation.sql"
spec = spec_from_file_location("wp_m2_02_runner", HERE.parent / "wp_m2_02/run.py")
identity_runner = module_from_spec(spec)
spec.loader.exec_module(identity_runner)

from wp_m2_01 import IMAGE, MIGRATOR, RUNNER, ProofError, docker, lifecycle, need, verify_environment

MIGRATIONS = ("0001_initial", "0002_organization_membership", "0003_transactional_audit")
INTENT_TABLES = {"identity_auditdecisionrecord", "identity_committedintent"}


def configure(migrator):
    import django
    from django.conf import settings

    os.environ["GLOBIQ_SECRET_KEY"] = secrets.token_urlsafe(64)
    os.environ["GLOBIQ_ALLOWED_HOSTS"] = "testserver"
    config = importlib.import_module("globiq.config.settings")
    settings.configure(**{
        **{key: getattr(config, key) for key in vars(config) if key.isupper()},
        "DATABASES": {"default": dict(migrator), "custody": dict(migrator)},
    })
    django.setup()


def fixtures(cluster):
    # MIGRATOR owns the job schema and fixture tables. The application runner
    # never acquires ownership or PostgreSQL DDL privileges.
    with cluster.connect(MIGRATOR) as db:
        db.execute(FIXTURE.read_text(encoding="utf-8"))
        import fixture_command as command
        for target, org in ((command.RESOURCE, command.ORG), (command.SECOND, command.ORG),
                            (command.FOREIGN, command.FOREIGN_ORG)):
            data = command.DATA
            db.execute("""
                INSERT INTO proof.wp_m2_05_resource VALUES (%s,%s,%s,%s,0,%s,true,true)
            """, (target, org, data["revision"], data["policy_revision"], data["fictional_private_content"]))

    cluster.admin(f"""
        SET search_path TO proof, pg_catalog;
        GRANT SELECT ON auth_user, identity_accountsecurity, identity_sessiongrant,
            identity_securityevent, identity_organization, identity_membership TO {RUNNER};
        GRANT UPDATE (last_login) ON auth_user TO {RUNNER};
        GRANT INSERT ON identity_sessiongrant, identity_securityevent TO {RUNNER};
        GRANT UPDATE (revoked_at) ON identity_sessiongrant TO {RUNNER};
        GRANT USAGE ON identity_securityevent_id_seq TO {RUNNER};
        GRANT SELECT, INSERT ON identity_auditdecisionrecord, identity_committedintent TO {RUNNER};

        GRANT SELECT, INSERT, UPDATE, DELETE ON m206_child, m206_rows TO {RUNNER};
        GRANT SELECT ON m206_parent, m206_labels TO {RUNNER};
        GRANT SELECT, INSERT, UPDATE ON wp_m2_04_resource TO {RUNNER};
        GRANT SELECT, INSERT ON wp_m2_04_effect, wp_m2_04_audit TO {RUNNER};
        GRANT SELECT, UPDATE ON wp_m2_05_resource TO {RUNNER};
        GRANT SELECT, INSERT ON wp_m2_05_effect TO {RUNNER};
    """, database=cluster.name)


def run_suite(cases, count):
    result = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(cases))
    need(result.wasSuccessful() and not result.skipped and result.testsRun == count,
         f"Required {cases.__name__} evidence failed, skipped or did not run")
    return result.testsRun


def proof(cluster):
    from django.conf import settings
    from django.contrib.auth import get_user_model
    from django.core.management import call_command
    from django.db import connection, connections
    from django.db.migrations.recorder import MigrationRecorder

    cluster.provision()
    cluster.verify_receipt(cluster.receipt)
    migrator, endpoint = identity_runner.database_for(cluster, MIGRATOR)
    configure(migrator)
    sys.path[:0] = [str(HERE.parent / "wp_m2_04"), str(HERE.parent / "wp_m2_05")]

    from authorization_cases import provision_identities as provision_authorization
    from fixture_adapter import FOREIGN_ORG, ORG
    from fixture_command import provision_identities as provision_command
    from globiq.platform.audit.models import AuditDecisionRecord, CommittedIntent
    from globiq.platform.identity.membership.models import Membership, Organization
    from globiq.platform.identity.models import AccountSecurity
    from isolation_cases import IsolationCases
    from product_cases import ProductCases

    def switch(database, role, expected_endpoint):
        connection.close()
        connection.settings_dict.update(database)
        settings.DATABASES["default"] = connection.settings_dict
        identity_runner.verify_connection(connection, cluster, role, expected_endpoint)

    def product_state():
        return (
            list(get_user_model().objects.order_by("pk").values_list("id", "username")),
            *[list(model.objects.order_by("pk").values()) for model in (AccountSecurity, Organization, Membership)],
        )

    try:
        identity_runner.verify_connection(connection, cluster, MIGRATOR, endpoint)
        call_command("makemigrations", check_changes=True, dry_run=True, interactive=False)
        call_command("migrate", interactive=False, verbosity=0)
        applied = sorted(name for app, name in MigrationRecorder(connection).applied_migrations() if app == "identity")
        need(tuple(applied[:len(MIGRATIONS)]) == MIGRATIONS, "Missing prerequisite product migrations")

        ProductCases.authorization_actors = provision_authorization()
        ProductCases.command_actors = provision_command()
        racing = get_user_model().objects.create_user(username="synthetic-m206-concurrent")
        ProductCases.racing_user = racing.pk
        ProductCases.racing_memberships = tuple(
            Membership.objects.create(user=racing, organization_id=org, status="SUSPENDED", role="VIEWER").pk
            for org in (ORG, FOREIGN_ORG)
        )
        before = product_state()
        identity_runner.sign_in_fixture.clear()
        call_command("migrate", "identity", MIGRATIONS[1], interactive=False, verbosity=0)
        need(not INTENT_TABLES & set(connection.introspection.table_names()) and before == product_state(),
             "Empty reversal altered prerequisite product records or failed to remove empty tables")
        call_command("migrate", interactive=False, verbosity=0)
        need(INTENT_TABLES <= set(connection.introspection.table_names()) and before == product_state(),
             "Reapplication did not restore tables and preserve product records")

        fixtures(cluster)
        runtime, runtime_endpoint = identity_runner.database_for(cluster, RUNNER)
        switch(runtime, RUNNER, runtime_endpoint)
        ProductCases.cluster = IsolationCases.cluster = cluster
        product_count = run_suite(ProductCases, 5)
        # The fixture proofs below need an owner of the tables that is bound by a forced policy.
        identity_runner.sign_in_fixture.migrator_skips_policies(False)
        fixture_count = run_suite(IsolationCases, 6)
        identity_runner.sign_in_fixture.migrator_skips_policies(True)

        switch(migrator, MIGRATOR, endpoint)
        def evidence():
            return tuple(list(model.objects.order_by("pk").values()) for model in (AuditDecisionRecord, CommittedIntent))

        historical, current = evidence(), product_state()
        need(all(historical), "Populated migration guard fixture is missing")
        identity_runner.sign_in_fixture.clear()
        try:
            call_command("migrate", "identity", MIGRATIONS[1], interactive=False, verbosity=0)
        except RuntimeError as exc:
            need(str(exc) == "Protected audit evidence exists; reversal refused", "Unexpected reversal error")
        else:
            raise ProofError("Populated migration reversed")
        need(evidence() == historical and product_state() == current,
             "Populated reversal changed audit, intent or predecessor records")
        print(json.dumps({
            "wp": "WP-M2-06", "migrations": applied, "drift": "none",
            "empty_reverse_reapply": "PASS", "populated_reverse": "REFUSED_AND_PRESERVED",
            "EXECUTED_PRODUCT": product_count, "EXECUTED_TEST_FIXTURE": fixture_count,
            "NOT_RUN": ["production RLS", "real document/evidence resources", "application/PgBouncer pool",
                        "worker paths", "full Stage 11 suite"],
        }), flush=True)
    finally:
        connections.close_all()
        os.environ.pop("GLOBIQ_SECRET_KEY", None)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-id", required=True)
    args = parser.parse_args()
    try:
        verify_environment(args.run_id)
    except ProofError as exc:
        print(exc)
        return 2

    def digest(path):
        return hashlib.sha256(path.read_bytes()).hexdigest()

    api = identity_runner.API
    migration_dir = api / "src/globiq/platform/identity/migrations"
    print(json.dumps({
        "python": sys.version.split()[0], "django": version("Django"), "psycopg": version("psycopg"),
        "image": IMAGE, "expected_postgresql_version_num": 170011,
        "fixture_sha256": digest(FIXTURE),
        "cases_sha256": {name: digest(HERE / name) for name in ("product_cases.py", "isolation_cases.py")},
        "reused_fixtures_sha256": {
            name: digest(HERE.parent / path) for name, path in (
                ("authorization", "wp_m2_04/fixtures/authorization.json"),
                ("intent", "wp_m2_05/fixtures/intent.json"),
            )
        },
        "migration_sha256": {name: digest(migration_dir / f"{name}.py") for name in MIGRATIONS},
        "lock_sha256": digest(api / "requirements.lock"),
    }), flush=True)
    docker("pull", IMAGE, timeout=180)
    errors = lifecycle(args.run_id, proof)
    print(json.dumps({"wp": "WP-M2-06", "cleanup_and_run_errors": errors}), flush=True)
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main())
