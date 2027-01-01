"""Run the real VS-001 session server on this machine, with its own throwaway PostgreSQL.

    python scripts/dev/identity_server.py [--port 8000] [--db-port 55438] [--session-seconds N] [--reset]

It needs the PostgreSQL 17 programs (initdb, pg_ctl) and a Python environment with apps/api/requirements.lock.
Everything it creates lives in .devenv/identity-server-vs001/, which Git ignores: a new database cluster, a random database
password, a random secret key and synthetic accounts with a random password. It never connects to another PostgreSQL
server. Stop it with Ctrl+C. The steps for the browser are in apps/api/SESSION_API.md.

This is a development aid. It is not product evidence: that comes from the hosted PostgreSQL suites.
"""
import argparse
from contextlib import contextmanager
import csv
from io import StringIO
import json
import os
from pathlib import Path
import secrets
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
STATE = ROOT / ".devenv/identity-server-vs001"
CLUSTER = STATE / "pgdata"
DATABASE, USER = "globiq_local_identity", "globiq_local"


def member(organization, role, admin, revision):
    return {"status": 200, "organization": organization, "operationalRole": role, "adminGrant": admin,
            "revision": revision}


NOBODY = {"status": 200, "organization": None}
# Synthetic people, and what GET /auth/context/ must answer for each. The local check compares both.
CONTEXTS = {
    "huda": member("Nile Trade", "CONTRIBUTOR", True, 1), "ahmed": member("Nile Trade", None, True, 2),
    "sara": member("Nile Trade", "REVIEWER", False, 2), "laila": member("Nile Trade", "VIEWER", False, 1),
    "karim": member("Delta Foods", "CONTRIBUTOR", True, 1), "omar": member("Delta Foods", "CONTRIBUTOR", False, 1),
    "nour": NOBODY, "samir": NOBODY, "rami": NOBODY,  # No membership, suspended, removed.
    "dina": {"status": 403},  # An ACTIVE member that a local rule restricts.
}
ACCOUNTS = (*CONTEXTS, "locked", "inactive", "pending")


def program(name):
    found = shutil.which(name, path=os.environ.get("GLOBIQ_LOCAL_PG_BIN")) or shutil.which(name)
    if found is None:
        sys.exit(f"BLOCKED_ENV: {name} was not found. Set GLOBIQ_LOCAL_PG_BIN to the bin folder of PostgreSQL 17.")
    return found


def kept_secret(name):
    path = STATE / name
    if not path.exists():
        path.write_text(secrets.token_urlsafe(48), encoding="ascii")
        path.chmod(0o600)
    return path.read_text(encoding="ascii")


def stop_database():
    """Stop the cluster of this script only, by its own data folder. Also after a run that was killed."""
    if (CLUSTER / "postmaster.pid").exists():
        subprocess.run([program("pg_ctl"), "-D", str(CLUSTER), "-m", "fast", "-w", "stop"],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)


