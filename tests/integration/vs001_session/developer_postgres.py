"""Local, synthetic PostgreSQL 17 checks. Never connects to a supplied database or calls a CI runner."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from pathlib import Path
import secrets
import socket
import sys
from tempfile import TemporaryDirectory
from threading import Barrier, Thread

import live_smoke

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/dev"))
import identity_server as local
import runtime_grants


def parallel(count, action):
    from django.db import connections
    start = Barrier(count, timeout=15)

    def run(index):
        try:
            start.wait()
            return action(index)
        finally:
            connections.close_all()

    with ThreadPoolExecutor(count) as pool:
        return list(pool.map(run, range(count)))


def session_races():
    from django.db import connection
    from django.test import Client
    from globiq.platform.identity.models import SecurityEvent, SessionGrant
    import json

    generated = json.loads((local.STATE / "accounts.json").read_text(encoding="utf-8"))["password"]
    browser = Client(enforce_csrf_checks=True)
    base = {"secure": True, "HTTP_HOST": "localhost", "HTTP_ORIGIN": "https://localhost"}

    def csrf():
        return browser.get("/auth/csrf/", **base).json()["csrfToken"]

    def login():
        response = browser.post("/auth/login/", {"email": "omar@example.test", "password": generated},
                                content_type="application/json", HTTP_X_CSRFTOKEN=csrf(), **base)
        if response.status_code != 204:
            raise AssertionError("synthetic login")
        return browser.get("/auth/session/", **base)["X-Globiq-Session-Binding"]

    binding = login()
    token = csrf()

    def logout(_):
        tab = Client(enforce_csrf_checks=True)
        tab.cookies = browser.cookies.copy()
        return tab.generic("POST", "/auth/logout/", HTTP_X_CSRFTOKEN=token,
                           HTTP_X_GLOBIQ_EXPECTED_SESSION_BINDING=binding, **base).status_code

    events = SecurityEvent.objects.filter(action="SIGN_OUT")
    before = events.count()
    with connection.cursor() as cursor:
        cursor.execute("CREATE FUNCTION refuse_event() RETURNS trigger LANGUAGE plpgsql AS $$ "
                       "BEGIN RAISE EXCEPTION 'synthetic audit refusal'; END $$")
        cursor.execute("CREATE TRIGGER refuse_event BEFORE INSERT ON identity_securityevent "
                       "FOR EACH ROW EXECUTE FUNCTION refuse_event()")
        try:
            if logout(0) != 503 or SessionGrant.objects.get(binding=binding).revoked_at or events.count() != before:
                raise AssertionError("audit failure must roll back sign-out")
        finally:
            cursor.execute("DROP TRIGGER refuse_event ON identity_securityevent")
            cursor.execute("DROP FUNCTION refuse_event()")
    if sorted(parallel(2, logout)) != [204, 401] or events.count() != before + 1:
        raise AssertionError("concurrent sign-out")
    binding = login()
    token = csrf()
    with connection.cursor() as cursor:
        cursor.execute("UPDATE identity_sessiongrant SET expires_at=clock_timestamp() WHERE binding=%s", [binding])
    if browser.get("/auth/session/", **base).status_code != 401 or logout(0) != 401 or events.count() != before + 1:
        raise AssertionError("expired grant")
    print("Audit rollback, concurrent sign-out and grant expiry passed")


def checks():
    from django.contrib.auth import get_user_model
    from django.core.management import call_command
    from django.db import connection, IntegrityError, transaction
    from globiq.platform.identity import email_accounts as accounts, services
    from globiq.platform.identity.clock import database_now
    from globiq.platform.identity.models import EmailCredential, SecurityEvent, SessionGrant

    results = []

    def check(condition, label):
        if not condition:
            raise AssertionError(label)
        results.append(label)

    def refused(fn):
        try:
            fn()
        except accounts.EmailUnavailable:
            return True
        return False

    def reverse():
        call_command("migrate", "identity", "0017", interactive=False, verbosity=0)

    def guarded():
        try:
            reverse()
        except RuntimeError as error:
            return str(error) == "Email sign-in evidence exists; reversal refused"
        return False

    tables = connection.introspection.table_names
    call_command("makemigrations", check_changes=True, dry_run=True, interactive=False)
    check("identity_emailcredential" in tables(), "credential table")
    check("identity_signinfailure" in tables(), "counter table")
    reverse()
    check("identity_emailcredential" not in tables(), "empty rollback")
    check("identity_signinfailure" not in tables(), "counter rollback")
    users = get_user_model().objects
    user = users.create(username="legacy", email="shared@example.test")
    other = users.create(username="second", email="SHARED@example.test")
    now = database_now()
    with connection.cursor() as cursor:
        cursor.execute("INSERT INTO identity_sessiongrant (digest,user_id,issued_at,expires_at) VALUES (%s,%s,%s,%s)",
                       ("a" * 64, user.pk, now, now + services.MAX_SESSION))
    call_command("migrate", interactive=False, verbosity=0)
    check(SessionGrant.objects.get().binding is None, "old grant unbound")
    check(users.count() == 2, "legacy accounts preserved")
    check(not EmailCredential.objects.exists(), "no implicit enrollment")
    check(list(accounts.classify().values()) == ["SHARED", "SHARED"], "case collision")
    check(refused(lambda: accounts.enroll({user.pk: user.email})), "unresolved shared")
    check(refused(lambda: accounts.enroll({user.pk: user.email, other.pk: other.email})), "duplicate batch")
    check(not SecurityEvent.objects.exists(), "no partial audit")
    check(accounts.enroll({user.pk: user.email, other.pk: "other@example.test"}) == 2, "resolved batch")
    check(SecurityEvent.objects.count() == 2, "enrollment audit")
    check(guarded(), "populated guard")
    check(EmailCredential.objects.count() == 2, "refusal preserved credentials")
    EmailCredential.objects.all().delete()
    check(guarded(), "event only guard")
    check(SecurityEvent.objects.count() == 2, "refusal preserved events")
    generated = secrets.token_urlsafe(24)
    address = "race@example.test"
    tokens = parallel(4, lambda n: accounts.provision(address.upper() if n % 2 else address, generated))
    check(tokens.count(None) == 3, "one reservation")
    check(users.count() == 3, "one new account")
    check(EmailCredential.objects.get().state == "PENDING", "pending")
    token = next(x for x in tokens if x)
    check(token != EmailCredential.objects.get().intent_digest, "token not stored raw")
    losers = parallel(4, lambda _: refused(lambda: accounts.verify(token)))
    check(sum(losers) == 3, "one verification")
    credential = EmailCredential.objects.get()
    check(credential.state == "VERIFIED", "verified")
    check(credential.intent_digest is None, "intent consumed")
    check(refused(lambda: accounts.verify(token)), "token replay")
    check(accounts.provision(address, generated) is None, "reserved key")
    second = accounts.verify(accounts.provision("another@example.test", generated))
    owners = [credential.user_id, second]
    target = "target@example.test"
    losers = parallel(2, lambda n: refused(lambda: accounts.request_change(owners[n], target)))
    check(sum(losers) == 1, "one change wins")
    winner = owners[losers.index(False)]
    check(EmailCredential.objects.get(email_key=target).user_id == winner, "winner owns reservation")
    grant = SessionGrant.objects.create(user_id=winner, digest="b" * 64, binding="A" * 43,
                                        issued_at=now, expires_at=now + services.MAX_SESSION)
    first = accounts.request_change(winner, "new@example.test")
    final = accounts.request_change(winner, "final@example.test")
    check(refused(lambda: accounts.verify(first)), "replaced intent")
    check(SessionGrant.objects.get(pk=grant.pk).revoked_at is None, "pending preserves grant")
    check(accounts.verify(final) == winner, "verified change")
    check(SessionGrant.objects.get(pk=grant.pk).revoked_at is not None, "change revokes grant")
    check(EmailCredential.objects.filter(user_id=winner, state="RETIRED").count() == 1, "old reserved")
    old = EmailCredential.objects.get(user_id=winner, state="RETIRED")
    stale = accounts.request_change(winner, old.email_key)
    accounts.request_change(winner, old.email_key)
    accounts.request_change(winner, "alternate@example.test")
    old.refresh_from_db()
    if old.state != "RETIRED" or not refused(lambda: accounts.verify(stale)) or accounts.provision(old.email_key, generated):
        raise AssertionError("superseded reservation released")
    print("Retired address reservation regression passed")
    for key in ("final@example.test", "INVALID@example.test"):
        try:
            with transaction.atomic():
                EmailCredential.objects.create(user=user, email_key=key, state="RETIRED", created_at=now, verified_at=now)
        except IntegrityError as exc:
            check(exc.__cause__.diag.constraint_name == "identity_email_key_canonical" if key.startswith("INVALID")
                  else exc.__cause__.sqlstate == "23505", "database key constraint")
        else:
            raise AssertionError("invalid key accepted")
    check(SecurityEvent.objects.filter(action="EMAIL_CHANGED").count() == 1, "one change audit")
    if len(results) != 36:
        raise AssertionError(len(results))
    print("LOCAL_DEVELOPER_CHECK: 36 account, concurrency and migration checks passed", flush=True)


EXERCISES = 76
RUNTIME, SCHEMA_OWNER = "globiq_local_runtime", "globiq_local_schema_owner"
# The rights of the application role in a shared environment. The owner of the cluster would hide a missing one.
PROTECTED_GRANTS = runtime_grants.protected(RUNTIME)
RUNTIME_GRANTS = f"""
    CREATE ROLE {RUNTIME} LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS NOINHERIT;
    {runtime_grants.runtime(RUNTIME)}
    CREATE ROLE globiq_case_custodian;
    CREATE ROLE globiq_document_custodian;
    GRANT SELECT ON identity_organization, identity_membership, identity_tradecase
        TO globiq_case_custodian, globiq_document_custodian;
    GRANT SELECT, INSERT ON identity_casegrant TO globiq_case_custodian;
    GRANT SELECT, INSERT ON identity_documentgrant TO globiq_document_custodian;
    GRANT USAGE ON identity_casegrant_id_seq TO globiq_case_custodian;
    GRANT USAGE ON identity_documentgrant_id_seq TO globiq_document_custodian;
