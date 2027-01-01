"""Rehearse docs/07-operations/vs-001-devops-handoff.md on one private, temporary PostgreSQL 17 cluster of this machine.

    python tests/integration/vs001_session/shared_rehearsal.py --site apps/web/dist

It runs the documented steps as separate processes, each with its own database login, starts the application with
Waitress as the restricted role, and drives it with shared_smoke.py through a real TLS connection. A small proxy here
plays the web server of the environment, with the routes and headers of the guide. It never connects to a supplied
database. The two parts are independent, each with its own cluster, so they can run at the same time: --part environment
(preparation, seed, reset) and --part server (Waitress, forwarded headers, the five routes in detail).

LOCAL_DEVELOPER_CHECK, not product evidence. It proves nothing about a real proxy, network, TLS to PostgreSQL or host.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
import http.client
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import mimetypes
import os
from pathlib import Path
import re
import secrets
import shutil
import socket
import ssl
import subprocess
import sys
from tempfile import TemporaryDirectory
from threading import Thread
import time

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/dev"))
import identity_server as local
import live_smoke
import shared_smoke

PYTHON, ADMIN = sys.executable, "rehearsal_admin"
WAITRESS = shutil.which("waitress-serve", path=str(Path(PYTHON).parent))
# The command of the guide. No --trusted-proxy: the application itself decides whom to believe, by the real peer.
SERVE = ("--threads=8", "--no-clear-untrusted-proxy-headers", "globiq.config.wsgi:application")
API = re.compile(r"^/auth/(csrf|login|session|logout|context)/$")
passed = 0


def check(condition, label):
    global passed
    if not condition:
        raise AssertionError(label)
    passed += 1
    print(f"ok: {label}", flush=True)


def free_port():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


class Environment:
    """What an operator types, for one environment."""

    def __init__(self, name, folder, db_port, admin_password):
        self.name, self.database = name, f"globiq_{name}"
        self.state, self.db_port = folder / name, db_port
        self.passwords = {"admin": admin_password, "owner": secrets.token_urlsafe(24), "app": secrets.token_urlsafe(24)}
        self.shared = {
            "GLOBIQ_ENV": f"{name}-synthetic", "GLOBIQ_SECRET_KEY": secrets.token_urlsafe(48),
            "GLOBIQ_TENANT_PROOF_KEY": secrets.token_urlsafe(48), "GLOBIQ_ALLOWED_HOSTS": "localhost",
            "GLOBIQ_TRUSTED_PROXIES": "127.0.0.1/32", "GLOBIQ_DB_HOST": "127.0.0.1", "GLOBIQ_DB_PORT": str(db_port),
        }

    def variables(self, login, **changes):
        user = ADMIN if login == "admin" else f"{self.database}_{login}"
        clean = {key: value for key, value in os.environ.items()
                 if not key.startswith(("GLOBIQ_", "PG", "DJANGO_")) and key != "DATABASE_URL"}
        return {**clean, **self.shared, "PYTHONUTF8": "1", "PYTHONPATH": str(ROOT / "apps/api/src"),
                "GLOBIQ_DB_USER": user, "GLOBIQ_DB_PASSWORD": self.passwords[login], **changes}

    def run(self, login, *command, **changes):
        return subprocess.run([PYTHON, *map(str, command)], cwd=ROOT, env=self.variables(login, **changes),
                              capture_output=True, text=True, encoding="utf-8", timeout=180)

    def must(self, login, *command):
        done = self.run(login, *command)
        if done.returncode:
            raise AssertionError(f"{command}: {done.stdout}{done.stderr}")
        return done.stdout

    def manage(self, login, *command, **changes):
        return self.run(login, "apps/api/manage.py", *command, "--settings=globiq.config.shared_synthetic", **changes)

    def psql(self, *arguments, database="postgres", text=None):
        return subprocess.run([local.program("psql"), "-X", "-w", "-h", "127.0.0.1", "-p", str(self.db_port), "-U", ADMIN,
                               "-d", database, *arguments], cwd=ROOT, input=text, capture_output=True, text=True,
                              encoding="utf-8", env={**self.variables("admin"), "PGPASSWORD": self.passwords["admin"]})

    def create(self):
        """Step 1 of the guide. A person sets the passwords with \\password."""
        done = self.psql("-v", f"environment={self.name}", "-f", "infra/synthetic/prepare_database.sql")
        if done.returncode:
            raise AssertionError(done.stderr)
        for login in ("owner", "app"):
            self.psql("-v", "ON_ERROR_STOP=1", text=f"ALTER ROLE {self.database}_{login} PASSWORD "
                                                    f"'{self.passwords[login]}';").check_returncode()

    def prepare(self):
        """Steps 2 to 4 of the guide."""
        for login, command in (("owner", ("migrate", "--no-input")), ("admin", ("provision_tenant_isolation",))):
            done = self.manage(login, *command)
            if done.returncode:
                raise AssertionError(f"{command}: {done.stderr}")
        self.must("owner", "scripts/dev/shared_environment.py", "grant")

    def seed(self):
        return self.must("owner", "scripts/dev/shared_environment.py", "seed", "--state", self.state)

    def refused_seed(self, state, reason):
        done = self.run("owner", "scripts/dev/shared_environment.py", "seed", "--state", state)
        return done.returncode != 0 and reason in done.stderr

    @contextmanager
    def application(self, login="app", **changes):
        port, log = free_port(), open(self.state.parent / f"{self.name}-app.log", "ab")
        process = subprocess.Popen([WAITRESS, f"--listen=127.0.0.1:{port}", *SERVE], cwd=ROOT, stdout=log, stderr=log,
                                   env=self.variables(login, **changes))
        try:
            yield port if listening(process, port) else None
        finally:
            stop(process)
            log.close()


def listening(process, port):
    """False when the process ended by itself. The application is loaded before Waitress listens."""
    deadline = time.monotonic() + 60
    while process.poll() is None:
        with socket.socket() as sock:
            if sock.connect_ex(("127.0.0.1", port)) == 0:
                return True
        if time.monotonic() > deadline:
            raise AssertionError("Waitress neither listens nor ends")
        time.sleep(0.2)
    return False


def stop(process):
    if os.name == "nt" and process.poll() is None:  # waitress-serve.exe starts Python as a child.
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(process.pid)], check=False, capture_output=True)
    process.kill()
    process.wait()


def probe(port, path, host="localhost", method="GET"):
    connection = http.client.HTTPConnection("127.0.0.1", port, timeout=30)
    connection.request(method, path, headers={"Host": host})
    answer = connection.getresponse()
    result = answer.status, answer.read().decode(), answer.headers
    connection.close()
    return result


@contextmanager
def web_server(site, api_port, folder):
    """The routes and headers of the guide: five API routes, then a file, then the page."""
    class Proxy(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def log_message(self, *args):
            pass

        def answer(self, status, headers, content):
            self.send_response_only(status)
            for name, value in (*headers, ("Content-Length", str(len(content)))):
                self.send_header(name, value)
            self.end_headers()
            self.wfile.write(content)

        def do_GET(self):
            path = self.path.split("?")[0]
            body = self.rfile.read(int(self.headers.get("Content-Length") or 0))
            if API.match(path):
                upstream = http.client.HTTPConnection("127.0.0.1", api_port, timeout=60)
                upstream.putrequest(self.command, self.path, skip_host=True, skip_accept_encoding=True)
                for name, value in self.headers.items():
                    if name.lower() not in ("connection", "content-length", "forwarded") and not name.lower().startswith("x-forwarded-"):
                        upstream.putheader(name, value)
                upstream.putheader("X-Forwarded-For", self.client_address[0])
                upstream.putheader("X-Forwarded-Proto", "https")
                upstream.putheader("Content-Length", str(len(body)))
                upstream.endheaders(body)
                reply = upstream.getresponse()
                kept = [(name, value) for name, value in reply.getheaders()
                        if name.lower() not in ("connection", "content-length", "transfer-encoding", "date", "server")]
                self.answer(reply.status, kept, reply.read())
                upstream.close()
                return
            file = (site / path.lstrip("/")).resolve()
            if not (file.is_file() and file.is_relative_to(site)):
                file = site / "index.html"
            kind = "text/javascript" if file.suffix == ".js" else mimetypes.guess_type(file.name)[0]
            self.answer(200, [("Content-Type", kind or "application/octet-stream"),
                              ("Content-Security-Policy", "frame-ancestors 'none'")], file.read_bytes())

        do_POST = do_GET

    key, certificate = folder / "tls.key", folder / "tls.crt"
    if not key.exists():
        subprocess.run([local.program("openssl"), "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-days", "1",
                        "-subj", "//CN=localhost" if "MSYSTEM" in os.environ else "/CN=localhost",
                        "-addext", "subjectAltName=DNS:localhost", "-keyout", str(key), "-out", str(certificate)],
                       check=True, capture_output=True)
    server = ThreadingHTTPServer(("127.0.0.1", 0), Proxy)
    tls = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    tls.load_cert_chain(certificate, key)
    server.socket = tls.wrap_socket(server.socket, server_side=True)
    thread = Thread(target=server.serve_forever)
    thread.start()
    try:
        yield f"https://localhost:{server.server_port}", certificate
    finally:
        server.shutdown()
        thread.join()
        server.server_close()


def smoke(environment, site, folder, **changes):
    with environment.application(**changes) as port, web_server(site, port, folder) as (origin, certificate):
        return environment.run("app", "scripts/dev/shared_smoke.py", "--origin", origin, "--accounts",
                               environment.state / "accounts.json", "--ca-file", certificate)


def answer(port, *headers, peer="127.0.0.1"):
    """The status of a session read that reaches Waitress from this peer address with exactly these headers."""
    connection = http.client.HTTPConnection("127.0.0.1", port, timeout=30, source_address=(peer, 0))
    connection.putrequest("GET", "/auth/session/", skip_host=True)
    for name, value in (("Host", "localhost"), *headers):
        connection.putheader(name, value)
    connection.endheaders()
    status = connection.getresponse().status
    connection.close()
    return status


def serve(folder, site, db_port, admin_password):
    """Waitress in front of the application: what it listens on, whom the application believes, and the five routes."""
    environment = Environment("development", folder, db_port, admin_password)
    environment.create()
    environment.prepare()
    environment.seed()
    https = ("X-Forwarded-Proto", "https")
    with environment.application() as port:
        for path in ("live", "ready"):
            done = subprocess.run([local.program("curl"), "-s", "-w", " %{http_code}", "-H", "Host: localhost",
                                   f"http://127.0.0.1:{port}/health/{path}"], capture_output=True, text=True)
            check(done.stdout == '{"status": "ok"} 200', f"the documented probe {path}: {done.stdout}")
        outside = {item[4][0] for item in socket.getaddrinfo(socket.gethostname(), port, socket.AF_INET)} - {"127.0.0.1"}
        for address in outside:
            with socket.socket() as sock:
                sock.settimeout(3)
                check(sock.connect_ex((address, port)) != 0, "Waitress does not listen on the network")
        # 401 is an answer over HTTPS. 301 sends the caller to HTTPS, so its header was not believed.
        check(answer(port, https) == 401, "HTTPS as the trusted proxy reports it")
        check(answer(port) == answer(port, ("X-Forwarded-Proto", "http")) == 301, "no HTTPS without the proxy's word")
        for label, *forged in (
            ("the protocol", https), ("a trusted client address", https, ("X-Forwarded-For", "127.0.0.1")),
            ("the Forwarded header", https, ("Forwarded", "for=127.0.0.1;proto=https")),
        ):
            check(answer(port, *forged, peer="127.0.0.2") == 301, f"another peer cannot forge {label}")
        check(answer(port, ("X_Forwarded_Proto", "https")) == 301, "an underscore is not the header of the proxy")
        check(answer(port, ("Forwarded", "proto=https")) == 301, "the Forwarded header is never believed")
        check(answer(port, https, https) == 301, "a repeated protocol is discarded")

        done = subprocess.run([PYTHON, "-c", "import sys, live_smoke; from pathlib import Path; "
                               "live_smoke.main(Path(sys.argv[1]), int(sys.argv[2]))", str(environment.state), str(port)],
                              cwd=Path(__file__).parent, capture_output=True, text=True)
        check(done.returncode == 0, f"the five routes in detail: {done.stdout.strip()} {done.stderr.strip()}")

        # One client behind the proxy writes another address on the left each time. The proxy's own entry counts.
        def guess(number):
            person = live_smoke.Browser(port, f"203.0.113.{number}, 198.51.100.7")
            return person.login(f"nobody-{secrets.token_hex(6)}@example.test", "wrong")[0]

        with ThreadPoolExecutor(8) as pool:
            counted = list(pool.map(guess, range(1, 56)))
        check((counted.count(401), counted.count(429)) == (50, 5), "a forged client address does not avoid the limit")

        with web_server(site, port, folder) as (origin, certificate):
            person = shared_smoke.Browser(origin, ssl.create_default_context(cafile=certificate))
            forged = {"X-Forwarded-Proto": "http", "X-Forwarded-For": "127.0.0.1", "Forwarded": "proto=http"}
            check(person.api("GET", "/auth/csrf/", None, forged)[0] == 200, "the web server replaces forged headers")
    done = smoke(environment, site, folder)
    check(done.returncode == 0, f"smoke through HTTPS and Waitress: {done.stdout.strip()} {done.stderr.strip()}")
    no_secret_in_the_log(folder, environment)


def outage(environment, stop_database):
    """The database goes away under a running application."""
    with environment.application() as port:
        check(probe(port, "/health/ready")[0] == 200, "ready before the outage")
        stop_database()
        check(probe(port, "/health/ready")[0] == 503, "not ready without the database")
        check(probe(port, "/health/live")[0] == 200, "alive without the database")


def rehearse(folder, site, db_port, admin_password):
    development = Environment("development", folder, db_port, admin_password)
    staging = Environment("staging", folder, db_port, admin_password)
    for bad in ("production", "missing"):
        refused = development.psql(*(("-v", f"environment={bad}") if bad != "missing" else ()),
                                   "-f", "infra/synthetic/prepare_database.sql")
        check(refused.returncode != 0, f"the preparation refuses the environment name {bad}")
    # Exercise the guard on an unrelated database inside this disposable cluster only.
    development.psql("-c", "CREATE DATABASE globiq_development").check_returncode()
    refused = development.psql("-v", "environment=development", "-f", "infra/synthetic/prepare_database.sql")
    check(refused.returncode != 0 and development.psql(
        "-Atc", "SELECT count(*) FROM pg_roles WHERE rolname = 'globiq_development_app'"
    ).stdout.strip() == "0", "preparation refuses an unrelated database before creating roles")
    development.psql("-c", "ALTER DATABASE globiq_development RENAME TO untouched_fixture").check_returncode()
    development.create()
    with development.application() as port:
        status, body, _ = probe(port, "/health/ready")
        check((status, json.loads(body)) == (503, {"status": "unavailable"}), "not ready before the migrations")
        check(probe(port, "/health/live")[0] == 200, "alive before the migrations")
    done = development.manage("owner", "migrate", "--no-input")
    check(done.returncode == 0, f"the restricted owner applies every migration {done.stderr[-300:]}")
    check("[ ]" not in development.manage("owner", "showmigrations").stdout, "no migration is left")
    development.must("owner", "scripts/dev/shared_environment.py", "grant")
    with development.application() as port:
        check(probe(port, "/health/ready")[0] == 503, "not ready before tenant isolation is prepared")
    check(development.manage("owner", "provision_tenant_isolation").returncode != 0, "the owner cannot prepare isolation")
    check(development.manage("app", "migrate", "--no-input").returncode != 0, "the application cannot migrate")
    limit = development.run("app", "-c", "import django; django.setup(); from django.db import connection as c; "
                            "k = c.cursor(); k.execute('SHOW transaction_timeout'); print(k.fetchone()[0])",
                            DJANGO_SETTINGS_MODULE="globiq.config.shared_synthetic")
    check(limit.stdout.strip() == "55s", f"a transaction of the application ends before its tenant proof {limit.stderr[-300:]}")
    development.prepare()
    development.seed()
    accounts = (development.state / "accounts.json").read_bytes()
    check(json.loads(accounts)["contexts"]["dina@example.test"]["status"] == 200, "no local-only rule for dina")

    counts = "SELECT (SELECT count(*) FROM auth_user), (SELECT count(*) FROM identity_membership), " \
             "(SELECT count(*) FROM identity_securityevent)"
    before = development.psql("-Atc", counts, database=development.database).stdout
    development.seed()
    development.must("owner", "scripts/dev/shared_environment.py", "grant")
    check(before == development.psql("-Atc", counts, database=development.database).stdout
          and accounts == (development.state / "accounts.json").read_bytes(), f"a second seed changes nothing: {before.strip()}")
    check(development.refused_seed(folder / "other", "accounts.json is missing"), "a seed without its accounts file stops")
    (folder / "partial").mkdir()
    (folder / "partial/accounts.json").write_text(json.dumps({"password": json.loads(accounts)["password"]}), encoding="utf-8")
    check(development.refused_seed(folder / "partial", "did not finish"), "an interrupted seed stops")
    check(development.run("app", "scripts/dev/shared_environment.py", "seed", "--state", folder / "x").returncode != 0,
          "the application cannot seed")
    check(json.loads(accounts)["password"] not in development.seed(), "the seed does not print the password")

    with development.application() as port:
        status, body, headers = probe(port, "/health/ready")
        check((status, json.loads(body)) == (200, {"status": "ok"}) and "no-store" in headers["Cache-Control"], "ready")
        check(probe(port, "/health/ready", host="elsewhere.example")[0] == 400, "a probe needs an allowed Host")
        check(probe(port, "/health/ready", method="POST")[0] == 403, "a probe is a read: CSRF refuses a POST")
        check(probe(port, "/auth/session/")[0] == 301, "plain HTTP is only for the probes")
        development.psql("-c", "REVOKE SELECT ON identity_emailcredential FROM globiq_development_app",
                         database=development.database).check_returncode()
        check(probe(port, "/health/ready")[0] == 503 and probe(port, "/health/live")[0] == 200,
              "missing email lookup grant stops readiness only")
        development.must("owner", "scripts/dev/shared_environment.py", "grant")
        check(probe(port, "/health/ready")[0] == 200, "restored grants restore readiness")
    for run in (1, 2):
        done = smoke(development, site, folder)
        check(done.returncode == 0, f"smoke through HTTPS, run {run}: {done.stdout.strip()} {done.stderr.strip()}")

    for command in (("expire_refusal_signals",), ("email_accounts", "purge-attempts")):
        check(development.manage("owner", *command).returncode == 0, f"the daily step {command[0]} runs as the owner")

    for login in ("admin", "owner"):
        with development.application(login) as port:
            check(port is None, f"the application does not start as {login}")
    development.psql("-c", f"ALTER ROLE {development.database}_app BYPASSRLS").check_returncode()
    refused = development.psql("-v", "environment=development", "-f", "infra/synthetic/prepare_database.sql")
    check(refused.returncode != 0, "preparation refuses a pre-existing privileged role")
    with development.application() as port:
        check(port is None, "the application does not start when its role can skip the policies")
    development.psql("-c", f"ALTER ROLE {development.database}_app NOBYPASSRLS")
    with development.application(GLOBIQ_TENANT_PROOF_KEY=secrets.token_urlsafe(48)) as port:
        check(probe(port, "/health/ready")[0] == 503, "not ready with another proof key")
    with development.application(GLOBIQ_DB_PASSWORD="wrong") as port:
        check(port is None, "the application does not start without a database login")

    # An accidental credential write grant is unsafe even for a non-owner with no role memberships.
    development.psql("-c", "GRANT UPDATE (password) ON auth_user TO globiq_development_app",
                     database=development.database).check_returncode()
    with development.application() as port:
        check(port is None, "a login allowed to change passwords cannot start")
    development.psql("-c", "REVOKE UPDATE (password) ON auth_user FROM globiq_development_app",
                     database=development.database).check_returncode()
    staging.create()
    crossed = development.psql("-Atc", "SELECT has_database_privilege('globiq_staging_app', 'globiq_development', 'CONNECT'), "
                                       "has_database_privilege('globiq_development_app', 'globiq_staging', 'CONNECT')")
    check(crossed.stdout.strip() == "f|f", "no application role can connect to the other environment")
    staging.prepare()
    check(staging.refused_seed(development.state, "belongs to another"), "a seed with the file of the other environment stops")
    staging.seed()
    check(staging.refused_seed(development.state, "belongs to another"),
          "a populated staging database refuses the development accounts file")
    done = smoke(staging, site, folder)
    check(done.returncode == 0, f"smoke of the second environment: {done.stdout.strip()} {done.stderr.strip()}")

    drop = ("-c", f"DROP DATABASE {development.database}")
    with development.application() as port:
        probe(port, "/health/ready")
        check("being accessed by other users" in development.psql(*drop).stderr, "a reset needs a stopped application")
    time.sleep(1)
    check(development.psql(*drop).returncode == 0, "the reset removes the one database")
    development.create()
    development.prepare()
    check(development.refused_seed(development.state, "belongs to another"), "a reset needs a new accounts file")
    check(development.psql("-Atc", "SELECT count(*) FROM auth_user", database=development.database).stdout.strip() == "0",
          "the refused seed created nobody")
    (development.state / "accounts.json").unlink()
    development.seed()
    done = smoke(development, site, folder)
    check(done.returncode == 0 and accounts != (development.state / "accounts.json").read_bytes(),
          f"smoke after the reset, with a new password: {done.stdout.strip()} {done.stderr.strip()}")
    done = smoke(staging, site, folder)
    check(done.returncode == 0, f"the reset did not touch the other environment {done.stderr.strip()}")

    return development, staging


def no_secret_in_the_log(folder, *environments):
    known = [value for item in environments for value in
             (*item.passwords.values(), item.shared["GLOBIQ_SECRET_KEY"], item.shared["GLOBIQ_TENANT_PROOF_KEY"],
              json.loads((item.state / "accounts.json").read_text())["password"])]
    logs = "".join(path.read_text(encoding="utf-8", errors="replace") for path in folder.glob("*-app.log"))
    check(logs and not any(value in logs for value in known), "no secret in the log of the application")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--site", type=Path, required=True, help="the output of `npm run build`")
    parser.add_argument("--part", choices=("environment", "server"), help="only one of the two parts")
    args = parser.parse_args()
    site = args.site.resolve()
    if not (site / "index.html").is_file():
        parser.error("--site has no index.html")
    if WAITRESS is None:
        parser.error("Run it with a Python environment that has apps/api/requirements.lock: waitress-serve is missing")
    for part in (args.part,) if args.part else ("environment", "server"):
        cluster(part, site)
    print(f"LOCAL_DEVELOPER_CHECK: {passed} checks of the shared environment passed")


def cluster(part, site):
    with TemporaryDirectory(prefix="vs001-shared-", ignore_cleanup_errors=True) as name:
        folder, port, password = Path(name), free_port(), secrets.token_urlsafe(24)
        (folder / "admin").write_text(password, encoding="ascii")
        subprocess.run([local.program("initdb"), "-D", str(folder / "pgdata"), "-U", ADMIN, "-E", "UTF8", "--locale=C",
                        "-A", "scram-sha-256", f"--pwfile={folder / 'admin'}"], check=True, stdout=subprocess.DEVNULL)
        control = [local.program("pg_ctl"), "-D", str(folder / "pgdata"), "-w"]
        subprocess.run([*control, "-l", str(folder / "postgresql.log"), "-o",
                        f"-p {port} -c listen_addresses=127.0.0.1 -c unix_socket_directories=", "start"],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            if part == "server":
                serve(folder, site, port, password)
            else:
                environments = rehearse(folder, site, port, password)
                outage(environments[0], lambda: subprocess.run([*control, "-m", "fast", "stop"], check=True,
                                                               stdout=subprocess.DEVNULL))
                no_secret_in_the_log(folder, *environments)
        finally:
            subprocess.run([*control, "-m", "immediate", "stop"], check=False, stdout=subprocess.DEVNULL,
                           stderr=subprocess.DEVNULL)


if __name__ == "__main__":
    main()
