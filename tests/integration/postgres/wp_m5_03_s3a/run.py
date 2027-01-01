"""Verify migration 0017 (the PARTIAL_RESULT attempt pair) on disposable PostgreSQL.

Exit 0: every mandatory case passed and every mutant was killed. Exit 1: a case, a mutant check or cleanup failed.
Exit 2: BLOCKED_ENV, never a pass.
"""

import argparse
import hashlib
import importlib
from importlib.metadata import version
from importlib.util import module_from_spec, spec_from_file_location
import io
import json
import os
from pathlib import Path
import secrets
import sys
from tempfile import TemporaryDirectory
import types
from uuid import uuid4
import unittest

HERE = Path(__file__).resolve().parent
spec = spec_from_file_location("wp_m3_05_runner", HERE.parent / "wp_m3_05/run.py")
extraction_runner = module_from_spec(spec)
spec.loader.exec_module(extraction_runner)
provenance_runner = extraction_runner.provenance_runner
source_runner = provenance_runner.source_runner
identity_runner = source_runner.identity_runner
case_runner = source_runner.case_runner
intake_runner = source_runner.intake_runner

from wp_m2_01 import IMAGE, MIGRATOR, RUNNER, ProofError, docker, lifecycle, need, verify_environment

MIGRATION = "0017_extraction_partial_result"
PREDECESSOR = "0016_finding"
MIGRATION_MODULE = f"globiq.platform.identity.migrations.{MIGRATION}"
PARTIAL_ROW = "UPDATE identity_extractionattempt SET state='FAILED', revision=2, source_state='VERIFIED', " \
              "failure_code='PARTIAL_RESULT', result_digest='', result_grant_id=%s WHERE id=%s"

GUARD_CALL = "        migrations.RunPython(migrations.RunPython.noop, protect_partial_results),\n"
REMOVE_OLD = '        migrations.RemoveConstraint(model_name="extractionattempt", name="extract_attempt_lifecycle"),\n'
NEW_PAIR = '\n                    | models.Q(source_state="VERIFIED", failure_code="PARTIAL_RESULT")'
OLD_PAIR = '\n                    | models.Q(source_state="VERIFIED", failure_code="INVALID_RESULT")'
GUARD_SQL = "WHERE failure_code = 'PARTIAL_RESULT'"
GUARD_RAISE = 'raise RuntimeError("Partial extraction results exist; reversal refused")'

# (name, edits as (exact old text, new text) pairs, tests that must fail).
MUTANTS = (
    ("guard_removed", ((GUARD_CALL, ""),), ("test_reverse_refused_with_partial_row_and_schema_unchanged",)),
    ("guard_runs_last_on_reverse",
     ((GUARD_CALL, ""), ("    operations = [\n", "    operations = [\n" + GUARD_CALL)),
     ("test_reverse_refused_with_partial_row_and_schema_unchanged",)),
    ("guard_never_raises", ((GUARD_RAISE, "pass"),),
     ("test_reverse_refused_with_partial_row_and_schema_unchanged",)),
    ("guard_message_changed", ((GUARD_RAISE, 'raise RuntimeError("reversal refused")'),),
     ("test_reverse_refused_with_partial_row_and_schema_unchanged",)),
    ("guard_checks_wrong_code", ((GUARD_SQL, "WHERE failure_code = 'INVALID_RESULT'"),),
     ("test_reverse_refused_with_partial_row_and_schema_unchanged",)),
    ("guard_refuses_every_populated_table", ((GUARD_SQL, ""),),
     ("test_reverse_without_partial_row_restores_old_constraint",)),
    ("new_pair_dropped", ((NEW_PAIR, ""),),
     ("test_new_pair_accepted", "test_constraint_name_and_definition")),
    ("new_pair_accepts_any_source_state",
     ((NEW_PAIR, '\n                    | models.Q(failure_code="PARTIAL_RESULT")'),),
     ("test_partial_result_rejected_in_every_other_combination",)),
    ("existing_invalid_result_pair_dropped", ((OLD_PAIR, ""),), ("test_old_pairs_behave_as_before",)),
    ("existing_source_unavailable_pair_widened",
     (('models.Q(source_state="UNAVAILABLE", failure_code="SOURCE_UNAVAILABLE")',
       'models.Q(failure_code="SOURCE_UNAVAILABLE")'),),
     ("test_old_pairs_behave_as_before",)),
    ("failed_branch_allows_a_result_digest",
     (('models.Q(state="FAILED", revision=2, result_grant__isnull=False, result_digest="")',
       'models.Q(state="FAILED", revision=2, result_grant__isnull=False)'),),
     ("test_partial_result_rejected_in_every_other_combination",)),
    ("new_constraint_renamed", (('            ), name="extract_attempt_lifecycle"),\n        ),',
                                 '            ), name="extract_attempt_lifecycle_v2"),\n        ),'),),
     ("test_constraint_name_and_definition",)),
    ("old_constraint_not_removed", ((REMOVE_OLD, ""),), ("FORWARD",)),
)


