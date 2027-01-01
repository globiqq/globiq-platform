"""Run WP-M2-03 product-path regressions on the M2-01 disposable foundation."""
import argparse
import hashlib
import importlib
from importlib.util import module_from_spec, spec_from_file_location
import json
import os
from pathlib import Path
import secrets
import sys
import unittest

ROOT = Path(__file__).resolve().parents[4]
API = ROOT / "apps/api"
# Reuse the verified Django-to-database binding from the identity proof.
spec = spec_from_file_location("wp_m2_02_runner", Path(__file__).resolve().parents[1] / "wp_m2_02/run.py")
identity_runner = module_from_spec(spec)
spec.loader.exec_module(identity_runner)
sys.path.insert(0, str(ROOT / "tests/integration/vs001_session"))
from wp_m2_01 import IMAGE, MIGRATOR, RUNNER, ProofError, docker, lifecycle, need, verify_environment


def proof(cluster):
    import django
    from django.conf import settings
    from django.core.management import call_command
    from django.db import connection, connections

    cluster.provision()
    database, endpoint = identity_runner.database_for(cluster, MIGRATOR)
    os.environ["GLOBIQ_SECRET_KEY"] = secrets.token_urlsafe(64)
    os.environ["GLOBIQ_ALLOWED_HOSTS"] = "testserver"
    config = importlib.import_module("globiq.config.settings")
    settings.configure(**{
        **{key: getattr(config, key) for key in vars(config) if key.isupper()},
        "DATABASES": {"default": dict(database), "custody": dict(database)},
    })
    django.setup()
    try:
        identity_runner.verify_connection(connection, cluster, MIGRATOR, endpoint)
        call_command("makemigrations", check_changes=True, dry_run=True, interactive=False)
        call_command("migrate", interactive=False, verbosity=0)
        from django.contrib.auth import get_user_model
        from globiq.platform.identity.models import AccountSecurity
        from membership_cases import (
            ACCOUNTS, FIXTURE_CREDENTIAL, ContextCases, EffectTimeCases, MembershipCases, PooledCases, TenantCases,
        )

        users = get_user_model()
        original = {name: users.objects.create_user(username=name, password=FIXTURE_CREDENTIAL).pk
                    for name in ACCOUNTS}
        for uid in original.values():
            AccountSecurity.objects.create(user_id=uid)
        original_security = list(AccountSecurity.objects.order_by("pk").values())
        call_command("migrate", "identity", "0001_initial", interactive=False, verbosity=0)
        tables = set(connection.introspection.table_names())
        need(not {"identity_organization", "identity_membership", "identity_membershipevent",
                  "identity_invitation", "identity_admingrant", "identity_founderbootstrap"} & tables,
             "Membership reversal left product membership tables")
        need(dict(users.objects.values_list("username", "id")) == original
             and list(AccountSecurity.objects.order_by("pk").values()) == original_security,
             "Membership reversal altered prerequisite accounts or security state")
        call_command("migrate", "identity", interactive=False, verbosity=0)
        need("identity_membership" in connection.introspection.table_names()
             and dict(users.objects.values_list("username", "id")) == original
             and list(AccountSecurity.objects.order_by("pk").values()) == original_security,
             "Membership reapplication altered prerequisite data or failed to restore tables")
        print("Migrations: apply, reverse identity 0002, reapply; identity 0001 and accounts preserved", flush=True)

        runtime, endpoint = identity_runner.database_for(cluster, RUNNER)
        cluster.admin(f"""
            SET search_path TO proof, pg_catalog;
            GRANT SELECT ON auth_user, identity_accountsecurity, identity_sessiongrant,
                identity_securityevent TO {RUNNER};
            GRANT UPDATE (last_login) ON auth_user TO {RUNNER};
            GRANT INSERT ON identity_sessiongrant, identity_securityevent TO {RUNNER};
            GRANT UPDATE (revoked_at) ON identity_sessiongrant TO {RUNNER};
            GRANT USAGE ON identity_securityevent_id_seq TO {RUNNER};
            GRANT SELECT ON identity_organization, identity_membership, identity_admingrant,
                identity_founderbootstrap, identity_invitation, identity_membershipevent TO {RUNNER};
            GRANT INSERT ON identity_organization, identity_membership, identity_admingrant,
                identity_invitation, identity_membershipevent TO {RUNNER};
            GRANT UPDATE (organization_id) ON identity_founderbootstrap TO {RUNNER};
            GRANT UPDATE (status, role, revision) ON identity_membership TO {RUNNER};
            GRANT UPDATE (closed_at) ON identity_invitation TO {RUNNER};
            GRANT USAGE ON identity_membershipevent_id_seq TO {RUNNER};
        """, database=cluster.name)
        connection.close()
        connection.settings_dict.update(runtime)
        settings.DATABASES["default"] = connection.settings_dict
        identity_runner.verify_connection(connection, cluster, RUNNER, endpoint)
        MembershipCases.cluster = cluster
        suite = unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromTestCase(case)
                                   for case in (MembershipCases, EffectTimeCases, ContextCases, TenantCases, PooledCases))
        outcome = unittest.TextTestRunner(verbosity=2).run(suite)
        need(outcome.wasSuccessful() and not outcome.skipped and outcome.testsRun == 51,
             "A required membership test failed, skipped or did not run")
        print(json.dumps({
            "wp": "WP-M2-03", "evidence_class": "EXECUTED_PRODUCT", "passed": outcome.testsRun,
            "scope": "O01-O05 membership paths, S4-I01/I02/I03/I04 boundaries, VS-001 effect time, context, tenant isolation and pooled connections",
            "document_read_review_authorization": {"implementation": "NOT_IMPLEMENTED", "tests": "NOT_RUN"},
            "full_stage11_suite": "NOT_RUN",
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
    from importlib.metadata import version
    from psycopg import pq
    migration = API / "src/globiq/platform/identity/migrations/0002_organization_membership.py"
    print(json.dumps({
        "python": sys.version.split()[0], "django": version("Django"),
        "drf": version("djangorestframework"), "psycopg_pool": version("psycopg-pool"), "libpq": pq.version(), "image": IMAGE,
        "fixture_code_sha256": hashlib.sha256(Path(__file__).with_name("membership_cases.py").read_bytes()).hexdigest(),
        "exercise_code_sha256": {name: hashlib.sha256(
            (ROOT / "tests/integration/vs001_session" / name).read_bytes()).hexdigest()
            for name in ("membership_effects.py", "isolation_effects.py")},
        "migration_sha256": hashlib.sha256(migration.read_bytes()).hexdigest(),
        "lock_sha256": hashlib.sha256((API / "requirements.lock").read_bytes()).hexdigest(),
    }), flush=True)
    docker("pull", IMAGE, timeout=180)
    errors = lifecycle(args.run_id, proof)
    print(json.dumps({"wp": "WP-M2-03", "cleanup_and_run_errors": errors}), flush=True)
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main())
