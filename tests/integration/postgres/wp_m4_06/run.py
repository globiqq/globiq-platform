"""WP-M4-06 idempotency recovery proof on the pinned disposable PostgreSQL.

Exit 0: every mandatory case passed and every mutant was killed. Exit 1: a case
or mutant check failed, or cleanup failed. Exit 2: BLOCKED_ENV (never a pass).

The qualified WP-M4-02 inputs are reused UNCHANGED and only for this disposable
test (R-M406-1 scope WP-M4-06_DISPOSABLE_POSTGRESQL_TEST_ONLY): the eight L-077
artifacts, the issued L-077 and L-078 records and the three L-018 sources are
verified by their original pins before any database is created, by the
unchanged WP-M4-02 verification code. No new qualification is made.
"""

import argparse
from contextlib import ExitStack
import importlib
from importlib.metadata import version
import json
import os
from pathlib import Path
import secrets
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
POSTGRES_DIR = HERE.parent
sys.path.insert(0, str(POSTGRES_DIR))
sys.path.insert(0, str(HERE))
from wp_m3_08.run import extraction_runner, identity_runner, qualified_oracles
from wp_m2_01 import IMAGE, MIGRATOR, RUNNER, ProofError, docker, lifecycle, need, verify_environment
from wp_m4_02 import run as m402

SCOPE = "WP-M4-06_DISPOSABLE_POSTGRESQL_TEST_ONLY"

# Each mutant weakens exactly one load-bearing guard in memory. The committed
# product is never changed and no weakened logic is ever committed.
M = "services"
NO_ATTRIBUTION_O23 = (M, "                if m402:\n                    qualify_command_replay(",
                      "                if False:\n                    qualify_command_replay(")
NO_ATTRIBUTION_O24 = ("recheck", "                comparison.qualify_command_replay(existing,",
                      "                None and comparison.qualify_command_replay(existing,")
NO_RECEIPT_ATTRIBUTION = (M, "        _projection_receipt(effect=run, actor_id=member.user_id, membership_id=member.pk,\n",
                          "        None and _projection_receipt(effect=run, actor_id=member.user_id, membership_id=member.pk,\n")
NO_OUTCOME_RECOMPUTATION = (M, "        if (run.comparison_outcome, run.differences) != evaluate_quantity(\n",
                            "        if False and (run.comparison_outcome, run.differences) != evaluate_quantity(\n")
NO_ORPHAN_GUARD_O23 = (M, "            if m402:\n                assert_link_history_consistent(",
                       "            if False:\n                assert_link_history_consistent(")
NO_ORPHAN_GUARD_O24 = ("recheck", "            comparison.assert_link_history_consistent(link,",
                       "            None and comparison.assert_link_history_consistent(link,")
IGNORE_RECONCILE_ONLY_O23 = (M, "            if reconcile_only:\n                raise UnresolvedIntent\n",
                             "            if False:\n                raise UnresolvedIntent\n")
IGNORE_RECONCILE_ONLY_O24 = ("recheck", "            if reconcile_only:\n                raise UnresolvedIntent\n",
                             "            if False:\n                raise UnresolvedIntent\n")
NO_RECEIPT_O23 = (M, "            committed = record_applied(intent, AppliedDecision(uuid4(), member.revision, 1, run.revision, run.pk))\n",
                  "            committed = type('C', (), {'audit_id': uuid4()})()\n")
NO_RECEIPT_O24 = ("recheck", "            committed = record_applied(intent, AppliedDecision(uuid4(), member.revision, 1, run.revision, run.pk))\n",
                  "            committed = type('C', (), {'audit_id': uuid4()})()\n")
NO_PAYLOAD_COMPARISON = (
    "audit", "    if (audit.membership_id, audit.organization_id, audit.operation, audit.purpose, audit.resource_id,\n",
    "    if False and (audit.membership_id, audit.organization_id, audit.operation, audit.purpose, audit.resource_id,\n")
NO_INTENT_LOCK = ("audit", '"SELECT pg_advisory_xact_lock(hashtextextended(%s, 0))",\n            [f"globiq.audit.intent',
                  '"SELECT %s::text",\n            [f"globiq.audit.intent')
NO_REPLAY_REQUALIFICATION_O24 = (
    "recheck", "            receipt = locked_receipt(intent)\n            requalify()\n",
    "            receipt = locked_receipt(intent)\n")
