"""Run product HTTP and database tests only on the M2-01 disposable CI foundation."""
import argparse
import hashlib
import importlib
import json
import os
from pathlib import Path
import secrets
import sys
import unittest

ROOT = Path(__file__).resolve().parents[4]
API = ROOT / "apps/api"
sys.path[:0] = [str(ROOT / "infra/postgresql"), str(API / "src"), str(Path(__file__).resolve().parent)]

from wp_m2_01 import IMAGE, MIGRATOR, RUNNER, ProofError, docker, lifecycle, need, verify_environment
import sign_in_fixture


def database_for(cluster, role):
    sign_in_fixture.bind(cluster)
    cluster.verify_receipt(cluster.receipt)
    with cluster.connect(role) as verified:
        endpoint = verified.execute("SELECT host(inet_server_addr()), host(inet_client_addr())").fetchone()
    opts = cluster.connection_options(role, cluster.name, cluster.passwords[role])
    return {
        "ENGINE": "django.db.backends.postgresql", "NAME": opts.pop("dbname"),
        "USER": opts.pop("user"), "PASSWORD": opts.pop("password"),
        "HOST": opts.pop("host"), "PORT": opts.pop("port"), "OPTIONS": opts,
    }, endpoint


def verify_connection(connection, cluster, role, endpoint):
    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT current_database(), current_user, host(inet_server_addr()), "
            "host(inet_client_addr()), current_setting('server_version_num')"
        )
        need(cursor.fetchone() == (cluster.name, role, *endpoint, "170011"),
             "Django database target or role not verified")


