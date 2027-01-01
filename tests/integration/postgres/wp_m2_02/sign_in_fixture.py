"""Email credentials for the synthetic users of every suite that signs in (VS-001).

The suites create users by username. The product signs in with a verified email only, so this
module enrolls each user under `<username>@example.test`, as the database administrator of the
disposable cluster. The runtime role receives only what a sign-in needs. It never gets a write
on the credential table.

Migration 0018 refuses its reversal while a credential exists, and 0019 while kept evidence exists. A
runner that proves an older migration calls clear() first, so both guards stay whole and the older
guard is reached.

Tenant isolation (migration 0020) needs a key and an administrator's step after each migration, as in a
deployment. The two migration signals do both here: they remove the key before a migration, and they
prepare the isolation after it. The runtime role is never a member of another role and never skips a policy.
The MIGRATOR of the disposable cluster may skip them, so that a suite can seed and check two companies. A
custodian that it becomes with SET ROLE may not.
"""
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
import os
import secrets
from threading import Event, Lock
from time import monotonic, sleep
from unittest.mock import patch

from wp_m2_01 import MIGRATOR, RUNNER

os.environ.setdefault("GLOBIQ_TENANT_PROOF_KEY", secrets.token_urlsafe(48))  # Before the settings are read.
KEY_TABLE = "identity_tenantproofkey"

_state = {"cluster": None, "enrolled": frozenset()}
_lock = Lock()


def bind(cluster):
    if _state["cluster"] is not cluster:
        from django.db.models.signals import post_migrate, pre_migrate

        _state.update(cluster=cluster, enrolled=frozenset())
        pre_migrate.connect(close_isolation, dispatch_uid="close_isolation")
        post_migrate.connect(open_isolation, dispatch_uid="open_isolation")
        migrator_skips_policies(True)


def migrator_skips_policies(allowed):
    cluster = _state["cluster"]
    cluster.admin(f"ALTER ROLE {MIGRATOR} {'BYPASSRLS' if allowed else 'NOBYPASSRLS'};", database=cluster.name)


def close_isolation(sender=None, using="default", **_):
    """In the migrating connection itself, so that it also works inside a transaction."""
    from django.db import connections

    if sender is None or sender.label == "identity":
        with connections[using].cursor() as cursor:
            cursor.execute("SELECT to_regclass(%s) IS NOT NULL", [KEY_TABLE])
            if cursor.fetchone()[0]:
                cursor.execute(f"DELETE FROM {KEY_TABLE}")


def open_isolation(sender=None, using="default", **_):
    """As the administrator. An uncommitted migration is not visible to it, so nothing is prepared for one."""
    from django.db import connections
    from globiq.platform.identity import tenancy

    if sender is not None and sender.label != "identity" or connections[using].in_atomic_block:
        return
    if _admin(f"SELECT to_regclass('{KEY_TABLE}') IS NOT NULL;").strip() == "t":
        *setup, insert = tenancy.provisioning("proof")
        # The guarded cluster uses psql on stdin. COPY data is separate from the logged query text.
        inner, outer = tenancy.proof_parameters()
        insert = insert.replace("VALUES (true, %s, %s)",
                                "SELECT true, decode(i,'hex'), decode(o,'hex') FROM pg_temp.pads WHERE true")
        _admin("BEGIN;" + "".join(setup) + "CREATE TEMP TABLE pads(i text, o text) ON COMMIT DROP;\n"
               "COPY pg_temp.pads FROM STDIN;\n" + inner.hex() + "\t" + outer.hex() + "\n\\.\n" + insert + "COMMIT;")


def enter(organization_id):
    """For a case that calls an internal port directly: its owner would have proven the company already."""
    from globiq.platform.identity import tenancy

    tenancy.enter(organization_id, tenancy.Basis.ACTOR)


def enter_company_of(user_id):
    """For a synthetic owner: the resolver names the person's company, as the trusted context does."""
    from django.db import connection
    from globiq.platform.identity import tenancy

    tenancy.prove_actor(user_id)
    with connection.cursor() as cursor:
        cursor.execute("SELECT globiq_own_memberships()->0->>'organization_id'")
        [organization_id] = cursor.fetchone()
    if organization_id is not None:
        enter(organization_id)


def _admin(statements):
    cluster = _state["cluster"]
    cluster.verify_receipt(cluster.receipt)
    return cluster.admin("SET search_path TO proof, pg_catalog; " + statements, database=cluster.name)


def enrolled(username):
    """The verified address of a synthetic user. The first call enrolls every user that exists."""
    with _lock:
        if username not in _state["enrolled"]:
            names = _admin(f"""
                GRANT SELECT ON identity_emailcredential TO {RUNNER};
                -- Every protected operation reads its whole trusted context in one statement.
                GRANT SELECT ON identity_admingrant TO {RUNNER};
                GRANT SELECT, INSERT ON identity_signinfailure TO {RUNNER};
                GRANT USAGE ON identity_signinfailure_id_seq TO {RUNNER};
                -- The kept authorization evidence of a protected change, and the signal of a refused try.
                GRANT SELECT ON identity_policyversion, identity_membershipversion TO {RUNNER};
                GRANT SELECT, INSERT ON identity_rightsversion TO {RUNNER};
                GRANT INSERT ON identity_authorizationevidence, identity_refusalsignal TO {RUNNER};
                INSERT INTO identity_emailcredential(user_id, email_key, state, created_at, verified_at)
                    SELECT id, lower(username) || '@example.test', 'VERIFIED', clock_timestamp(), clock_timestamp()
                    FROM auth_user ON CONFLICT DO NOTHING;
                SELECT username FROM auth_user;
            """)
            _state["enrolled"] = frozenset(names.splitlines())
            if username not in _state["enrolled"]:
                raise AssertionError("Unknown synthetic user")
    return f"{username.lower()}@example.test"


