"""Run the shared VS-001 trade, evidence and isolation exercises on the disposable PostgreSQL foundation.

The same exercises run on a developer machine (tests/integration/vs001_session/developer_postgres.py). Here they are
product evidence: the application is the restricted RUNNER, MIGRATOR owns the tables, and both custodians are real roles.
It is a separate process with its own cluster, because each exercise empties the companies that wp_m3_02/run.py keeps.
"""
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
SHARED = HERE.parents[1] / "vs001_session"
spec = spec_from_file_location("wp_m3_02_runner", HERE / "run.py")
intake_runner = module_from_spec(spec)
spec.loader.exec_module(intake_runner)
case_runner, identity_runner = intake_runner.case_runner, intake_runner.identity_runner
sys.path[:0] = [str(HERE.parent / "wp_m2_03"), str(SHARED)]

from wp_m2_01 import IMAGE, MIGRATOR, RUNNER, ProofError, docker, lifecycle, need, verify_environment

EXPECTED = {"TradeEffects": 8, "EvidenceEffects": 18, "IsolationEffects": 3}


def exercises(cluster):
    """The host of each exercise class: its accounts, its restricted roles and its owner."""
    from evidence_effects import EvidenceEffects
    from isolation_effects import IsolationEffects
    from membership_cases import Hosted
    from sign_in_fixture import migrator_skips_policies
    from trade_effects import EMPTY, TradeEffects

    class HostedTrade(Hosted):
        SCHEMA_OWNER = MIGRATOR

        def reset(self):
            with self.owner() as owner:
                owner.execute(EMPTY)
                for name in self.PEOPLE[:2]:
                    owner.execute("INSERT INTO identity_founderbootstrap (user_id) SELECT id FROM auth_user "
                                  "WHERE username=%s", [name])

        def owner(self):
            return cluster.connect(MIGRATOR)

        def administer(self, statement):
            cluster.verify_receipt(cluster.receipt)
            cluster.admin(f"SET search_path TO proof, pg_catalog; {statement};", database=cluster.name)

    class HostedIsolation(HostedTrade):
        def test_an_isolation_that_is_not_prepared_is_an_outage(self):
            # The owner of the schema is restricted in a deployment. The suites let MIGRATOR skip policies only to seed.
            migrator_skips_policies(False)
            try:
                super().test_an_isolation_that_is_not_prepared_is_an_outage()
            finally:
                migrator_skips_policies(True)

    suite, counts = unittest.TestSuite(), {}
    for host, shared in ((HostedTrade, TradeEffects), (HostedTrade, EvidenceEffects), (HostedIsolation, IsolationEffects)):
        hosted = type(shared.__name__, (host, shared, unittest.TestCase), {})
        names = [name for name in unittest.defaultTestLoader.getTestCaseNames(hosted)
                 if name not in getattr(shared, "LOCAL_ONLY", ())]
        counts[shared.__name__] = len(names)
        suite.addTests(hosted(name) for name in names)
    need(counts == EXPECTED, "The inventory of the shared exercises changed")
    return suite


def proof(cluster):
    import django
    from django.conf import settings
    from django.core.management import call_command
    from django.db import connection, connections

    cluster.provision()
    cluster.verify_receipt(cluster.receipt)
    migrator, migrator_endpoint = identity_runner.database_for(cluster, MIGRATOR)
    runtime, runtime_endpoint = identity_runner.database_for(cluster, RUNNER)
    os.environ["GLOBIQ_SECRET_KEY"] = secrets.token_urlsafe(64)
    config = importlib.import_module("globiq.config.settings")
    settings.configure(**{
        **{key: getattr(config, key) for key in vars(config) if key.isupper()},
        "DATABASES": {"default": dict(migrator), "custody": dict(migrator)}, "ALLOWED_HOSTS": ["testserver"],
    })
    django.setup()
    from globiq.platform.authorization import case_authority, document_authority

    case_oid = doc_oid = None
    try:
        identity_runner.verify_connection(connection, cluster, MIGRATOR, migrator_endpoint)
        call_command("migrate", interactive=False, verbosity=0)
        from django.contrib.auth import get_user_model
        from globiq.platform.identity.models import AccountSecurity
        from membership_cases import ACCOUNTS, FIXTURE_CREDENTIAL

        for name in ACCOUNTS:
            account = get_user_model().objects.create_user(username=name, password=FIXTURE_CREDENTIAL)
            AccountSecurity.objects.create(user=account)
        case_oid = case_runner.setup_roles(cluster, case_authority.CUSTODIAN)
        doc_oid = intake_runner.setup_role(cluster, document_authority.CUSTODIAN)
        # The rights of the membership commands, as in wp_m2_03. The case and intake suites do not need them.
        cluster.admin(f"""
            SET search_path TO proof, pg_catalog;
            GRANT SELECT ON identity_admingrant, identity_founderbootstrap, identity_invitation,
                identity_membershipevent TO {RUNNER};
            GRANT INSERT ON identity_organization, identity_membership, identity_admingrant, identity_invitation,
                identity_membershipevent TO {RUNNER};
            GRANT UPDATE (organization_id) ON identity_founderbootstrap TO {RUNNER};
            GRANT UPDATE (status, role, revision) ON identity_membership TO {RUNNER};
            GRANT UPDATE (closed_at) ON identity_invitation TO {RUNNER};
            GRANT USAGE ON identity_membershipevent_id_seq TO {RUNNER};
        """, database=cluster.name)
        connection.close()
        connection.settings_dict.update(runtime)
        settings.DATABASES["default"] = connection.settings_dict
        identity_runner.verify_connection(connection, cluster, RUNNER, runtime_endpoint)
        suite = exercises(cluster)
        outcome = unittest.TextTestRunner(verbosity=2).run(suite)
        need(outcome.wasSuccessful() and not outcome.skipped and outcome.testsRun == sum(EXPECTED.values()),
             "A shared exercise failed, skipped or did not run")
        from isolation_effects import IsolationEffects
        print(json.dumps({
            "wp": "WP-M3-02", "evidence_class": "EXECUTED_PRODUCT", "passed": outcome.testsRun,
            "scope": "VS-001 shared trade, authorization evidence and isolation exercises", "inventory": EXPECTED,
            "not_run": list(IsolationEffects.LOCAL_ONLY),
        }), flush=True)
    finally:
        connections.close_all()
        os.environ.pop("GLOBIQ_SECRET_KEY", None)
        if doc_oid is not None:
            intake_runner.remove_role(cluster, document_authority.CUSTODIAN, doc_oid)
        if case_oid is not None:
            case_runner.remove_role(cluster, case_authority.CUSTODIAN, case_oid)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--run-id", required=True)
    args = parser.parse_args()
    try:
        verify_environment(args.run_id)
    except ProofError as exc:
        print(exc)
        return 2
    print(json.dumps({
        "python": sys.version.split()[0], "django": version("Django"), "psycopg": version("psycopg"), "image": IMAGE,
        "exercise_code_sha256": {name: hashlib.sha256((SHARED / name).read_bytes()).hexdigest() for name in (
            "membership_effects.py", "trade_effects.py", "evidence_effects.py", "isolation_effects.py")},
        "lock_sha256": hashlib.sha256((identity_runner.API / "requirements.lock").read_bytes()).hexdigest(),
    }), flush=True)
    docker("pull", IMAGE, timeout=180)
    errors = lifecycle(args.run_id, proof)
    print(json.dumps({"wp": "WP-M3-02", "shared_cleanup_and_run_errors": errors}), flush=True)
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main())
