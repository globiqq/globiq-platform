"""PostgreSQL assertions for the frozen WP-M2-01 test-foundation oracles."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from dataclasses import asdict, replace
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys
from threading import Barrier
from unittest.mock import patch

import django
from django.conf import settings
from django.core.management import call_command
from django.db import connection, migrations
from django.db.migrations.executor import MigrationExecutor
import psycopg
from psycopg import sql

from wp_m2_01_environment import (
    MAINT, MIGRATOR, PROVISIONER, ROOT, ROLES, RUNNER, ProofError, lifecycle, need,
)

APP = "wp_m2_01"
FIRST = "0001_initial"
SECOND = "0002_guards"
FK = "wp_m2_01_version_document_tenant_fk"
ACTIVE = "wp_m2_01_one_active_membership"
IMMUTABLE = "wp_m2_01_original_immutable"
FIXTURE_SHA = "45c427bfa8db27ee75f0b13eda6ef519250c468b2d412ab698d0400647494964"
HERE = Path(__file__).resolve().parent
TABLES = tuple(sorted(("wp_m2_01_document", "wp_m2_01_membership",
                       "wp_m2_01_organization", "wp_m2_01_version", "django_migrations")))


def sha(data):
    return hashlib.sha256(data).hexdigest()


def fixture():
    raw = (HERE / "fixtures/proof.json").read_bytes()
    need(sha(raw) == FIXTURE_SHA, "F01 fixture hash mismatch")
    return json.loads(raw)


def emit(case, result, **data):
    print(json.dumps({"case": case, "result": result, "evidence_class": "TEST_FOUNDATION",
                      **data}, sort_keys=True, default=str), flush=True)


def err(action, state, constraint=None):
    try:
        action()
    except psycopg.Error as exc:
        need(exc.sqlstate == state, f"Expected SQLSTATE {state}, observed {exc.sqlstate}")
        if constraint:
            need(exc.diag.constraint_name == constraint, "Wrong constraint diagnostic")
        return state
    raise ProofError(f"Expected SQLSTATE {state}, but command succeeded")


def refused(action):
    try:
        action()
    except ProofError:
        return
    raise ProofError("Unsafe request unexpectedly succeeded")


def login_refused(action, category):
    try:
        with action():
            pass
    except psycopg.OperationalError as exc:
        # libpq may expose authentication errors only as text. Classify them
        # without emitting the connection string or exception text.
        message = str(exc).lower()
        patterns = {
            "password": ("password authentication failed", "no password supplied"),
            "hba": ("pg_hba.conf rejects connection", "no pg_hba.conf entry"),
        }
        need(exc.sqlstate in ("28P01", "28000") or any(p in message for p in patterns[category]),
             "Expected authentication rejection, not an unavailable server")
        return exc.sqlstate or category
    raise ProofError("Unexpected successful login")


@contextmanager
def django_target(cluster):
    cluster.verify_receipt(cluster.receipt)
    with cluster.connect(MIGRATOR) as verified:
        expected = verified.execute(
            "SELECT host(inet_server_addr()), host(inet_client_addr())"
        ).fetchone()
    opts = cluster.connection_options(MIGRATOR, cluster.name, cluster.passwords[MIGRATOR])
    database = {
        "ENGINE": "django.db.backends.postgresql", "NAME": opts.pop("dbname"),
        "USER": opts.pop("user"), "PASSWORD": opts.pop("password"),
        "HOST": opts.pop("host"), "PORT": opts.pop("port"), "OPTIONS": opts,
    }
    if not settings.configured:
        settings.configure(INSTALLED_APPS=[APP], DATABASES={"default": database},
                           SECRET_KEY="synthetic-test-only", USE_TZ=True,
                           DEFAULT_AUTO_FIELD="django.db.models.AutoField")
        django.setup()
    else:
        connection.close()
        connection.settings_dict.update(database)
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT current_database(), session_user, current_user, "
                "host(inet_server_addr()), host(inet_client_addr()), current_setting('server_version_num')"
            )
            need(cursor.fetchone() == (cluster.name, MIGRATOR, MIGRATOR, *expected, "170011"),
                 "Django connected to an unverified target")
        yield
    finally:
        connection.close()


def migrate(target):
    MigrationExecutor(connection).migrate([(APP, target)])


def snapshot(client):
    tables = client.execute(
        "SELECT tablename FROM pg_tables WHERE schemaname='proof' ORDER BY tablename"
    ).fetchall()
    constraints = client.execute(
        "SELECT conname, pg_get_constraintdef(c.oid) FROM pg_constraint c "
        "JOIN pg_namespace n ON n.oid=c.connamespace WHERE n.nspname='proof' ORDER BY conname"
    ).fetchall()
    indexes = client.execute(
        "SELECT indexname,indexdef FROM pg_indexes WHERE schemaname='proof' ORDER BY indexname"
    ).fetchall()
    triggers = client.execute(
        "SELECT t.tgname,t.tgenabled,pg_get_triggerdef(t.oid),pg_get_functiondef(t.tgfoid) FROM pg_trigger t "
        "JOIN pg_class c ON c.oid=t.tgrelid JOIN pg_namespace n ON n.oid=c.relnamespace "
        "WHERE n.nspname='proof' AND NOT t.tgisinternal ORDER BY t.tgname"
    ).fetchall()
    history = client.execute(
        "SELECT name FROM django_migrations WHERE app=%s ORDER BY name", (APP,)
    ).fetchall() if ("django_migrations",) in tables else []
    return {"tables": tables, "constraints": constraints, "indexes": indexes,
            "triggers": triggers, "history": history}


def check_catalog(data, target):
    tables = TABLES if target else ("django_migrations",)
    need(tuple(x[0] for x in data["tables"]) == tables, "Unexpected proof tables")
    expected_history = [(FIRST,), (SECOND,)] if target == SECOND else [(FIRST,)] if target else []
    need(data["history"] == expected_history, "Unexpected proof migration history")
    constraints = dict(data["constraints"])
    indexes = dict(data["indexes"])
    if target:
        need(FK in constraints and
             "FOREIGN KEY (org_id, document_id)" in constraints[FK] and
             "wp_m2_01_document(org_id, id)" in constraints[FK] and
             "DEFERRABLE INITIALLY DEFERRED" in constraints[FK],
             "Tenant-qualified FK absent or changed")
        for name, definition in (
            ("wp_m2_01_document_tenant_key", "UNIQUE (org_id, id)"),
            ("wp_m2_01_version_key", "UNIQUE (document_id, number)"),
        ):
            need(constraints.get(name) == definition, f"Constraint missing or changed: {name}")
    if target == SECOND:
        definition = indexes.get(ACTIVE, "")
        need("CREATE UNIQUE INDEX" in definition and "(member)" in definition
             and "WHERE ((status)::text = 'ACTIVE'::text)" in definition,
             "Active-membership partial unique index absent or changed")
        need(len(data["triggers"]) == 1 and data["triggers"][0][:2] == (IMMUTABLE, "O")
             and "BEFORE UPDATE ON" in data["triggers"][0][2]
             and "NEW.payload IS DISTINCT FROM OLD.payload" in data["triggers"][0][3]
             and "23514" in data["triggers"][0][3], "Immutable-original trigger absent or changed")
    else:
        need(ACTIVE not in indexes and not data["triggers"], "Migration guards remain after reverse")


def seed(client, data):
    doc = data["document"]
    for org in data["organizations"]:
        client.execute("INSERT INTO wp_m2_01_organization(id) VALUES (%s)", (org,))
    client.execute("INSERT INTO wp_m2_01_document(id,org_id) VALUES (%s,%s)", (doc["id"], doc["org"]))
    version = doc["versions"][0]
    insert_version(client, doc["id"], doc["org"], version)


def insert_version(client, doc, org, v):
    client.execute(
        "INSERT INTO wp_m2_01_version(document_id,org_id,number,payload) VALUES (%s,%s,%s,%s)",
        (doc, org, v["number"], v["payload"]),
    )


def versions(client):
    return client.execute(
        "SELECT document_id,org_id,number,payload FROM wp_m2_01_version ORDER BY document_id,number"
    ).fetchall()


def seed_digest(client):
    rows = {
        "organizations": client.execute("SELECT id FROM wp_m2_01_organization ORDER BY id").fetchall(),
        "documents": client.execute("SELECT id,org_id FROM wp_m2_01_document ORDER BY id").fetchall(),
        "memberships": client.execute(
            "SELECT member,org_id,status FROM wp_m2_01_membership ORDER BY member,org_id"
        ).fetchall(),
        "versions": versions(client),
    }
    return sha(json.dumps(rows, separators=(",", ":"), sort_keys=True).encode())


def pg01(cluster):
    evidence = {}
    for role in ROLES:
        with cluster.connect(role) as client:
            evidence[role] = client.execute(
                "SELECT current_database(), session_user, inet_client_addr()::text, version()"
            ).fetchone()
        for password in ("", "intentionally-incorrect"):
            login_refused(lambda: cluster.connect(role, password=password), "password")
    with patch.dict("os.environ", {"PGHOST": "unapproved.invalid"}):
        refused(lambda: cluster.connect(RUNNER))
    # Misidentified topology or runtime cannot be accepted by the TCP verifier.
    with patch.object(cluster, "gateway", "192.0.2.1"):
        refused(cluster.inspect_hba)
    emit("PG-01", "PASS", hba=cluster.hba_rules, observed=evidence,
         libpq=psycopg.pq.version(), negative="missing/incorrect password, ambient and HBA mismatch")


def pg02(cluster, receipt):
    need(cluster.database_row() == (receipt.oid, PROVISIONER), "Wrong provisioned owner")
    refused(cluster.provision)
    need(cluster.database_row() == (receipt.oid, PROVISIONER), "Repeat changed existing database")
    emit("PG-02", "PASS", identity=receipt)


def grant_fixture_dml(cluster):
    # Column-specific overwrite privilege lets PG-08 reach the actual trigger.
    # DELETE (including delete/reinsert), TRUNCATE, ownership and trigger rights
    # are deliberately absent from the runner, including through PUBLIC.
    cluster.admin(f"""
        SET search_path TO proof, pg_catalog;
        REVOKE ALL ON ALL TABLES IN SCHEMA proof FROM PUBLIC, {RUNNER};
        REVOKE ALL ON ALL SEQUENCES IN SCHEMA proof FROM PUBLIC, {RUNNER};
        GRANT SELECT ON wp_m2_01_organization, wp_m2_01_document,
            wp_m2_01_version, wp_m2_01_membership TO {RUNNER};
        GRANT INSERT (document_id, org_id, number, payload),
            UPDATE (payload) ON wp_m2_01_version TO {RUNNER};
        GRANT INSERT (member, org_id, status) ON wp_m2_01_membership TO {RUNNER};
        GRANT USAGE ON wp_m2_01_version_id_seq, wp_m2_01_membership_id_seq TO {RUNNER};
    """, database=cluster.name)


def pg03(cluster, data):
    results = {}
    for role in (PROVISIONER, MIGRATOR):
        results[f"cross-login-{role}"] = login_refused(
            lambda: cluster.connect(role, password=cluster.passwords[RUNNER]), "password")
    results["bootstrap-tcp"] = login_refused(
        lambda: cluster.connect("postgres", database=MAINT, password=cluster.passwords[RUNNER]), "hba")
    results["runner-other-database"] = login_refused(
        lambda: cluster.connect(RUNNER, database=MAINT), "hba")
    with cluster.connect(MIGRATOR) as owner:
        before = snapshot(owner)
    with cluster.connect(RUNNER) as client:
        user = client.execute("SELECT session_user, current_user").fetchone()
        flags = client.execute(
            "SELECT rolsuper, rolcreatedb, rolcreaterole, rolreplication, rolbypassrls "
            "FROM pg_roles WHERE rolname=current_user"
        ).fetchone()
        membership = client.execute(
            "SELECT pg_has_role(current_user,%s,'SET'), pg_has_role(current_user,%s,'SET')",
            (PROVISIONER, MIGRATOR),
        ).fetchone()
        need(user == (RUNNER, RUNNER) and flags == (False,) * 5 and membership == (False, False),
             "Runner has elevated role attributes or membership")
        before_rows = versions(client)
        client.execute("BEGIN")
        client.execute("INSERT INTO wp_m2_01_membership(member,org_id,status) VALUES (%s,%s,'PENDING')",
                       (data["member"], data["organizations"][0]))
        need(client.execute("SELECT count(*) FROM wp_m2_01_membership").fetchone() == (1,),
             "Permitted fixture DML did not succeed")
        client.execute("ROLLBACK")
        attempts = {
            "set-provisioner": f"SET ROLE {PROVISIONER}",
            "set-migrator": f"SET ROLE {MIGRATOR}",
            "create-table": "CREATE TABLE proof.wp_m2_01_forbidden(i integer)",
            "create-database": "CREATE DATABASE globiq_test_wp_m2_01_forbidden",
            "create-role": "CREATE ROLE wp_m2_01_forbidden",
            "truncate": "TRUNCATE wp_m2_01_version",
            "disable-trigger": f"ALTER TABLE wp_m2_01_version DISABLE TRIGGER {IMMUTABLE}",
            "replication-role": "SET session_replication_role=replica",
            "delete-original": "DELETE FROM wp_m2_01_version WHERE number=1",
        }
        for label, query in attempts.items():
            results[label] = err(lambda: client.execute(query), "42501")
        need(versions(client) == before_rows and
             client.execute("SELECT count(*) FROM wp_m2_01_membership").fetchone() == (0,),
             "Denied SQL changed fixture state")
    with cluster.connect(MIGRATOR) as owner:
        need(snapshot(owner) == before, "Denied SQL changed proof objects or triggers")
    need(cluster.admin("SELECT count(*) FROM pg_roles WHERE rolname='wp_m2_01_forbidden'") == "0"
         and cluster.admin("SELECT count(*) FROM pg_database WHERE datname='globiq_test_wp_m2_01_forbidden'") == "0",
         "Denied SQL created a role or database")
    emit("PG-03", "PASS", role=user, elevated_flags=flags, privileged_role_membership=membership,
         ownership=cluster.receipt.owner, denials=results, trigger_enabled="O")


def pg04(cluster, data):
    with django_target(cluster):
        migrate(SECOND)
        with cluster.connect(MIGRATOR) as owner:
            empty = snapshot(owner)
            check_catalog(empty, SECOND)
            need(not versions(owner), "Expected empty schema")
        migrate(None)
        with cluster.connect(MIGRATOR) as owner:
            zero = snapshot(owner)
            check_catalog(zero, None)
        migrate(SECOND)
        with cluster.connect(MIGRATOR) as owner:
            need(snapshot(owner) == empty, "Empty schema rebuild drift")
    # Use a newly created database for the seeded upgrade/reverse proof.
    cluster.drop()
    cluster.provision()
    with django_target(cluster):
        migrate(FIRST)
        with cluster.connect(MIGRATOR) as owner:
            first = snapshot(owner)
            check_catalog(first, FIRST)
            seed(owner, data)
            initial_digest = seed_digest(owner)
        migrate(SECOND)
        with cluster.connect(MIGRATOR) as owner:
            second = snapshot(owner)
            check_catalog(second, SECOND)
            need(seed_digest(owner) == initial_digest, "Upgrade changed fixture data")
        migrate(FIRST)
        with cluster.connect(MIGRATOR) as owner:
            need(snapshot(owner) == first and seed_digest(owner) == initial_digest,
                 "Reverse to initial changed schema or data")
        migrate(SECOND)
        with cluster.connect(MIGRATOR) as owner:
            need(snapshot(owner) == second and seed_digest(owner) == initial_digest,
                 "Reapplication changed schema or data")
    emit("PG-04", "PASS", zero=zero, initial=first, reapplied=second, fixture_state_sha256=initial_digest)


def pg05(cluster):
    def django_check():
        call_command("makemigrations", APP, check_changes=True, dry_run=True,
                     interactive=False, verbosity=0, stdout=io.StringIO())

    from wp_m2_01.models import Membership
    with django_target(cluster):
        django_check()
        field = Membership._meta.get_field("member")
        with patch.object(field, "max_length", 21):
            try:
                django_check()
            except SystemExit as exc:
                need(exc.code == 1, "Wrong model drift exit status")
            else:
                raise ProofError("Unrepresented model change was not detected")
        with cluster.connect(MIGRATOR) as owner:
            original = snapshot(owner)
            check_catalog(original, SECOND)
            owner.execute("BEGIN")
            try:
                owner.execute(sql.SQL("ALTER TABLE wp_m2_01_version DROP CONSTRAINT {}").format(sql.Identifier(FK)))
                changed = snapshot(owner)
                need(FK not in dict(changed["constraints"]), "Catalog control did not remove FK")
                refused(lambda: check_catalog(changed, SECOND))
                django_check()
                need(snapshot(owner) == changed, "Django check repaired catalog unexpectedly")
            finally:
                owner.execute("ROLLBACK")
            need(snapshot(owner) == original, "Catalog control rollback failed")
    emit("PG-05", "PASS", clean_exit=0, model_drift_exit=1,
         removed_constraint=FK, catalog_drift="detected while Django check passed")


def pg06(cluster, data):
    doc, v = data["document"], data["document"]["versions"][1]
    with cluster.connect(RUNNER) as client:
        with client.transaction():
            insert_version(client, doc["id"], doc["org"], v)
    with cluster.connect(RUNNER) as check:
        committed = versions(check)
        need((doc["id"], doc["org"], v["number"], v["payload"]) in committed,
             "Valid same-tenant version did not commit")
    with cluster.connect(MIGRATOR) as owner:
        owner.execute("DELETE FROM wp_m2_01_version WHERE document_id=%s AND number=%s",
                      (doc["id"], v["number"]))
        restored = versions(owner)
    for parent, org in ((data["missing_document"], doc["org"]), (doc["id"], data["organizations"][1])):
        with cluster.connect(RUNNER) as client:
            def invalid():
                with client.transaction():
                    insert_version(client, parent, org, v)
            err(invalid, "23503", FK)
    with cluster.connect(RUNNER) as check:
        need(versions(check) == restored, "Rejected references persisted")
    emit("PG-06", "PASS", sqlstate="23503", constraint=FK, committed=committed)


def pg07(cluster, data):
    member = data["member"]
    races = []
    for _ in range(3):
        barrier = Barrier(2, timeout=5)

        def attempt(org):
            with cluster.connect(RUNNER) as client:
                pid = client.execute("SELECT pg_backend_pid()").fetchone()[0]
                try:
                    with client.transaction():
                        barrier.wait()
                        client.execute(
                            "INSERT INTO wp_m2_01_membership(member,org_id,status) VALUES (%s,%s,'ACTIVE')",
                            (member, org),
                        )
                    return pid, org, "COMMITTED"
                except psycopg.errors.UniqueViolation as exc:
                    need(exc.sqlstate == "23505" and exc.diag.constraint_name == ACTIVE,
                         "Wrong membership uniqueness error")
                    return pid, org, exc.sqlstate

        with cluster.connect(MIGRATOR) as owner:
            owner.execute("DELETE FROM wp_m2_01_membership WHERE member=%s", (member,))
        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(attempt, data["organizations"]))
        need(len({r[0] for r in results}) == 2 and
             sorted(r[2] for r in results) == ["23505", "COMMITTED"], "Unexpected race outcomes")
        winner = next(r[1] for r in results if r[2] == "COMMITTED")
        with cluster.connect(RUNNER) as check:
            active = check.execute(
                "SELECT org_id FROM wp_m2_01_membership WHERE member=%s AND status='ACTIVE'", (member,)
            ).fetchall()
        need(active == [(winner,)], "Membership race did not leave exactly one active row")
        races.append({"backends": results, "active": active})
    emit("PG-07", "PASS", constraint=ACTIVE, races=races)


def pg08(cluster, data):
    doc = data["document"]
    v1, v2 = doc["versions"]
    with cluster.connect(RUNNER) as client:
        err(lambda: client.execute(
            "UPDATE wp_m2_01_version SET payload=%s WHERE document_id=%s AND number=%s",
            (v2["payload"], doc["id"], v1["number"]),
        ), "23514", IMMUTABLE)
        insert_version(client, doc["id"], doc["org"], v2)
    with cluster.connect(RUNNER) as check:
        observed = versions(check)
    need(observed == [(doc["id"], doc["org"], v["number"], v["payload"]) for v in (v1, v2)],
         "Original bytes changed or new version did not commit")
    emit("PG-08", "PASS", sqlstate="23514", constraint=IMMUTABLE,
         payload_digests=[sha(row[3].encode()) for row in observed])


def pg09(cluster):
    class Fault(migrations.Migration):
        dependencies = [(APP, FIRST)]
        operations = [
            migrations.RunSQL("CREATE TABLE wp_m2_01_fault_marker(value integer)"),
            migrations.RunSQL("UPDATE wp_m2_01_version SET payload='fault-staged'"),
            migrations.RunSQL("DO $$ BEGIN RAISE EXCEPTION 'WP_M2_01_ATOMIC_FAULT' "
                              "USING ERRCODE='P0001'; END $$"),
        ]

    with django_target(cluster):
        migrate(FIRST)
        with cluster.connect(MIGRATOR) as owner:
            before, digest = snapshot(owner), seed_digest(owner)
        fault = Fault("fault_control", APP)
        try:
            MigrationExecutor(connection).apply_migration(
                MigrationExecutor(connection).loader.project_state([(APP, FIRST)]), fault,
            )
        except django.db.DatabaseError as exc:
            root = exc.__cause__
            need(root.sqlstate == "P0001" and root.diag.message_primary == "WP_M2_01_ATOMIC_FAULT",
                 "Unexpected injected migration failure")
        else:
            raise ProofError("Fault migration unexpectedly succeeded")
        with cluster.connect(MIGRATOR) as owner:
            need(snapshot(owner) == before and seed_digest(owner) == digest,
                 "Failed atomic migration left schema, history or fixture drift")
        migrate(SECOND)
        with cluster.connect(MIGRATOR) as owner:
            after = snapshot(owner)
            check_catalog(after, SECOND)
            need(seed_digest(owner) == digest, "Normal migration changed fixture data")
    emit("PG-09", "PASS", sqlstate="P0001", fault="WP_M2_01_ATOMIC_FAULT",
         stable_fixture_sha256=digest, before=before, reapplied=after)


class InjectedTestFailure(ProofError):
    pass


class InjectedTeardownFailure(ProofError):
    pass


def finish(problems, **evidence):
    emit("WP-M2-01", "FAIL" if problems else "PASS", errors=problems,
         product_tests="103 NOT_RUN", **evidence)
    return int(bool(problems))


def pg10_child(run_id, mode):
    owned = {}

    def work(cluster):
        owned["cluster"] = cluster
        owned["receipt"] = cluster.provision()
        if mode == "work":
            raise InjectedTestFailure("PG-10 intentional work failure")

    def failing_cleanup(cluster):
        cluster.verify_receipt(cluster.receipt)
        raise InjectedTeardownFailure("PG-10 intentional cleanup failure")

    errors = lifecycle(run_id, work, cleanup=failing_cleanup if mode == "cleanup" else None)
    cluster = owned.get("cluster")
    receipt = owned.get("receipt")
    # Cluster.close clears these identities only after confirming each removal.
    # lifecycle also checks the credential directory after leaving its context.
    removed = receipt is not None and cluster.receipt is None and not cluster.role_ids \
        and cluster.container is None and cluster.network is None and not cluster.directory.exists()
    return finish(errors, pg10_probe=mode, cleanup_verified=removed,
                  owned_identity=asdict(receipt) if receipt else None)


def pg10(run_id):
    need(lifecycle(run_id, lambda cluster: cluster.provision()) == [], "PG-10 normal cleanup failed")
    results = {}
    for mode, error in (("work", "InjectedTestFailure"), ("cleanup", "InjectedTeardownFailure")):
        child = subprocess.run(
            [sys.executable, str(ROOT / "infra/postgresql/wp_m2_01.py"),
             "--run-id", run_id, "--pg10-probe", mode],
            capture_output=True, encoding="utf-8", timeout=420,
        )
        # Only consume the structured report emitted after guarded teardown.
        reports = [json.loads(line) for line in child.stdout.splitlines()
                   if line.startswith('{"case": "WP-M2-01",')]
        need(child.returncode == 1 and len(reports) == 1,
             f"PG-10 {mode} probe did not exit 1 with a proof report (exit {child.returncode})")
        report = reports[0]
        need(report.get("pg10_probe") == mode and report.get("result") == "FAIL"
             and report.get("errors") == [[mode, error, None]]
             and report.get("cleanup_verified") is True and report.get("owned_identity"),
             f"PG-10 {mode} probe did not prove owned cleanup and preserved failure")
        results[mode] = {"process_exit": child.returncode, "errors": report["errors"],
                         "cleanup_verified": True, "owned_identity": report["owned_identity"]}
    emit("PG-10", "PASS", normal_cleanup="verified", failure_probes=results)


def pg11(cluster):
    receipt = cluster.receipt
    with cluster.connect(MIGRATOR) as owner:
        before, digest = snapshot(owner), seed_digest(owner)
    # Unknown endpoint values are never passed to a socket. The guard must
    # fire even for a syntactically valid database name with no ownership receipt.
    for override in ({"GITHUB_ACTIONS": "false", "PGHOST": "127.0.0.1"},
                     {"DATABASE_URL": "postgresql://production.invalid/db"}):
        with patch.dict("os.environ", override), patch("psycopg.connect") as open_socket:
            refused(lambda: cluster.connect(RUNNER))
            need(not open_socket.called, "Unsafe endpoint attempted a connection")
    for name in ("postgres", "globiq_test_unowned"):
        with patch("psycopg.connect") as open_socket:
            refused(lambda: cluster.connect(RUNNER, database=name))
            need(not open_socket.called, "Unsafe database name attempted a connection")
    for bad in (
        replace(receipt, oid=receipt.oid + 1),
        replace(receipt, owner=RUNNER),
        replace(receipt, cluster="0"),
        replace(receipt, container="0"),
        replace(receipt, roles=()),
    ):
        refused(lambda: cluster.verify_receipt(bad))
    # Simulate a same-name collision and drift in the recorded receipt itself,
    # so both migration and teardown enter their real authorization guards.
    for foreign in (None, replace(receipt, oid=receipt.oid + 1),
                    replace(receipt, owner=RUNNER), replace(receipt, cluster="0"),
                    replace(receipt, roles=())):
        with patch.object(cluster, "receipt", foreign):
            def start_migration():
                with django_target(cluster):
                    migrate(SECOND)
            if foreign is None:
                refused(cluster.provision)
            refused(start_migration)
            refused(cluster.drop)
    with cluster.connect(MIGRATOR) as owner:
        need(snapshot(owner) == before and seed_digest(owner) == digest and
             cluster.database_row() == (receipt.oid, receipt.owner),
             "Unsafe-target refusal changed the target")
    emit("PG-11", "PASS", owned_identity=receipt, fixture_state_sha256=digest,
         negative="unsafe endpoints/names, same-name collision, altered OID/owner/cluster/roles")


def run(run_id, *, pg10_probe=None):
    if pg10_probe:
        return pg10_child(run_id, pg10_probe)
    data = fixture()
    emit("WP-M2-01", "START", fixture_sha256=FIXTURE_SHA, python=sys.version.split()[0],
         django=django.get_version(), psycopg=psycopg.__version__,
         migrations={p.name: sha(p.read_bytes()) for p in sorted((HERE / "migrations").glob("0*.py"))},
         product_tests="103 NOT_RUN")

    def main_cases(cluster):
        receipt = cluster.provision()
        pg01(cluster)
        pg02(cluster, receipt)
        pg04(cluster, data)
        grant_fixture_dml(cluster)
        pg03(cluster, data)
        pg05(cluster)
        pg06(cluster, data)
        pg07(cluster, data)
        pg08(cluster, data)
        pg09(cluster)
        pg11(cluster)

    problems = lifecycle(run_id, main_cases)
    if not problems:
        try:
            pg10(run_id)
        except ProofError as exc:
            emit("PG-10", "FAIL", reason=str(exc))
            problems = [("PG-10", "ProofError", None)]
    return finish(problems)
