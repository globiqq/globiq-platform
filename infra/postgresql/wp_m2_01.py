"""CI-only PostgreSQL proof. Nothing uses a caller-supplied endpoint or DSN."""
import argparse
from dataclasses import dataclass
import ipaddress
import json
import os
from pathlib import Path
import re
import secrets
import subprocess
import sys
import tempfile
import time
import traceback

IMAGE = "postgres:17.11@sha256:ff87138949ad9a46f32ff23bd6852b52ce024a13dffe9b4087be98292cdd3b4f"
MAINT = "globiq_test_wpm201_maint"
PROVISIONER = "globiq_m2_provisioner"
MIGRATOR = "globiq_m2_migrator"
RUNNER = "globiq_m2_runner"
ROLES = (PROVISIONER, MIGRATOR, RUNNER)
ROOT = Path(__file__).resolve().parents[2]
SUITE = ROOT / "tests/integration/postgres"
RUN_ID = re.compile(r"[0-9]{1,20}_[0-9]{1,10}")
DB_NAME = re.compile(r"globiq_test_[0-9]{1,20}_[0-9]{1,10}")


class ProofError(RuntimeError):
    pass


def need(condition, message):
    if not condition:
        raise ProofError(message)


def verify_environment(run_id):
    need(sys.platform == "linux" and os.getenv("GITHUB_ACTIONS") == "true"
         and os.getenv("RUNNER_ENVIRONMENT") == "github-hosted"
         and os.getenv("GLOBIQ_ENV") == "ci-synthetic", "BLOCKED_ENV: hosted synthetic CI required")
    need(RUN_ID.fullmatch(run_id) and
         run_id == f"{os.getenv('GITHUB_RUN_ID')}_{os.getenv('GITHUB_RUN_ATTEMPT')}",
         "BLOCKED_ENV: invalid run identity")
    need(not any(k.startswith("PG") or k in ("DATABASE_URL", "DJANGO_SETTINGS_MODULE")
                 for k in os.environ), "BLOCKED_ENV: inherited connection settings refused")


def docker(*args, data=None, timeout=90):
    result = subprocess.run(
        ["docker", *args], input=data, encoding="utf-8", capture_output=True, timeout=timeout,
    )
    # Connection settings, SQL inputs and process output never appear in failures.
    if result.returncode:
        raise ProofError(f"Docker {args[0]} failed (exit {result.returncode})")
    return result.stdout.strip()


@dataclass(frozen=True)
class Receipt:
    cluster: str
    container: str
    database: str
    oid: int
    owner: str
    roles: tuple


