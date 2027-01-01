"""Break a temporary COPY of the code on purpose, and require that an exercise notices.

    python tests/integration/vs001_session/deliberate_defects.py [name ...]

Each defect gets its own copy and its own private temporary PostgreSQL 17 cluster. The working tree is never changed.
A developer check of one machine, not product evidence.
"""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import shutil
import socket
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[3]
PLATFORM = "apps/api/src/globiq/platform"
COMMANDS, CLOCK = "identity/membership/services.py", "identity/clock.py"
RESOLVER = "authorization/trusted_context.py"
BINDING = "authorization/enforcement.py"
EVIDENCE = "audit/evidence.py"
TENANCY, ISOLATION = "identity/tenancy.py", "identity/migrations/0020_tenant_isolation.py"
CASES = "../capabilities/trade_execution/cases/services.py"
DOCUMENTS = "../capabilities/trade_execution/documents/services.py"
OUTAGE = ["test_an_outage_after_the_lookup_never_tells_which_object_exists"]
EXPIRY = "test_et01_expiry_during_the_last_lock_wait"
ADMIN = "admin_now(context, actor_id, org_id)\n"
# The check after the effect, removed from each of the four functions.
UNCHECKED_EFFECT = [
    (COMMANDS, "            check_session()  # The slug insert may have waited.\n", ""),
    (COMMANDS, '"adminGrant": True})\n            check_session()\n', '"adminGrant": True})\n'),
    (COMMANDS, f'before=0, after=1)\n            {ADMIN}', 'before=0, after=1)\n'),
    (EVIDENCE, "actor = operation.qualify()", "actor = operation.actor"),  # The evidence checks once more.
    (COMMANDS, 'str(invitation.pk)})\n            qualified()\n', 'str(invitation.pk)})\n'),
    (COMMANDS, f'after=member.revision)\n    {ADMIN}', 'after=member.revision)\n'),
]
LOCK_ENROLLMENT = ("            enrollment = FounderBootstrap.objects.select_for_update()"
                   ".filter(user_id=actor_id).first()\n")