SWALLOW_FAILED_TRANSACTION = (
    M, '    except DatabaseError:\n        raise Unavailable("Comparison transaction unavailable") from None\n',
    "    except DatabaseError:\n        return None\n")
SWALLOW_PRE_TRANSACTION_FAILURE = (
    M, '    except DatabaseError:\n        raise Unavailable("Comparison unavailable") from None\n',
    "    except DatabaseError:\n        return None\n")
MUTANTS = (
    ("o23_replay_attribution_unchecked", NO_ATTRIBUTION_O23, "test_tampered_history_fails_closed_o23"),
    ("o24_replay_attribution_unchecked", NO_ATTRIBUTION_O24, "test_tampered_history_fails_closed_o24"),
    ("receipt_audit_attribution_unchecked", NO_RECEIPT_ATTRIBUTION, "test_tampered_history_fails_closed_o23"),
    ("outcome_recomputation_removed", NO_OUTCOME_RECOMPUTATION, "test_tampered_history_fails_closed_o23"),
    ("o23_orphan_guard_removed", NO_ORPHAN_GUARD_O23, "test_orphan_guard_o23"),
    ("o24_orphan_guard_removed", NO_ORPHAN_GUARD_O24, "test_orphan_guard_o24"),
    ("o23_reconcile_only_ignored", IGNORE_RECONCILE_ONLY_O23, "test_reconcile_only_o23"),
    ("o24_reconcile_only_ignored", IGNORE_RECONCILE_ONLY_O24, "test_reconcile_only_o24"),
    ("o23_command_receipt_not_recorded", NO_RECEIPT_O23, "test_lost_acknowledgement_o23"),
    ("o24_command_receipt_not_recorded", NO_RECEIPT_O24, "test_lost_acknowledgement_o24"),
    ("intent_payload_comparison_removed", NO_PAYLOAD_COMPARISON, "test_intent_conflicts_o23"),
    ("intent_advisory_lock_removed", NO_INTENT_LOCK, "test_concurrent_same_intent_o23"),
    ("o24_replay_requalification_removed", NO_REPLAY_REQUALIFICATION_O24,
     "test_replay_requalified_after_intent_wait_o24"),
    ("failed_transaction_reported_as_no_effect", SWALLOW_FAILED_TRANSACTION, "test_definite_rollback_o23"),
    ("pre_transaction_database_failure_unclassified", SWALLOW_PRE_TRANSACTION_FAILURE,
     "test_unreachable_database_and_reconcile_only_o23"),
)