def start_database(port):
    if not (CLUSTER / "PG_VERSION").exists():
        kept_secret("db-password")
        subprocess.run([program("initdb"), "-D", str(CLUSTER), "-U", USER, "-E", "UTF8", "--locale=C",
                        "-A", "scram-sha-256", f"--pwfile={STATE / 'db-password'}"],
                       check=True, stdout=subprocess.DEVNULL)
    if (CLUSTER / "PG_VERSION").read_text().strip() != "17":
        sys.exit("BLOCKED_ENV: PostgreSQL 17 is required")
    subprocess.run([program("pg_ctl"), "-D", str(CLUSTER), "-w", "-l", str(STATE / "postgresql.log"),
                    "-o", f"-p {port} -c listen_addresses=127.0.0.1 -c unix_socket_directories=", "start"],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def provision(stored):
    """Every account that is missing, through the services of the product. Never a second one."""
    from django.contrib.auth import get_user_model
    from globiq.platform.identity import email_accounts, services
    from globiq.platform.identity.models import EmailCredential

    for name in ACCOUNTS:
        if EmailCredential.objects.filter(email_key=f"{name}@example.test").exists():
            continue
        token = email_accounts.provision(f"{name}@example.test", stored["password"])
        if name == "pending":
            continue
        user_id = email_accounts.verify(token)
        if name == "locked":
            services.set_account_lock(user_id, locked=True)
        elif name == "inactive":
            get_user_model().objects.filter(pk=user_id).update(is_active=False)


def memberships(generated, ids):
    """The two companies and their members, through the real HTTP commands of the product."""
    from django.db import transaction
    from django.db.models import F
    from django.test import Client
    from globiq.platform.identity import tenancy
    from globiq.platform.identity.membership.models import AdminGrant, FounderBootstrap, Membership

    def signed_in(name):
        client = Client(enforce_csrf_checks=True)

        def post(path, body, expected):
            token = client.get("/auth/csrf/", secure=True, HTTP_HOST="localhost").json()["csrfToken"]
            reply = client.post(path, body, content_type="application/json", secure=True, HTTP_HOST="localhost",
                                HTTP_ORIGIN="https://localhost", HTTP_X_CSRFTOKEN=token)
            if reply.status_code != expected:
                raise RuntimeError(f"Seed step {path} answered {reply.status_code}")
            return reply.json() if reply.content else None

        post("/auth/login/", {"email": f"{name}@example.test", "password": generated}, 204)
        return post

    def company(founder, title, slug):
        FounderBootstrap.objects.get_or_create(user_id=ids[founder])
        admin = signed_in(founder)
        created = admin("/membership/organizations/", {"name": title, "slug": slug}, 201)
        base = f"/membership/organizations/{created['organizationId']}"

        def join(name, role):
            ticket = admin(f"{base}/invitations/", {"recipient_id": ids[name], "role": role}, 201)
            member = signed_in(name)("/membership/invitations/accept/",
                                     {"invitation_token": ticket["invitationToken"]}, 201)["membershipId"]
            return lambda kind, **change: admin(f"{base}/members/{member}/{kind}/", {"revision": 1, **change}, 200)
        return join, created["organizationId"]

    nile, nile_id = company("huda", "Nile Trade", "nile-trade")
    nile("sara", "VIEWER")("role", role="REVIEWER")
    nile("laila", "VIEWER")
    nile("dina", "VIEWER")
    nile("samir", "CONTRIBUTOR")("status", status="SUSPENDED")
    nile("rami", "CONTRIBUTOR")("status", status="REMOVED")
    nile("ahmed", "VIEWER")
    # No product command issues a second Admin Grant or removes a role. This one row is a fixture. The owner of the
    # tables is bound by the tenant policies, so it proves the company like everybody else.
    with transaction.atomic():
        tenancy.enter(nile_id, tenancy.Basis.CUSTODIAN)
        ahmed = Membership.objects.filter(user_id=ids["ahmed"])
        ahmed.update(role=None, revision=F("revision") + 1)
        AdminGrant.objects.create(membership=ahmed.get())
    company("karim", "Delta Foods", "delta-foods")[0]("omar", "CONTRIBUTOR")


def seed(restricted=True):
    """Accounts, companies and memberships. A second start changes nothing.

    `restricted` adds the rule of this local server that gives dina a 403. A shared environment has no such rule, so
    there she is an ordinary member.
    """
    from django.conf import settings
    from globiq.platform.identity.membership.models import FounderBootstrap
    from globiq.platform.identity.models import EmailCredential

    path = STATE / "accounts.json"
    if not restricted and path.is_symlink():
        sys.exit("Use a private accounts.json file, not a symbolic link.")
    stored = json.loads(path.read_text(encoding="utf-8")) if path.exists() else None
    if not restricted:
        from django.contrib.auth import get_user_model
        from django.contrib.auth.hashers import check_password

        if path.exists():
            # Every database gets a fresh random password. Verify it without a login, hash upgrade or event.
            if not isinstance(stored, dict) or "contexts" not in stored:
                sys.exit("An earlier seed did not finish. Check the database and private folder.")
            expected = {f"{name}@example.test" for name in ACCOUNTS}
            credentials = dict(EmailCredential.objects.values_list("email_key", "user__password"))
            if (credentials.keys() != expected or not isinstance(stored["contexts"], dict)
                    or stored["contexts"].keys() != {f"{name}@example.test" for name in CONTEXTS}
                    or not isinstance(stored.get("password"), str)
                    or not check_password(stored["password"], credentials["huda@example.test"])):
                sys.exit("This accounts.json belongs to another or an earlier database, or the seed changed.")
        elif get_user_model().objects.exists():
            sys.exit("The database is not empty and accounts.json is missing. Check the environment.")
    if (stored is None and EmailCredential.objects.exists()) or (
        "contexts" not in (stored or {}) and FounderBootstrap.objects.exists()
    ):
        sys.exit("An earlier seed did not finish, or its accounts.json is missing. Start again with an empty "
                 "database (identity_server.py: --reset).")
    if "contexts" in (stored or {}) and not FounderBootstrap.objects.exists():
        sys.exit("This accounts.json belongs to another or an earlier database. Move it away first.")
    if stored is None:
        generated = secrets.token_urlsafe(18)
        stored = {"password": generated}
        with path.open("x", encoding="utf-8") as output:
            json.dump(stored, output)
    provision(stored)
    ids = {key.split("@")[0]: user_id for key, user_id in
           EmailCredential.objects.values_list("email_key", "user_id")}
    contexts = CONTEXTS if restricted else {**CONTEXTS, "dina": member("Nile Trade", "VIEWER", False, 1)}
    if "contexts" not in stored:
        memberships(stored["password"], ids)
        path.write_text(json.dumps({
            "note": "Synthetic accounts of this machine. Everyone has the same password. The accounts under "
                    "contexts can sign in, and each shows what GET /auth/context/ answers after the seed. "
                    "locked, inactive and pending are refused at sign-in.",
            "password": stored["password"], "emails": [f"{name}@example.test" for name in ACCOUNTS],
            "contexts": {f"{name}@example.test": expected for name, expected in contexts.items()},
        }, indent=2), encoding="utf-8")
    # The product has no rule that restricts a member. This one exists only here, to show the 403.
    if restricted:
        settings.ORGANIZATION_CONTEXT_POLICY = lambda user_id: user_id != ids["dina"]


def private_state():
    STATE.mkdir(mode=0o700, parents=True, exist_ok=True)
    if os.name == "nt":
        # chmod cannot restrict Windows ACLs. Remove inherited access before writing any secret.
        line = subprocess.check_output(["whoami", "/user", "/fo", "csv", "/nh"], text=True)
        sid = next(csv.reader([line.strip()]))[1]
        subprocess.run(["icacls", str(STATE), "/inheritance:r", "/grant:r", f"*{sid}:(OI)(CI)F"],
                       check=True, stdout=subprocess.DEVNULL)
    else:
        STATE.chmod(0o700)


@contextmanager
def database(port, seconds=3600):
    """One private loopback cluster for the duration of this developer process."""
    private_state()
    for name in [name for name in os.environ if name.startswith("PG") or name == "DATABASE_URL"]:
        del os.environ[name]
    start_database(port)
    try:
        os.environ.update({
            "DJANGO_SETTINGS_MODULE": "globiq.config.local_synthetic", "GLOBIQ_ENV": "local-synthetic",
            "GLOBIQ_SECRET_KEY": kept_secret("secret-key"), "GLOBIQ_ALLOWED_HOSTS": "localhost,127.0.0.1",
            "GLOBIQ_TRUSTED_PROXIES": "127.0.0.1/32,::1/128", "GLOBIQ_LOCAL_DB_PORT": str(port),
            "GLOBIQ_LOCAL_DB_PASSWORD": kept_secret("db-password"),
            "GLOBIQ_TENANT_PROOF_KEY": kept_secret("tenant-key"),
            "GLOBIQ_LOCAL_SESSION_SECONDS": str(seconds),
        })
        sys.path.insert(0, str(ROOT / "apps/api/src"))
        import psycopg
        with psycopg.connect(host="127.0.0.1", port=port, user=USER, dbname="postgres",
                             password=os.environ["GLOBIQ_LOCAL_DB_PASSWORD"], autocommit=True) as server:
            directory = Path(server.execute("SHOW data_directory").fetchone()[0])
            if not directory.samefile(CLUSTER):
                sys.exit("BLOCKED_ENV: unexpected PostgreSQL cluster")
            if server.execute("SELECT 1 FROM pg_database WHERE datname=%s", (DATABASE,)).fetchone() is None:
                server.execute(f"CREATE DATABASE {DATABASE}")
        import django
        from django.core.management import call_command
        django.setup()
        call_command("migrate", interactive=False, verbosity=0)
        call_command("provision_tenant_isolation", verbosity=0, stdout=StringIO())
        yield
    finally:
        if "django.db" in sys.modules:  # Otherwise the pool would look for the stopped server.
            sys.modules["django.db"].connection.close()
            sys.modules["django.db"].connection.close_pool()
        stop_database()


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--db-port", type=int, default=55438)
    parser.add_argument("--session-seconds", type=int, default=3600, help="a shorter session, to test its expiry")
    parser.add_argument("--reset", action="store_true", help="delete .devenv/identity-server-vs001 first")
    args = parser.parse_args()
    if not 1 <= args.session_seconds <= 3600:
        parser.error("--session-seconds must be 1 to 3600")
    if STATE.is_symlink() or STATE.is_junction() or CLUSTER.is_symlink() or CLUSTER.is_junction():
        parser.error("Refusing redirected local database storage")
    if not 1 <= args.db_port <= 65535 or not 1 <= args.port <= 65535:
        parser.error("Ports must be in 1..65535")
    stop_database()
    if args.reset and STATE.exists():
        shutil.rmtree(STATE)
    with database(args.db_port, args.session_seconds):
        from django.core.management import call_command
        seed()
        print(f"Session server: http://127.0.0.1:{args.port} behind an HTTPS proxy (see apps/api/SESSION_API.md)\n"
              f"Synthetic accounts: {STATE / 'accounts.json'}", flush=True)
        call_command("runserver", f"127.0.0.1:{args.port}", use_reloader=False)


if __name__ == "__main__":
    main()