DEFECTS = {  # name: (patches of (file, text, replacement), tests that must each fail)
    "no check after the effect": (UNCHECKED_EFFECT, [
        "test_expiry_during_a_wait_of_the_audit_insert",
        "test_expiry_while_an_insert_waits_for_the_same_company_name"]),
    "checks only before the wait": ([
        *UNCHECKED_EFFECT,
        (COMMANDS, f"{LOCK_ENROLLMENT}            check_session()\n",
         f"            check_session()\n{LOCK_ENROLLMENT}"),
        (COMMANDS, f"                org = locked_org(org_id)\n                issuer = {ADMIN}",
         f"                issuer = {ADMIN}                org = locked_org(org_id)\n"),
        (COMMANDS, '            org = locked_org(candidate["organization_id"])\n',
         '            check_session()\n            org = locked_org(candidate["organization_id"])\n'),
        (COMMANDS, "now = qualified()", "now = database_now()"),
        (COMMANDS, "\n        org = locked_org(org_id)\n        member = ",
         f"\n        {ADMIN}        org = locked_org(org_id)\n        member = "),
        (COMMANDS, f"        ).first()\n        actor = {ADMIN}", "        ).first()\n        actor = context.actor\n"),
    ], [EXPIRY]),
    "transaction clock for sessions": ([(CLOCK, 'template = "clock_timestamp()"', 'template = "CURRENT_TIMESTAMP"')],
                                       [EXPIRY]),
    "transaction clock for audit times": ([(CLOCK, "SELECT clock_timestamp()", "SELECT CURRENT_TIMESTAMP")],
                                          ["test_audit_time_is_the_database_clock_after_the_wait"]),
    "404 for an ended session": ([(COMMANDS, "            raise SessionEnded\n        if", "            raise Denied\n        if"),
                                  (BINDING, "            raise SessionEnded\n", "            raise Denied\n")],
                                 [EXPIRY]),
    "another membership accepted": ([(RESOLVER, "if self._origin is not None and self._origin != origin:", "if False:")],
                                    ["test_under_lock_keeps_the_original_actor"]),
    "outage reported as no membership": ([(RESOLVER, "return _unknown(Reason.AUTHORITY_UNAVAILABLE)",
                                           "return _deny(Reason.NO_ACTIVE_MEMBERSHIP)")],
                                         ["test_an_unreadable_fact_is_an_outage_and_never_a_missing_right"]),
    "revoked grant counted": ([(ISOLATION, " AND g.revoked_at IS NULL", "")],
                              ["test_roles_and_admin_grants_are_separate_and_current",
                               "test_an_admin_grant_revoked_during_the_wait_denies_the_command"]),
    "second account of the administrator accepted": ([(COMMANDS, "is None or eligibility.same_person(", "is None or False and eligibility.same_person(")],
                                                     ["test_a_command_acts_on_another_active_person_only"]),
    "effect kept without its evidence": ([
        (EVIDENCE, "            raise\n\n    return kept", "            return None\n\n    return kept"),
        (EVIDENCE, "            return record(*args, **facts)\n",
         "            from django.db import transaction\n            with transaction.atomic():\n"
         "                return record(*args, **facts)\n")],
        ["test_effect_audit_receipt_and_evidence_are_kept_together_or_not_at_all",
         "test_an_upload_and_a_version_are_kept_with_their_records_or_not_at_all"]),
    "receipt of an earlier case ignored": ([
        (CASES, "prior = locked_create_receipt(member.user_id, key)", "prior = None")],
        ["test_a_hundred_equal_requests_have_one_effect_and_one_record"]),
    "receipt of an earlier upload ignored": ([
        (DOCUMENTS, "prior = locked_create_receipt(member.user_id, key)", "prior = None")],
        ["test_a_concurrent_upload_and_commit_have_one_effect_and_one_record",
         "test_a_lost_answer_of_an_upload_or_a_version_is_found"]),
    "list with the cases of every company": ([
        (CASES, "queryset = _cases(member).filter(pk__in=visible)", "queryset = TradeCase.objects.all()")],
        ["test_two_companies_with_the_same_case_name_stay_apart"]),
    "document in a case of another company accepted": ([
        ("identity/migrations/0005_document_intake.py",
         '"document_case_scope_fk", "document", "tradecase", "organization_id, case_id", "organization_id, id"',
         '"document_case_scope_fk", "document", "tradecase", "case_id", "id"')],
        ["test_two_companies_with_the_same_case_name_stay_apart"]),
    "latest version used for old evidence": ([(EVIDENCE, "return following is None or moment < following.effective_from",
                                               "return following is None")],
                                             ["test_old_evidence_uses_the_versions_of_its_moment"]),
    "effect not compared": ([(EVIDENCE, "receipts[0].actor_id, receipts[0].effect_id)", "receipts[0].actor_id, row.effect_id)")],
                            ["test_a_record_that_does_not_match_is_unknown_and_is_not_repaired"]),
    "first of two memberships chosen": ([(RESOLVER, "len(grant.memberships) > 1 or ", "")],
                                        ["test_two_active_memberships_are_inconsistent_and_none_is_chosen"]),
    "policies not forced": ([(ISOLATION, 'yield f"ALTER TABLE {table} FORCE ROW LEVEL SECURITY;"', 'yield ""')],
                            ["test_the_catalog_protects_five_models_and_every_table_has_a_class"]),
    "a second policy widens the tenant": ([(ISOLATION, "AS RESTRICTIVE USING", "AS PERMISSIVE USING")],
                                          ["test_a_broad_permissive_policy_opens_nothing"]),
    "one table without its policy": ([(ISOLATION, '    ("identity_admingrant", GRANTED,', '    ("identity_admingrant", "true",')],
                                     ["test_each_command_on_each_table_stays_in_the_proven_company",
                                      "test_without_a_proof_nothing_is_seen_or_written"]),
    "signature not compared": ([(ISOLATION, "OR part[7] <> encode", "OR false AND part[7] <> encode")],
                               ["test_a_forged_changed_expired_or_replayed_proof_shows_nothing"]),
    "proof of an earlier transaction accepted": ([
        (ISOLATION, "OR part[5] IS DISTINCT FROM pg_current_xact_id_if_assigned()::text", "OR false")],
        ["test_a_forged_changed_expired_or_replayed_proof_shows_nothing"]),
    "proof without an end": ([(ISOLATION, "OR part[6]::bigint <= extract(epoch FROM clock_timestamp())", "OR false")],
                             ["test_a_forged_changed_expired_or_replayed_proof_shows_nothing"]),
    "wrong key looks like no rows": ([(TENANCY, "if cursor.fetchone()[0] != str(subject):", "if False:")],
                                     ["test_a_missing_or_different_key_is_an_outage_and_not_an_empty_company"]),
    "key written to the server log": ([(TENANCY, "SET LOCAL log_statement = 'none'", "SET LOCAL log_statement = 'all'")],
                                      ["test_preparing_the_isolation_never_writes_the_key_to_the_server_log"]),
    "worker with a membership accepted": ([
        ("authorization/extraction_worker_authority.py", "            or tenancy.has_membership(actor)\n", "")],
        ["test_the_worker_keeps_its_guards_and_sees_its_own_company_only"]),
    "invitation from another company accepted": ([
        (ISOLATION, 'migrations.RunSQL(ISSUER, "ALTER TABLE identity_invitation DROP CONSTRAINT invitation_issuer_scope;")',
         "migrations.RunSQL('SELECT 1', '')")],
        ["test_an_issuer_of_another_company_is_refused_for_everyone"]),
    "a proof that outlives its transaction in the pool": ([
        (ISOLATION, "OR part[5] IS DISTINCT FROM pg_current_xact_id_if_assigned()::text", "OR false"),
        (TENANCY, "(SELECT set_config(%s, %s, true))", "(SELECT set_config(%s, %s, false))")],
        ["test_the_next_borrower_of_the_same_connection_finds_no_company"]),
    "an earlier proof replayed in the pool": ([
        (ISOLATION, "OR part[5] IS DISTINCT FROM pg_current_xact_id_if_assigned()::text", "OR false")],
        ["test_a_proof_of_the_last_borrower_opens_nothing"]),
    "pool without a health check": ([("../config/database.py", '"CONN_HEALTH_CHECKS": True', '"CONN_HEALTH_CHECKS": False')],
                                    ["test_a_connection_that_the_server_ended_is_replaced"]),
    # One defect for each place where a known object could answer an outage and a missing one a 404.
    "outage of an existing case reported": ([
        (CASES, "        with private_lookup():  # Until the case is disclosed,", "        if True:  #")], OUTAGE),
    "outage of an upload's case reported": ([
        (DOCUMENTS, "        with private_lookup():  # The case was found,", "        if True:  #")], OUTAGE),
    "outage of an upload lookup reported": ([
        (DOCUMENTS, "        with private_lookup():\n            upload = UploadIntent.objects.filter(\n"
                    "                pk=upload_id, organization_id=member",
         "        if True:\n            upload = UploadIntent.objects.filter(\n"
         "                pk=upload_id, organization_id=member")], OUTAGE),
    "outage of an existing upload reported": ([
        (DOCUMENTS, "        with private_lookup():\n            case_grant, decisions", "        if True:\n            case_grant, decisions")],
        OUTAGE),
    "outage of an existing member reported": ([
        (COMMANDS, "    with private_lookup():  # Until the target is accepted,", "    if True:  #")], OUTAGE),
    "outage of an existing recipient reported": ([
        (COMMANDS, "            with private_lookup():  # Until the recipient is accepted,", "            if True:  #")], OUTAGE),
}