"""


# The cluster's own administrator skips every policy. So a restricted role owns the tables and functions here, as in
# a deployment, and the forced policies bind it too. One function stays with the administrator: the trigger that
# keeps membership versions. The fixtures below write memberships without a proven company, and as a restricted
# owner it refuses them. IsolationEffects runs it as the restricted owner too.
OWNED_BY_A_RESTRICTED_ROLE = f"""
    CREATE ROLE {SCHEMA_OWNER} NOLOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS NOINHERIT;
    GRANT USAGE, CREATE ON SCHEMA public TO {SCHEMA_OWNER};
    DO $$ DECLARE item record; BEGIN
        FOR item IN SELECT oid::regclass AS name FROM pg_class
                    WHERE relnamespace = 'public'::regnamespace AND relkind = 'r' LOOP
            EXECUTE format('ALTER TABLE %s OWNER TO {SCHEMA_OWNER}', item.name);
        END LOOP;
        FOR item IN SELECT p.oid::regprocedure AS name FROM pg_proc p JOIN pg_roles r ON r.oid = p.proowner
                    WHERE p.pronamespace = 'public'::regnamespace AND r.rolname <> 'globiq_actor_resolver'
                      AND p.proname <> 'keep_membership_version' LOOP
            EXECUTE format('ALTER FUNCTION %s OWNER TO {SCHEMA_OWNER}', item.name);
        END LOOP;
        ALTER SEQUENCE identity_membershipversion_sequence OWNER TO {SCHEMA_OWNER};
    END $$;