class Rollback(Exception):
    pass


def proof(cluster):
    with TemporaryDirectory(prefix="wp-m5-03-s3a-") as temp:
        root = Path(temp)
        try:
            exercise(cluster, root)
        finally:
            root.chmod(0o700)


def exercise(cluster, root):
    import django
    from django.conf import settings
    from django.core.management import call_command
    from django.db import connection, connections, transaction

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
        "CASE_MANIFEST_PATH": str(case_runner.FIXTURE),
        "DOCUMENT_AUTHORITY_KEY": secrets.token_urlsafe(64),
        "DOCUMENT_READ_AUTHORITY_KEY": secrets.token_urlsafe(64),
        "PROVENANCE_AUTHORITY_KEY": secrets.token_urlsafe(64),
        "EXTRACTION_AUTHORITY_KEY": secrets.token_urlsafe(64),
        "DOCUMENT_FIXTURE_ROOT": str(root),
    })
    django.setup()
    sys.path.insert(0, str(HERE.parent / "wp_m3_02"))
    sys.path.insert(0, str(HERE.parent / "wp_m3_03"))
    sys.path.insert(0, str(HERE.parent / "wp_m3_05"))
    sys.path.insert(0, str(HERE))
    from globiq.capabilities.trade_execution.documents import provenance
    from globiq.capabilities.trade_execution.documents.extraction_models import (
        SUBMIT, ExtractionAttempt, ExtractionGrant, FieldCandidate,
    )
    from globiq.capabilities.trade_execution.documents.models import Document, DocumentVersion
    from globiq.capabilities.trade_execution.documents.staging import EXTRACTION_FIXTURES, read_extraction_source
    from globiq.platform.audit.models import AuditDecisionRecord, CommittedIntent
    from globiq.platform.authorization import case_authority, document_authority, document_read_authority
    from globiq.platform.authorization import extraction_authority, provenance_authority
    from globiq.platform.identity.membership.models import Membership, Organization
    from extraction_cases import ExtractionCases
    from source_cases import SourceCases, seed
    import constraint_cases as cases

    fixture_dir = identity_runner.ROOT / "tests/fixtures/synthetic/invoice_pl"
    for fixture_id in EXTRACTION_FIXTURES:
        name = f"{fixture_id}.content.json"
        (root / name).write_bytes((fixture_dir / name).read_bytes())
        (root / name).chmod(0o400)
    root.chmod(0o500)
    print(json.dumps({"fixture_sha256": {
        name: {"sha256": read_extraction_source(name, fixture.family)[0].digest, "bytes": fixture.byte_count}
        for name, fixture in sorted(EXTRACTION_FIXTURES.items())
    }}), flush=True)

    def switch(database, role, observed_endpoint):
        connection.close()
        connection.settings_dict.update(database)
        settings.DATABASES["default"] = connection.settings_dict
        identity_runner.verify_connection(connection, cluster, role, observed_endpoint)

    def snapshot(*models):
        return tuple(list(model.objects.order_by("pk").values()) for model in models)

    def migrate(*target):
        call_command("migrate", *target, interactive=False, verbosity=0)

    history = (Organization, Membership, Document, DocumentVersion, AuditDecisionRecord, CommittedIntent,
               ExtractionGrant, ExtractionAttempt, FieldCandidate)
    roles = []
    try:
        identity_runner.verify_connection(connection, cluster, MIGRATOR, endpoint)
        call_command("makemigrations", check_changes=True, dry_run=True, interactive=False)
        print("makemigrations --check: no model drift against migration 0017", flush=True)

        # The two definitions, captured from the real database, are the oracle for every later comparison.
        migrate("identity", PREDECESSOR)
        before_def = cases.definition()
        migrate()
        after_def = cases.definition()
        need(len(before_def) == 1 and len(after_def) == 1, "Expected one lifecycle constraint at each revision")
        need("PARTIAL_RESULT" not in before_def[0] and after_def[0].count("PARTIAL_RESULT") == 1,
             "The lifecycle constraint did not change as designed")
        print(json.dumps({"constraint": cases.CONSTRAINT, "definition_0016": before_def[0],
                          "definition_0017": after_def[0]}), flush=True)

        fixtures = seed([])
        for role, runner, provision in (
            (case_authority.CUSTODIAN, case_runner, case_runner.setup_roles),
            (document_authority.CUSTODIAN, intake_runner, intake_runner.setup_role),
            (document_read_authority.CUSTODIAN, source_runner, source_runner.setup_role),
            (provenance_authority.CUSTODIAN, provenance_runner, provenance_runner.setup_role),
        ):
            roles.append((role, provision(cluster, role), runner.remove_role))
        role = extraction_authority.CUSTODIAN
        roles.append((role, extraction_runner.setup_role(cluster, role), extraction_runner.remove_role))

        switch(runtime, RUNNER, runtime_endpoint)
        baseline = SourceCases()
        baseline.bind(fixtures["migration"])
        source_version = baseline.make_version()
        baseline.grant(source_version)
        with baseline.intake.custodian(provenance_authority.CUSTODIAN):
            provenance_authority.provision(
                **baseline.grant_args(source_version), action=provenance_authority.SUBMIT, using="custody",
            )
        provenance.submit(
            baseline.request(), **baseline.args(source_version), preparer_membership_id=baseline.actors["reviewer"].pk,
            expected_revision=1, key=str(uuid4()),
        )
        extraction = ExtractionCases()
        extraction.cluster, extraction.root, extraction.fixture_dir = cluster, root, fixture_dir
        extraction.fixtures = {"runTest": fixtures["migration"]}
        extraction.setUp()
        _, attempt_id = extraction.prepare(source_version)
        attempt = ExtractionAttempt.objects.get(pk=attempt_id)
        grant = ExtractionGrant.objects.get(attempt_id=attempt_id, action=SUBMIT)
        need((attempt.state, attempt.revision, attempt.source_state, attempt.failure_code) ==
             ("REQUESTED", 1, "UNCHECKED", ""), "The proof attempt is not a fresh REQUESTED attempt")
        need(attempt.version_id == grant.version_id and attempt.membership_id == grant.membership_id,
             "The proof grant does not match the proof attempt")

        switch(migrator, MIGRATOR, endpoint)
        identity_runner.sign_in_fixture.clear()  # Every step below reverses past migration 0018.
        cases.STATE.update(attempt=attempt_id, grant=grant.pk, before_def=before_def, after_def=after_def)
        names = unittest.defaultTestLoader.getTestCaseNames(cases.PartialResultCases)
        result = unittest.TextTestRunner(verbosity=2).run(
            unittest.defaultTestLoader.loadTestsFromTestCase(cases.PartialResultCases),
        )
        need(result.wasSuccessful() and not result.skipped and result.testsRun == len(names),
             "A mandatory PARTIAL_RESULT case failed, skipped or did not run")

        # Committed proof on populated history: reverse without a PARTIAL_RESULT row, then apply again.
        historical = snapshot(*history)
        need(all(historical[-3:-1]), "Populated reversal proof requires extraction history")
        migrate("identity", PREDECESSOR)
        need(cases.definition() == before_def and snapshot(*history) == historical,
             "Reversal changed the old constraint or the history")
        need(cases.try_update("FAILED", 2, "VERIFIED", "PARTIAL_RESULT", True, "") == cases.CONSTRAINT,
             "PARTIAL_RESULT is still accepted after reversal")
        migrate()
        need(cases.definition() == after_def and snapshot(*history) == historical,
             "Reapplication changed the new constraint or the history")
        print("Migration 0017: committed reversal on populated history restored the old constraint, "
              "reapplication restored the new one, history unchanged", flush=True)

        # Mutants. Every trial runs inside a transaction that is rolled back, so no mutant leaves a trace.
        original = importlib.import_module(MIGRATION_MODULE)
        path = Path(original.__file__)
        source = path.read_text(encoding="utf-8")

        def trial(edits, expected):
            patched = source
            for old, new in edits:
                need(patched.count(old) == 1, f"Mutant anchor is not unique: {old!r}")
                patched = patched.replace(old, new)
            module = types.ModuleType(MIGRATION_MODULE)
            module.__dict__.update(__package__=original.__package__, __file__=str(path))
            exec(compile(patched, f"{path}::mutant", "exec"), module.__dict__)
            failed = []
            try:
                with transaction.atomic():
                    migrate("identity", PREDECESSOR)
                    sys.modules[MIGRATION_MODULE] = module
                    try:
                        migrate()
                    except Exception as exc:
                        failed.append("FORWARD")
                        raise Rollback from exc
                    stream = io.StringIO()
                    outcome = unittest.TextTestRunner(stream=stream, verbosity=0).run(
                        unittest.defaultTestLoader.loadTestsFromTestCase(cases.PartialResultCases))
                    failed += sorted(str(test).split(" ")[0] for test, _ in [*outcome.failures, *outcome.errors])
                    raise Rollback
            except Rollback:
                pass
            finally:
                sys.modules[MIGRATION_MODULE] = original
            return failed

        control = trial((), ())
        need(not control, f"The unmodified migration failed its own cases: {control}")
        table = []
        for name, edits, expected in MUTANTS:
            failed = trial(edits, expected)
            killed = all(test in failed for test in expected)
            table.append({"mutant": name, "killed": killed, "killing_cases": expected, "failing_cases": failed})
            print(json.dumps(table[-1]), flush=True)
        need(all(row["killed"] for row in table), "A mutant survived: " + ", ".join(
            row["mutant"] for row in table if not row["killed"]))
        need(cases.definition() == after_def and snapshot(*history) == historical,
             "A mutant trial left a trace in the database")
        print("Migration 0017: control passed, every mutant killed, database unchanged by the trials", flush=True)

        # Committed refusal, last: a PARTIAL_RESULT row is a permanent fact, so nothing runs after this.
        with connection.cursor() as cursor:
            row = cases.insert("REQUESTED", 1, "UNCHECKED", "", False, "")
            cursor.execute(PARTIAL_ROW, [grant.pk, row])
            need(cursor.rowcount == 1, "The PARTIAL_RESULT proof row was not written")
        historical = snapshot(*history)
        try:
            migrate("identity", PREDECESSOR)
        except RuntimeError as exc:
            need(str(exc) == cases.REFUSED, "Wrong reversal failure")
        else:
            raise ProofError("Reversal ran with a PARTIAL_RESULT row")
        need(cases.definition() == after_def and snapshot(*history) == historical,
             "Refused reversal changed the schema or the history")
        print("Migration 0017: committed reversal with a PARTIAL_RESULT row refused, schema and history unchanged",
              flush=True)
        print(json.dumps({
            "wp": "WP-M5-03-S3a", "passed": result.testsRun, "mutants_killed": len(table),
            "evidence_class": "EXECUTED_PRODUCT",
            "not_run": ["any writer of PARTIAL_RESULT (none exists in S3a)", "the receiving function, validator, "
                        "worker paths, producers, providers, real data, production"],
        }), flush=True)
    finally:
        connections.close_all()
        os.environ.pop("GLOBIQ_SECRET_KEY", None)
        for role, oid, remove in reversed(roles):
            remove(cluster, role, oid)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-id", required=True)
    args = parser.parse_args()
    try:
        verify_environment(args.run_id)
    except ProofError as exc:
        print(exc)
        return 2

    api = identity_runner.API
    paths = {
        "migration": api / f"src/globiq/platform/identity/migrations/{MIGRATION}.py",
        "cases": HERE / "constraint_cases.py",
        "lock": api / "requirements.lock",
    }
    print(json.dumps({
        "python": sys.version.split()[0], "django": version("Django"), "psycopg": version("psycopg"),
        "image": IMAGE, **{f"{name}_sha256": hashlib.sha256(path.read_bytes()).hexdigest()
                           for name, path in paths.items()},
    }), flush=True)
    docker("pull", IMAGE, timeout=180)
    errors = lifecycle(args.run_id, proof)
    print(json.dumps({"wp": "WP-M5-03-S3a", "cleanup_and_run_errors": errors}), flush=True)
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main())