def one(name):
    """Runs in its own process, against the copy only. Returns the tests that did not notice the defect."""
    import unittest

    patches, tests = DEFECTS[name]
    with TemporaryDirectory(prefix="defect-") as folder:
        copy = Path(folder)
        for part in ("apps/api/src", "scripts/dev", "tests/integration/vs001_session", "tests/fixtures/synthetic",
                     "tests/integration/postgres/wp_m3_01/fixtures", "packages/contracts/vs-001/contracts"):
            shutil.copytree(ROOT / part, copy / part, ignore=shutil.ignore_patterns("__pycache__"))
        for file, text, replacement in patches:
            path = copy / PLATFORM / file
            source = path.read_text(encoding="utf-8")
            if source.count(text) != 1:
                raise SystemExit(f"{name}: the text to replace was found {source.count(text)} times in {file}")
            path.write_text(source.replace(text, replacement), encoding="utf-8")
        sys.path[0] = str(copy / "tests/integration/vs001_session")
        import developer_postgres
        if not Path(developer_postgres.__file__).is_relative_to(copy):
            raise SystemExit("The copy was not used")
        unnoticed = []

        def chosen(suite):
            import membership_effects
            cases = {case._testMethodName: case for case in suite}
            every = membership_effects.COMMANDS
            for test in tests:
                # A test stops at its first failing command, so the expiry test runs once for each command.
                for command in every if test == EXPIRY else (None,):
                    if command:
                        membership_effects.EffectTime.each.__defaults__ = ((command,),)
                    result = unittest.TextTestRunner().run(unittest.TestSuite([type(cases[test])(test)]))
                    if result.testsRun != 1 or result.errors or result.skipped:
                        raise RuntimeError(f"Invalid mutation run: {test}, {command}")
                    if not result.failures:
                        unnoticed.append((test, command))
                membership_effects.EffectTime.each.__defaults__ = (every,)

        local = developer_postgres.local
        local.STATE = copy / "state"
        local.CLUSTER = local.STATE / "pgdata"
        with socket.socket() as probe:
            probe.bind(("127.0.0.1", 0))
            port = probe.getsockname()[1]
        with local.database(port):
            from django.db import connections
            try:
                with developer_postgres.membership_suite() as suite:
                    chosen(suite)
            finally:
                connections.close_all()
    return unnoticed


def main():
    if sys.argv[1:2] == ["--one"]:
        unnoticed = one(sys.argv[2])
        print("UNNOTICED" if unnoticed else "NOTICED", unnoticed or "", flush=True)
        return int(bool(unnoticed))
    names = sys.argv[1:] or list(DEFECTS)

    def run(name):
        done = subprocess.run([sys.executable, __file__, "--one", name], capture_output=True, text=True)
        verdict = (done.stdout.strip().splitlines() or ["NO RESULT"])[-1]
        noticed = done.returncode == 0 and verdict == "NOTICED"
        print(f"{'noticed' if noticed else 'NOT NOTICED'}: {name}", flush=True)
        if not noticed:
            print(verdict, done.stderr[-1500:], flush=True)
        return noticed

    with ThreadPoolExecutor(4) as pool:
        noticed = list(pool.map(run, names))
    print(f"LOCAL_DEVELOPER_CHECK: {sum(noticed)} of {len(names)} deliberate defects noticed", flush=True)
    return int(not all(noticed))


if __name__ == "__main__":
    sys.exit(main())