def clear():
    """Before a reversal: remove the synthetic credentials and evidence, if any suite step created them, and the key."""
    with _lock:
        if _state["enrolled"]:
            _admin("DELETE FROM identity_emailcredential; TRUNCATE identity_authorizationevidence;")
            _state["enrolled"] = frozenset()
    close_isolation()


def evidence_count(organization_id, action):
    """Rows that the owner of the tables sees. RUNNER cannot read them."""
    from globiq.platform.audit.evidence_models import AuthorizationEvidence

    return AuthorizationEvidence.objects.using("custody").filter(organization_id=organization_id, action=action).count()


@contextmanager
def rejected_insert(table, constraint=None):
    """Require the intended PostgreSQL error even if the owner translates all outages alike."""
    from django.db import DatabaseError, connection

    observed = []

    def watch(execute, sql, params, many, context):
        try:
            return execute(sql, params, many, context)
        except DatabaseError as error:
            cause = error.__cause__
            # PostgreSQL need not supply diag.table_name for an insufficient privilege.
            if sql.split()[:3] == ["INSERT", "INTO", f'"{table}"']:
                observed.append((getattr(cause, "sqlstate", None),
                                 getattr(getattr(cause, "diag", None), "constraint_name", None)))
            raise

    with connection.execute_wrapper(watch):
        yield
    if observed != [("23514" if constraint else "42501", constraint)]:
        raise AssertionError(f"Expected one rejected INSERT into {table}, got {observed}")


@contextmanager
def answer_lost(services):
    """PostgreSQL commits the next effect of this owner, and the application does not learn it."""
    from django.db import OperationalError, connection

    commit, record, state = connection.commit, services.record_applied, set()

    def recorded(*args):
        state.add("recorded")
        return record(*args)

    def losing():
        commit()
        if state == {"recorded"}:  # The first commit after the record. Later ones are answered.
            state.add("lost")
            raise OperationalError("Synthetic lost commit acknowledgement")

    with patch.object(services, "record_applied", recorded), patch.object(connection, "commit", losing):
        yield
    connection.close()
    if "lost" not in state:
        raise AssertionError("No commit answer was lost")


def twice_at_once(case, services, first, second):
    """One command on two connections. The first waits before its audit until PostgreSQL reports that the second waits for it."""
    from django.db import connection, connections

    entered, ready, release, pids = Event(), Event(), Event(), {}
    record = services.record_applied

    def pause(*args):
        entered.set()
        case.assertTrue(release.wait(20))
        return record(*args)

    def run(name, command):
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT pg_backend_pid()")
                pids[name] = cursor.fetchone()[0]
            if name == "second":
                ready.set()
            return command()
        finally:
            connections.close_all()

    def blocked():
        with connections["custody"].cursor() as cursor:
            cursor.execute("SELECT %s = ANY(pg_blocking_pids(%s))", [pids["first"], pids["second"]])
            return cursor.fetchone()[0]

    with patch.object(services, "record_applied", side_effect=pause), ThreadPoolExecutor(max_workers=2) as pool:
        one = pool.submit(run, "first", first)
        try:
            case.assertTrue(entered.wait(10))
            two = pool.submit(run, "second", second)
            case.assertTrue(ready.wait(10))
            deadline = monotonic() + 7
            while not blocked():
                case.assertTrue(monotonic() < deadline and not two.done(), "No PostgreSQL lock wait was observed")
                sleep(0.01)
        finally:
            release.set()
        return one.result(timeout=20), two.result(timeout=20)


def assert_trade_evidence(case, effect, action, owner, intent):
    """Independent read after the real command commits. No new permission for RUNNER."""
    from globiq.platform.audit.evidence_models import AuthorizationEvidence
    from globiq.platform.audit.models import CommittedIntent

    row = AuthorizationEvidence.objects.using("custody").select_related(
        "audit", "policy", "membership_version", "rights",
    ).get(effect_id=effect)
    receipt = CommittedIntent.objects.using("custody").get(audit_id=row.audit_id)
    audit, policy, member, rights = row.audit, row.policy, row.membership_version, row.rights
    case.assertEqual((row.action, policy.action, policy.owner_operation, audit.operation, audit.decision),
                     (action, action, owner, intent, "APPLIED"))
    case.assertEqual((receipt.actor_id, receipt.effect_id, audit.correlation_id, audit.organization_id,
                      audit.actor_id, audit.membership_id, audit.membership_revision, audit.resource_id,
                      audit.resource_revision, audit.before_revision, audit.after_revision),
                     (row.user_id, row.effect_id, row.correlation_id, row.organization_id,
                      row.user_id, row.membership_id, row.membership_revision, row.resource_id,
                      row.resource_revision, row.before_revision, row.after_revision))
    case.assertEqual((member.status, member.user_id, member.organization_id, member.membership_id,
                      member.role, member.revision, policy.revision, policy.purpose, row.authority_basis),
                     ("ACTIVE", row.user_id, row.organization_id, row.membership_id, row.operational_role,
                      row.membership_revision, row.policy_revision, row.purpose, "OPERATIONAL_ROLE"))
    case.assertEqual((rights.action, rights.purpose, rights.organization_id, rights.resource_id, rights.revision),
                     (action, row.purpose, row.organization_id, row.resource_id, row.rights_revision))
    case.assertLessEqual(max(member.effective_from, policy.effective_from, rights.effective_from), row.authorized_at)
    case.assertLess(row.authorized_at, rights.effective_until)
    case.assertLessEqual(row.authorized_at, row.recorded_at)