def apply_mutant(stack, spec):
    from globiq.capabilities.trade_execution.comparison import recheck, services
    from globiq.platform.audit import services as audit

    target, old, new = spec
    modules = {"recheck": recheck, "services": services, "audit": audit}
    module = modules[target]
    source = Path(module.__file__).read_text(encoding="utf-8")
    need(source.count(old) == 1, f"Mutant anchor is not unique in {target}")
    namespace = {"__name__": module.__name__, "__package__": module.__package__,
                 "__file__": module.__file__}
    exec(compile(source.replace(old, new), f"{module.__file__}::mutant", "exec"), namespace)
    for name, value in namespace.items():
        if callable(value) and getattr(value, "__module__", None) == module.__name__:
            original = getattr(module, name, None)
            # Consumers that imported the weakened function by name must see it too.
            for consumer in modules.values():
                if original is not None and getattr(consumer, name, None) is original:
                    stack.enter_context(patch.object(consumer, name, value))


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
    for sibling in ("wp_m3_02", "wp_m3_03", "wp_m3_05", "wp_m3_07"):
        sys.path.insert(0, str(POSTGRES_DIR / sibling))
    from globiq.platform.authorization import case_authority, document_authority, document_read_authority
    from globiq.platform.authorization import extraction_authority, provenance_authority
    from source_cases import seed
    from wp_m4_02.recheck_cases import bind_people
    from wp_m4_06 import recovery_cases
    from wp_m4_06.recovery_cases import RecoveryCases

    m402.qualified_product()
    fixture_dir = identity_runner.ROOT / "tests/fixtures/synthetic/invoice_pl"
    for fixture_id in ("IV-01", "IV-02", "PV-01"):
        name = f"{fixture_id}.content.json"
        (root / name).write_bytes((fixture_dir / name).read_bytes())
        (root / name).chmod(0o400)
    root.chmod(0o500)

    names = sorted(name for name in vars(RecoveryCases) if name.startswith("test_"))
    mutant_keys = {name: f"{name}::{test}" for name, _, test in MUTANTS}

    def switch(database, role, observed_endpoint):
        connection.close()
        connection.settings_dict.update(database)
        settings.DATABASES["default"] = connection.settings_dict
        identity_runner.verify_connection(connection, cluster, role, observed_endpoint)

    with ExitStack() as cleanup:
        cleanup.callback(os.environ.pop, "GLOBIQ_SECRET_KEY", None)
        switch(migrator, MIGRATOR, endpoint)
        call_command("makemigrations", check_changes=True, dry_run=True, interactive=False)
        call_command("migrate", interactive=False, verbosity=0)
        fixtures = seed([*names, *mutant_keys.values()])
        people = {key: bind_people(value) for key, value in fixtures.items() if key != "migration"}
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
            f"proof.identity_comparisonrun TO {RUNNER};",
            database=cluster.name,
        )
        switch(runtime, RUNNER, runtime_endpoint)
        RecoveryCases.root, RecoveryCases.fixture_dir, RecoveryCases.cluster = root, fixture_dir, cluster
        RecoveryCases.inputs = inputs

        def run_cases(tests, *, mutant=None):
            lookup = {test: mutant_keys[mutant] if mutant else test for test in tests}
            RecoveryCases.fixtures = {test: fixtures[value] for test, value in lookup.items()}
            RecoveryCases.people = {test: people[value] for test, value in lookup.items()}
            with ExitStack() as adapters:
                if mutant:
                    apply_mutant(adapters, next(m[1] for m in MUTANTS if m[0] == mutant))
                return unittest.TextTestRunner(verbosity=1 if mutant else 2).run(
                    unittest.TestSuite(RecoveryCases(test) for test in tests)
                )

        result = run_cases(names)
        not_run = [{"case": name, "reason": reason} for name, reason in recovery_cases.NOT_RUN]
        print(json.dumps({"classification": "M402_RECOVERY", "tests": result.testsRun,
                          "failures": len(result.failures), "errors": len(result.errors),
                          "skips": len(result.skipped), "names": names, "not_run": not_run}), flush=True)
        need(result.wasSuccessful() and not result.skipped and result.testsRun == len(names),
             "Mandatory WP-M4-06 case failed, skipped or did not run")

        recovery_cases.NOT_RUN.clear()
        killed = []
        for name, spec, test in MUTANTS:
            outcome = run_cases([test], mutant=name)
            # Only an assertion failure counts. An unrelated error never kills a mutant.
            dead = (outcome.testsRun == 1 and not outcome.skipped and bool(outcome.failures)
                    and not outcome.errors)
            detail = (outcome.failures or outcome.errors)
            first = detail[0][1].strip().splitlines()[-1][:300] if detail else None
            print(json.dumps({"mutant": name, "test": test, "killed": dead,
                              "failures": len(outcome.failures), "errors": len(outcome.errors),
                              "assertion": first}), flush=True)
            killed.append(dead)
        need(all(killed), "A WP-M4-06 mutant survived; the targeted guard is not proven")
        print(json.dumps({"mutants": len(MUTANTS), "killed": sum(killed), "not_run_cases": not_run}), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-id", required=True)
    args = parser.parse_args()
    try:
        verify_environment(args.run_id)
        qualified_oracles()
        inputs = m402.qualified_inputs()
        print(json.dumps({"python": sys.version.split()[0], "django": version("Django"),
                          "psycopg": version("psycopg"), "image": IMAGE, "reuse_scope": SCOPE}), flush=True)
    except (ProofError, OSError, ValueError, KeyError) as exc:
        print(f"Blocked WP-M4-06 inputs or environment: {exc}", flush=True)
        return 2

    def proof(cluster):
        with TemporaryDirectory(prefix="wp-m4-06-recovery-") as directory:
            root = Path(directory)
            try:
                exercise(cluster, root, inputs)
            finally:
                root.chmod(0o700)

    docker("pull", IMAGE, timeout=180)
    errors = lifecycle(args.run_id, proof)
    print(json.dumps({"wp": "WP-M4-06", "cleanup_and_run_errors": errors}), flush=True)
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main())