class Cluster:
    def __init__(self, run_id, directory):
        verify_environment(run_id)
        self.run_id = run_id
        self.name = f"globiq_test_{run_id}"
        self.directory = Path(directory)
        self.passwords = {role: secrets.token_hex(32) for role in ROLES}
        self.network = self.container = self.receipt = None
        self.role_ids = ()
        self.token = secrets.token_hex(16)

    def inspect(self, kind, resource):
        data = json.loads(docker(kind, "inspect", resource))[0]
        labels = data.get("Labels") if kind == "network" else data["Config"]["Labels"]
        need(data["Id"] == resource and labels.get("globiq.wp.m2.01") == self.token,
             "Refusing resource without run identity")
        return data

    def start(self):
        self.network = docker("network", "create", "--label", f"globiq.wp.m2.01={self.token}",
                              f"globiq-m2-{self.token}")
        network = self.inspect("network", self.network)
        self.network_name = network["Name"]
        gateway = ipaddress.IPv4Address(network["IPAM"]["Config"][0]["Gateway"])
        self.gateway = str(gateway)
        hba = self.directory / "pg_hba.conf"
        password_file = self.directory / "bootstrap-password"
        hba.write_text(
            f"local all postgres peer\n"
            f"host {MAINT} {PROVISIONER} {gateway}/32 scram-sha-256\n"
            f"host {self.name} {MIGRATOR},{RUNNER} {gateway}/32 scram-sha-256\n"
            "host all all all reject\n", encoding="ascii",
        )
        password_file.write_text(secrets.token_hex(32), encoding="ascii")
        # The bind-mounted files are readable by the container's postgres user.
        # Their host parent directory is private and removed by temporary-directory cleanup.
        hba.chmod(0o444)
        password_file.chmod(0o444)
        self.container = docker(
            "run", "--detach", "--pull", "never", "--network", self.network_name,
            "--label", f"globiq.wp.m2.01={self.token}", "--publish", "127.0.0.1::5432",
            "--env", f"POSTGRES_DB={MAINT}", "--env", "POSTGRES_PASSWORD_FILE=/proof-password",
            "--env", "POSTGRES_INITDB_ARGS=--auth-local=peer --auth-host=scram-sha-256",
            "--mount", f"type=bind,src={hba},dst=/proof-hba,readonly",
            "--mount", f"type=bind,src={password_file},dst=/proof-password,readonly",
            IMAGE, "-c", "hba_file=/proof-hba", "-c", "password_encryption=scram-sha-256",
            "-c", "log_min_error_statement=panic",
        )
        until = time.monotonic() + 40
        while True:
            try:
                identity = self.admin(
                    "SELECT system_identifier::text || ':' || current_setting('server_version_num') "
                    "FROM pg_control_system()"
                )
                self.endpoint()
                break
            except ProofError:
                if time.monotonic() >= until:
                    raise
                time.sleep(0.5)
        self.cluster, version = identity.split(":")
        need(version == "170011" and self.cluster.isdigit(), "Unexpected server version or identity")
        for role in ROLES:
            attrs = "CREATEDB" if role == PROVISIONER else "NOCREATEDB"
            self.admin(f"CREATE ROLE {role} LOGIN {attrs} NOSUPERUSER NOCREATEROLE "
                       f"NOREPLICATION NOBYPASSRLS NOINHERIT PASSWORD '{self.passwords[role]}';")
            self.role_ids = (*self.role_ids, (role, self.role_oid(role)))
        self.admin(f"REVOKE CONNECT, TEMPORARY ON DATABASE {MAINT} FROM PUBLIC; "
                   f"GRANT CONNECT ON DATABASE {MAINT} TO {PROVISIONER};")
        self.hba_rules = self.inspect_hba()

    def endpoint(self):
        info = self.inspect("container", self.container)
        image = json.loads(docker("image", "inspect", IMAGE))[0]
        ports = info["NetworkSettings"]["Ports"].get("5432/tcp") or []
        reference = "postgres@" + IMAGE.split("@", 1)[1]
        need(info["Image"] == image["Id"] and reference in image["RepoDigests"]
             and info["Config"]["Image"] == IMAGE and info["State"]["Running"]
             and len(ports) == 1 and ports[0]["HostIp"] == "127.0.0.1",
             "Unverified database image or port mapping")
        # Pin both the published port and the server address expected inside Docker.
        address = info["NetworkSettings"]["Networks"][self.network_name]["IPAddress"]
        return int(ports[0]["HostPort"]), str(ipaddress.IPv4Address(address))

    def admin(self, sql, database=MAINT):
        self.inspect("container", self.container)
        need(database == MAINT or database == self.name, "Unknown socket target")
        return docker("exec", "--interactive", "--user", "postgres", self.container,
                      "psql", "-XAtq", "-v", "ON_ERROR_STOP=1", "-d", database, data=sql)

    def role_oid(self, role):
        need(role in ROLES, "Unknown role")
        return int(self.admin(f"SELECT oid FROM pg_roles WHERE rolname='{role}'"))

    def inspect_hba(self):
        need(self.admin("SHOW hba_file") == "/proof-hba", "Unexpected HBA file")
        out = self.admin(
            "SELECT concat_ws('|', type, array_to_string(database, ','), "
            "array_to_string(user_name, ','), coalesce(address, ''), coalesce(netmask, ''), "
            "auth_method, coalesce(error, '')) FROM pg_hba_file_rules ORDER BY rule_number NULLS FIRST"
        )
        expected = [
            "local|all|postgres|||peer|",
            f"host|{MAINT}|{PROVISIONER}|{self.gateway}|255.255.255.255|scram-sha-256|",
            f"host|{self.name}|{MIGRATOR},{RUNNER}|{self.gateway}|255.255.255.255|scram-sha-256|",
            "host|all|all|all||reject|",
        ]
        need(out.splitlines() == expected, "Unexpected HBA ordering or parsing")
        return expected

    def connection_options(self, role, database, password):
        verify_environment(self.run_id)
        need(role in (*ROLES, "postgres") and database in (MAINT, self.name),
             "Unknown host database or role")
        port, _ = self.endpoint()
        return dict(host="127.0.0.1", port=port, dbname=database, user=role,
                    password=password, require_auth="scram-sha-256", sslmode="disable",
                    connect_timeout=4, options="-c search_path=proof,pg_catalog -c statement_timeout=8000")

    def connect(self, role, *, database=None, autocommit=True, password=None):
        import psycopg

        database = database or (MAINT if role == PROVISIONER else self.name)
        if password is None:
            password = self.passwords[role]
        opts = self.connection_options(role, database, password)
        connection = psycopg.connect(**opts, autocommit=True)
        try:
            expected_port, address = self.endpoint()
            observed = connection.execute(
                "SELECT current_database(), session_user, current_user, "
                "host(inet_server_addr()), host(inet_client_addr()), current_setting('server_version_num')"
            ).fetchone()
            need(opts["port"] == expected_port and observed == (
                database, role, role, address, self.gateway, "170011",
            ), "Unverified TCP database identity")
            connection.autocommit = autocommit
        except Exception:
            connection.close()
            raise
        return connection

    def database_row(self):
        row = self.admin(f"SELECT oid::text || ':' || pg_get_userbyid(datdba) "
                         f"FROM pg_database WHERE datname='{self.name}'")
        if not row:
            return None
        oid, owner = row.split(":")
        return int(oid), owner

    def provision(self):
        from psycopg import sql

        need(self.receipt is None and self.database_row() is None,
             "Refusing to adopt a pre-existing database")
        with self.connect(PROVISIONER) as connection:
            connection.execute(sql.SQL("CREATE DATABASE {} TEMPLATE template0").format(sql.Identifier(self.name)))
        row = self.database_row()
        need(row is not None and row[1] == PROVISIONER, "Unexpected newly created database owner")
        self.receipt = Receipt(self.cluster, self.container, self.name, row[0], row[1], self.role_ids)
        self.verify_receipt(self.receipt)
        self.admin(f"REVOKE ALL ON DATABASE {self.name} FROM PUBLIC; "
                   f"GRANT CONNECT ON DATABASE {self.name} TO {MIGRATOR},{RUNNER}; "
                   f"REVOKE ALL ON SCHEMA public FROM PUBLIC; "
                   f"CREATE SCHEMA proof AUTHORIZATION {MIGRATOR}; "
                   f"GRANT USAGE ON SCHEMA proof TO {RUNNER};", database=self.name)
        return self.receipt

    def verify_receipt(self, receipt):
        need(receipt is not None and receipt == self.receipt
             and receipt.container == self.container and receipt.database == self.name
             and DB_NAME.fullmatch(receipt.database), "Refusing target without this run's receipt")
        self.endpoint()
        need(self.admin("SELECT system_identifier FROM pg_control_system()") == receipt.cluster
             and self.database_row() == (receipt.oid, receipt.owner)
             and tuple((r, self.role_oid(r)) for r in ROLES) == receipt.roles,
             "Run-owned database or role identity no longer matches")

    def drop(self):
        from psycopg import sql

        self.verify_receipt(self.receipt)
        with self.connect(PROVISIONER) as connection:
            connection.execute(sql.SQL("DROP DATABASE {}").format(sql.Identifier(self.name)))
        need(self.database_row() is None, "Database remains after drop")
        self.receipt = None

    def close(self):
        if self.container:
            if self.receipt is not None:
                self.drop()
            need(self.database_row() is None, "Refusing role teardown with an unowned database")
            for role, oid in reversed(self.role_ids):
                need(self.role_oid(role) == oid, "Refusing role teardown with changed role identity")
                if role == PROVISIONER:
                    self.admin(f"REVOKE CONNECT ON DATABASE {MAINT} FROM {PROVISIONER}")
                self.admin(f"DROP ROLE {role}")
                need(not self.admin(f"SELECT oid FROM pg_roles WHERE rolname='{role}'"), "Role remains after drop")
                self.role_ids = tuple(pair for pair in self.role_ids if pair[0] != role)
            self.inspect("container", self.container)
            docker("rm", "--force", "--volumes", self.container)
            need(self.container not in docker("ps", "--all", "--quiet", "--no-trunc").splitlines(),
                 "Container remains after removal")
            self.container = None
        if self.network:
            self.inspect("network", self.network)
            docker("network", "rm", self.network)
            self.network = None