def proof(cluster):
    import django
    from django.conf import settings
    from django.core.management import call_command
    from django.db import connection

    cluster.provision()
    migrator, endpoint = database_for(cluster, MIGRATOR)
    migrator_endpoint = endpoint
    os.environ["GLOBIQ_SECRET_KEY"] = secrets.token_urlsafe(64)
    os.environ["GLOBIQ_ALLOWED_HOSTS"] = "testserver"
    config = importlib.import_module("globiq.config.settings")
    settings.configure(**{
        **{key: getattr(config, key) for key in vars(config) if key.isupper()},
        "DATABASES": {"default": dict(migrator)},
    })
    django.setup()
    try:
        verify_connection(connection, cluster, MIGRATOR, endpoint)
        call_command("makemigrations", check_changes=True, dry_run=True, interactive=False)
        call_command("migrate", interactive=False, verbosity=0)
        from django.contrib.auth import get_user_model
        from globiq.platform.identity.models import AccountSecurity, SecurityEvent
        from identity_cases import ACCOUNTS, FIXTURE_CREDENTIAL, IdentityCases
        users = get_user_model()
        original = {name: users.objects.create_user(username=name, password=FIXTURE_CREDENTIAL).pk
                    for name in ACCOUNTS}
        # Reverse the empty identity schema only; the separately owned Django
        # auth tables and their existing user rows must survive.
        call_command("migrate", "identity", "zero", interactive=False, verbosity=0)
        need("identity_sessiongrant" not in connection.introspection.table_names()
             and "identity_securityevent" not in connection.introspection.table_names(),
             "Identity rollback left product identity tables")
        need(dict(users.objects.values_list("username", "id")) == original,
             "Identity rollback changed pre-existing users")
        call_command("migrate", "identity", interactive=False, verbosity=0)
        need("identity_sessiongrant" in connection.introspection.table_names()
             and "identity_securityevent" in connection.introspection.table_names()
             and dict(users.objects.values_list("username", "id")) == original,
             "Identity reapplication changed users or failed to restore tables")
        print("Migrations: clean apply, reversible identity schema, reapply; existing Django users preserved",
              flush=True)
        need(not AccountSecurity.objects.exists(), "Runtime fixtures must be provisioned explicitly")
        database, endpoint = database_for(cluster, RUNNER)
        cluster.admin(f"""
            SET search_path TO proof, pg_catalog;
            GRANT SELECT ON auth_user, identity_accountsecurity, identity_sessiongrant,
                identity_securityevent TO {RUNNER};
            GRANT UPDATE (last_login) ON auth_user TO {RUNNER};
            GRANT UPDATE (locked) ON identity_accountsecurity TO {RUNNER};
            GRANT INSERT ON identity_sessiongrant, identity_securityevent TO {RUNNER};
            GRANT UPDATE (revoked_at) ON identity_sessiongrant TO {RUNNER};
            GRANT USAGE ON identity_securityevent_id_seq TO {RUNNER};
        """, database=cluster.name)
        connection.close()
        connection.settings_dict.update(database)
        # Thread-owned Django connections use the same runtime settings.
        settings.DATABASES["default"] = connection.settings_dict
        verify_connection(connection, cluster, RUNNER, endpoint)
        IdentityCases.cluster = cluster
        suite = unittest.defaultTestLoader.loadTestsFromTestCase(IdentityCases)
        result = unittest.TextTestRunner(verbosity=2).run(suite)
        need(result.wasSuccessful() and not result.skipped and result.testsRun == suite_count,
             "A required product identity test failed, skipped or did not run")
        # The account services write users, so they run as the schema owner.
        from account_cases import AccountCases
        from globiq.platform.identity.models import EmailCredential, SessionGrant
        connection.close()
        connection.settings_dict.update(migrator)
        settings.DATABASES["default"] = connection.settings_dict
        verify_connection(connection, cluster, MIGRATOR, migrator_endpoint)
        accounts = unittest.TextTestRunner(verbosity=2).run(
            unittest.defaultTestLoader.loadTestsFromTestCase(AccountCases))
        need(accounts.wasSuccessful() and not accounts.skipped and accounts.testsRun == account_count,
             "A required email account test failed, skipped or did not run")
        # Migration 0018: a verified credential is a permanent fact, so its reversal must refuse and change nothing.
        evidence = list(EmailCredential.objects.order_by("pk").values())
        need(bool(evidence), "Populated reversal proof requires a credential")
        try:
            call_command("migrate", "identity", "0017_extraction_partial_result", interactive=False, verbosity=0)
        except RuntimeError as exc:
            need(str(exc) == "Email sign-in evidence exists; reversal refused", "Wrong reversal failure")
        else:
            raise ProofError("Populated email sign-in migration reversed")
        need(list(EmailCredential.objects.order_by("pk").values()) == evidence, "Refused reversal changed evidence")
        EmailCredential.objects.all().delete()
        SecurityEvent.objects.all().delete()
        grants = SessionGrant.objects.count()
        call_command("migrate", "identity", "0017_extraction_partial_result", interactive=False, verbosity=0)
        need("identity_emailcredential" not in connection.introspection.table_names(), "Empty reversal left the table")
        call_command("migrate", interactive=False, verbosity=0)
        need(SessionGrant.objects.count() == grants, "Reversal changed the session history")
        print("Migration 0018: populated reversal refused, empty reversal and reapplication verified", flush=True)
        print(json.dumps({
            "evidence_class": "EXECUTED_PRODUCT", "scope": "WP-M2-02 identity only",
            "passed": result.testsRun + accounts.testsRun, "stage11": "S11-INV-29 identity equivalence boundary only",
            "full_stage11_suite": "NOT_RUN",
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
    from importlib.metadata import version
    from psycopg import pq
    print(json.dumps({
        "python": sys.version.split()[0], "django": version("Django"),
        "drf": version("djangorestframework"), "libpq": pq.version(), "image": IMAGE,
        "lock_sha256": hashlib.sha256((API / "requirements.lock").read_bytes()).hexdigest(),
        "fixtures_sha256": {name: hashlib.sha256(Path(__file__).with_name(name).read_bytes()).hexdigest()
                            for name in ("identity_cases.py", "account_cases.py", "sign_in_fixture.py")},
        "migration_sha256": {name: hashlib.sha256(
            (API / "src/globiq/platform/identity/migrations" / name).read_bytes()
        ).hexdigest() for name in ("0001_initial.py", "0018_email_sign_in.py")},
    }), flush=True)
    docker("pull", IMAGE, timeout=180)
    errors = lifecycle(args.run_id, proof)
    print(json.dumps({"wp": "WP-M2-02", "cleanup_and_run_errors": errors}), flush=True)
    return int(bool(errors))


# Deliberately fixed so accidental test removal cannot appear green.
suite_count = 18
account_count = 6

if __name__ == "__main__":
    sys.exit(main())
