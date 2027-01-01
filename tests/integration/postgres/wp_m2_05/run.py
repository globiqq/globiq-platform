"""Run BE-M12 evidence only on the existing disposable PostgreSQL foundation."""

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
spec = spec_from_file_location("wp_m2_02_runner", HERE.parent / "wp_m2_02/run.py")
identity_runner = module_from_spec(spec)
spec.loader.exec_module(identity_runner)

from wp_m2_01 import IMAGE, MIGRATOR, RUNNER, ProofError, docker, lifecycle, need, verify_environment

AUDIT = "identity_auditdecisionrecord"
INTENT = "identity_committedintent"


def proof(cluster):
    import django
    from django.conf import settings
    from django.core.management import call_command
    from django.db import connection

    cluster.provision()
    migrator, endpoint = identity_runner.database_for(cluster, MIGRATOR)
    os.environ["GLOBIQ_SECRET_KEY"] = secrets.token_urlsafe(64)
    os.environ["GLOBIQ_ALLOWED_HOSTS"] = "testserver"
    config = importlib.import_module("globiq.config.settings")
    settings.configure(**{
        **{key: getattr(config, key) for key in vars(config) if key.isupper()},
        "DATABASES": {"default": dict(migrator)},
    })
    django.setup()
    try:
        identity_runner.verify_connection(connection, cluster, MIGRATOR, endpoint)
        call_command("makemigrations", check_changes=True, dry_run=True, interactive=False)
        identity_runner.sign_in_fixture.clear()
        call_command("migrate", "identity", "0002_organization_membership", interactive=False, verbosity=0)
        from command_cases import CommandCases
        from fixture_command import DATA, FOREIGN, FOREIGN_ORG, ORG, RESOURCE, SECOND, provision_identities
        from globiq.platform.audit.models import AuditDecisionRecord, CommittedIntent
        from globiq.platform.identity.membership.models import Membership, Organization
        from globiq.platform.identity.models import AccountSecurity

        def predecessor_rows():
            return tuple(list(model.objects.order_by("pk").values()) for model in (
                AccountSecurity, Organization, Membership,
            ))

        CommandCases.actors = provision_identities()
        CommandCases.cluster = cluster
        before = predecessor_rows()
        call_command("migrate", interactive=False, verbosity=0)
        for table in (AUDIT, INTENT):
            need(table in connection.introspection.table_names(), f"Missing applied table {table}")
        identity_runner.sign_in_fixture.clear()
        call_command("migrate", "identity", "0002_organization_membership", interactive=False, verbosity=0)
        need(not {AUDIT, INTENT} & set(connection.introspection.table_names()) and predecessor_rows() == before,
             "Empty reversal failed or altered predecessor rows")
        call_command("migrate", interactive=False, verbosity=0)
        need({AUDIT, INTENT} <= set(connection.introspection.table_names()) and predecessor_rows() == before,
             "Reapplication failed or altered predecessor rows")
        print("Migration 0003: applied, reversed empty tables and reapplied with identity and membership data intact",
              flush=True)

        cluster.admin(f"""
            SET search_path TO proof, pg_catalog;
            GRANT SELECT ON auth_user, identity_accountsecurity, identity_sessiongrant,
                identity_securityevent, identity_organization, identity_membership TO {RUNNER};
            GRANT UPDATE (last_login) ON auth_user TO {RUNNER};
            GRANT INSERT ON identity_sessiongrant, identity_securityevent TO {RUNNER};
            GRANT UPDATE (revoked_at) ON identity_sessiongrant TO {RUNNER};
            GRANT USAGE ON identity_securityevent_id_seq TO {RUNNER};
            GRANT SELECT, INSERT ON {AUDIT}, {INTENT} TO {RUNNER};

            CREATE TABLE wp_m2_05_resource (
                id uuid PRIMARY KEY, organization_id uuid NOT NULL, revision bigint NOT NULL,
                policy_revision bigint NOT NULL, value bigint NOT NULL, private_content text NOT NULL,
                allowed_effect boolean NOT NULL, allowed_disclosure boolean NOT NULL
            );
            CREATE TABLE wp_m2_05_effect (
                id uuid PRIMARY KEY, resource_id uuid NOT NULL REFERENCES wp_m2_05_resource,
                revision bigint NOT NULL
            );
            GRANT INSERT ON wp_m2_05_resource TO {MIGRATOR};
            GRANT SELECT, UPDATE ON wp_m2_05_resource TO {RUNNER};
            GRANT SELECT, INSERT ON wp_m2_05_effect TO {RUNNER};
        """, database=cluster.name)
        with connection.cursor() as cursor:
            for target, org in ((RESOURCE, ORG), (SECOND, ORG), (FOREIGN, FOREIGN_ORG)):
                cursor.execute("""
                    INSERT INTO proof.wp_m2_05_resource VALUES (%s,%s,%s,%s,0,%s,true,true)
                """, [target, org, DATA["revision"], DATA["policy_revision"], DATA["fictional_private_content"]])

        def switch(database):
            connection.close()
            connection.settings_dict.update(database)
            settings.DATABASES["default"] = connection.settings_dict

        runtime, runtime_endpoint = identity_runner.database_for(cluster, RUNNER)
        switch(runtime)
        identity_runner.verify_connection(connection, cluster, RUNNER, runtime_endpoint)
        outcome = unittest.TextTestRunner(verbosity=2).run(
            unittest.defaultTestLoader.loadTestsFromTestCase(CommandCases),
        )
        need(outcome.wasSuccessful() and not outcome.skipped and outcome.testsRun == 12,
             "A mandatory audit or idempotency test failed, skipped or did not run")

        switch(migrator)
        identity_runner.verify_connection(connection, cluster, MIGRATOR, endpoint)
        evidence = tuple(list(model.objects.order_by("pk").values()) for model in (
            AuditDecisionRecord, CommittedIntent,
        ))
        need(all(evidence), "Populated reversal requires real committed evidence")
        identity_runner.sign_in_fixture.clear()
        try:
            call_command("migrate", "identity", "0002_organization_membership", interactive=False, verbosity=0)
        except RuntimeError as exc:
            need(str(exc) == "Protected audit evidence exists; reversal refused", "Wrong reversal failure")
        else:
            raise ProofError("Populated reversal was not refused")
        after = tuple(list(model.objects.order_by("pk").values()) for model in (
            AuditDecisionRecord, CommittedIntent,
        ))
        need(evidence == after and predecessor_rows() == before, "Reversal changed historical evidence or prerequisites")
        print("Migration 0003: populated reversal refused and evidence preserved", flush=True)
        print(json.dumps({
            "wp": "WP-M2-05", "evidence_class": "EXECUTED_PRODUCT",
            "scope": "BE-M12 audit and intent storage; first-party synthetic protected command",
            "passed": outcome.testsRun, "production_consumer_integrations": "NOT_RUN",
            "worker_and_external_effects": "NOT_RUN", "full_stage11_suite": "NOT_RUN",
        }), flush=True)
    finally:
        connection.close()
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
    from psycopg import pq

    def digest(path):
        return hashlib.sha256(path.read_bytes()).hexdigest()

    api = identity_runner.API
    print(json.dumps({
        "python": sys.version.split()[0], "django": version("Django"), "drf": version("djangorestframework"),
        "libpq": pq.version(), "image": IMAGE, "fixture_sha256": digest(HERE / "fixtures/intent.json"),
        "fixture_command_sha256": digest(HERE / "fixture_command.py"),
        "cases_sha256": digest(HERE / "command_cases.py"),
        "audit_services_sha256": digest(api / "src/globiq/platform/audit/services.py"),
        "intents_sha256": digest(api / "src/globiq/platform/audit/intents.py"),
        "migration_sha256": digest(api / "src/globiq/platform/identity/migrations/0003_transactional_audit.py"),
        "lock_sha256": digest(api / "requirements.lock"),
    }), flush=True)
    docker("pull", IMAGE, timeout=180)
    errors = lifecycle(args.run_id, proof)
    print(json.dumps({"wp": "WP-M2-05", "cleanup_and_run_errors": errors}), flush=True)
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main())