def lifecycle(run_id, operation, *, cleanup=None):
    """Always collect work and teardown failures independently."""
    errors = []
    # TemporaryDirectory also handles any attempt that fails prior to Docker startup.
    with tempfile.TemporaryDirectory(prefix="wp-m2-01-") as directory:
        cluster = Cluster(run_id, directory)
        try:
            cluster.start()
            operation(cluster)
        except Exception as exc:
            errors.append(("work", type(exc).__name__, getattr(exc, "sqlstate", None)))
            print("Work error locations: " + " -> ".join(
                f"{Path(frame.filename).name}:{frame.lineno}" for frame in traceback.extract_tb(exc.__traceback__)
            ), flush=True)
            if isinstance(exc, ProofError):
                print(f"Work failure: {exc}", flush=True)
        try:
            (cleanup or Cluster.close)(cluster)
        except Exception as exc:
            errors.append(("cleanup", type(exc).__name__, getattr(exc, "sqlstate", None)))
            # A rescue attempt uses the same identity checks; it cannot clear the failure.
            try:
                cluster.close()
            except Exception:
                errors.append(("rescue", "CleanupFailed", None))
    need(not Path(directory).exists(), "Temporary credential directory remains")
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--pg10-probe", choices=("work", "cleanup"), help=argparse.SUPPRESS)
    args = parser.parse_args()
    try:
        verify_environment(args.run_id)
    except ProofError as exc:
        print(exc)
        return 2
    sys.path.insert(0, str(SUITE))
    # The proof suite imports the same module instance when this file is the entry point.
    sys.modules["wp_m2_01_environment"] = sys.modules[__name__]
    from wp_m2_01.proof import run

    docker("pull", IMAGE, timeout=180)
    return run(args.run_id, pg10_probe=args.pg10_probe)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except ProofError as exc:
        print(f"WP-M2-01 failed: {exc}")
        sys.exit(1)