"""


@contextmanager
def membership_suite():
    """Every membership race and context answer, under a role with the rights of the hosted runtime."""
    import unittest

    from django.conf import settings
    from django.contrib.auth.hashers import PBKDF2PasswordHasher
    from django.db import connection, connections
    from django.test import override_settings
    import psycopg
    import psycopg.sql
    from globiq.platform.identity import email_accounts
    import evidence_effects
    import isolation_effects
    import membership_effects
    import trade_effects

    generated, runtime_secret = secrets.token_urlsafe(24), secrets.token_urlsafe(24)
    people = ("founder-a", "founder-b", "invitee", "outsider")
    host = dict(settings.DATABASES["default"])

    def as_owner():
        return psycopg.connect(host=host["HOST"], port=host["PORT"], user=host["USER"], password=host["PASSWORD"],
                               dbname=host["NAME"], autocommit=True)

    ids = [email_accounts.verify(email_accounts.provision(f"{name}@example.test", generated)) for name in people]
    with as_owner() as setup:
        setup.execute(OWNED_BY_A_RESTRICTED_ROLE)
        setup.execute(RUNTIME_GRANTS)
        setup.execute(psycopg.sql.SQL("ALTER ROLE {} PASSWORD {}").format(
            psycopg.sql.Identifier(RUNTIME), psycopg.sql.Literal(runtime_secret)))
        for name, user_id in zip(people, ids):
            # A cheap hash of the random synthetic password. Hundreds of sign-ins would otherwise take minutes.
            setup.execute("UPDATE auth_user SET username=%s, password=%s WHERE id=%s",
                          [name, PBKDF2PasswordHasher().encode(generated, secrets.token_hex(8), 1), user_id])

    class Local:
        PEOPLE, CREDENTIAL = people, generated
        RUNTIME, SCHEMA_OWNER, PROTECTED_GRANTS = RUNTIME, SCHEMA_OWNER, PROTECTED_GRANTS
        SERVER_LOG = local.STATE / "postgresql.log"
        owner = staticmethod(as_owner)

        def address(self, username):
            return f"{username}@example.test"

        def reset(self):
            with as_owner() as admin:
                admin.execute(trade_effects.EMPTY)
                for user_id in ids[:2]:
                    admin.execute("INSERT INTO identity_founderbootstrap(user_id) VALUES (%s)", [user_id])

    connections.settings["custody"] = {**host, "OPTIONS": {}}
    connection.close()
    connection.close_pool()  # Its connections belong to the administrator. The exercises choose their own.
    # A real login, as hosted. After a switch of roles inside the administrator's session, a way back would remain.
    connection.settings_dict.update(USER=RUNTIME, PASSWORD=runtime_secret,
                                    OPTIONS={"options": "-c statement_timeout=8000"})
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT session_user, current_user")
            if cursor.fetchone() != (RUNTIME, RUNTIME):
                raise AssertionError("The exercises must not run as the owner of the tables")
        suite = unittest.TestSuite()
        for exercise in (membership_effects.EffectTime, membership_effects.ContextAnswers, trade_effects.TradeEffects,
                         evidence_effects.EvidenceEffects, isolation_effects.TenantEffects,
                         isolation_effects.PooledEffects, isolation_effects.IsolationEffects):
            suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(
                type(exercise.__name__, (Local, exercise, unittest.TestCase), {})))
        with override_settings(ALLOWED_HOSTS=["testserver"], ORGANIZATION_CONTEXT_POLICY=None):
            yield suite
    finally:
        connection.close()
        connection.settings_dict.update(USER=host["USER"], PASSWORD=host["PASSWORD"], OPTIONS={})


def membership_exercises():
    import unittest

    with membership_suite() as suite:
        outcome = unittest.TextTestRunner(verbosity=2).run(suite)
    if not outcome.wasSuccessful() or outcome.skipped or outcome.testsRun != EXERCISES:
        raise AssertionError(f"membership exercises: {outcome}")
    print(f"LOCAL_DEVELOPER_CHECK: {outcome.testsRun} membership and context exercises passed", flush=True)


def main():
    with TemporaryDirectory(prefix="vs001-") as folder, socket.socket() as sock:
        local.STATE = Path(folder)
        local.CLUSTER = local.STATE / "pgdata"
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
        sock.close()
        with local.database(port):
            from django.core.servers.basehttp import ThreadedWSGIServer, WSGIRequestHandler
            from django.core.wsgi import get_wsgi_application
            from django.db import connections
            local.seed()
            with ThreadedWSGIServer(("127.0.0.1", 0), WSGIRequestHandler) as server:
                server.set_app(get_wsgi_application())
                thread = Thread(target=server.serve_forever)
                thread.start()
                try:
                    live_smoke.main(local.STATE, server.server_port)
                finally:
                    server.shutdown()
                    thread.join()
            session_races()
            # Rebuild only this temporary database for the migration scenarios.
            from django.core.management import call_command
            for migration, expected in (("0019", "Tenant isolation is in use; reversal refused"),
                                        ("0018", "Authorization evidence exists; reversal refused")):
                if migration == "0018":
                    call_command("provision_tenant_isolation", close=True)
                try:
                    call_command("migrate", "identity", migration, interactive=False, verbosity=0)
                except RuntimeError as exc:
                    if str(exc) != expected:
                        raise
                else:
                    raise AssertionError(f"Reversal to {migration} did not protect the seeded database")
            # Django commits reversals one migration at a time. 0020 was removed before
            # the 0019 guard fired. Restore it before continuing on this disposable database.
            call_command("migrate", interactive=False, verbosity=0)
            call_command("provision_tenant_isolation")
            print("Both populated reversal guards passed")
            call_command("flush", interactive=False, verbosity=0)
            # The flush also emptied the policies that migration 0019 keeps. This reverses it and applies it again.
            call_command("provision_tenant_isolation", close=True)
            call_command("migrate", "identity", "0018", interactive=False, verbosity=0)
            call_command("migrate", interactive=False, verbosity=0)
            call_command("provision_tenant_isolation")
            membership_exercises()
            call_command("provision_tenant_isolation", close=True)
            call_command("flush", interactive=False, verbosity=0)
            checks()
            connections.close_all()


if __name__ == "__main__":
    main()
