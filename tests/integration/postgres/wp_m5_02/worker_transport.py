"""Separate disposable SCRAM identities for dispatch and protected execution."""

from contextlib import contextmanager
import secrets
from uuid import uuid4

from wp_m2_01 import MIGRATOR, RUNNER, need

WORKER = "globiq_extraction_worker"
CUSTODIAN = "globiq_extraction_worker_custodian"
EXECUTOR = "globiq_extraction_executor"
EXECUTOR_CUSTODIAN = "globiq_extraction_executor_custodian"


class Transport:
    def __init__(self, cluster):
        self.cluster = cluster
        self.logins = []

    def login(self, role):
        need(role in (WORKER, EXECUTOR), "Unexpected synthetic transport role")
        name, password = f"globiq_service_ci_{uuid4().hex}", secrets.token_hex(32)
        self.cluster.verify_receipt(self.cluster.receipt)
        oid = self.cluster.admin(f"""
            CREATE ROLE {name} LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS
                NOINHERIT PASSWORD '{password}';
            GRANT CONNECT ON DATABASE {self.cluster.name} TO {name};
            GRANT {role} TO {name} WITH INHERIT FALSE, SET TRUE;
            SELECT oid FROM pg_roles WHERE rolname = '{name}';
        """, database=self.cluster.name)
        need(oid.isdecimal(), "Worker transport login identity missing")
        self.logins.append((name, role, oid))
        options = self.cluster.connection_options(RUNNER, self.cluster.name, password)
        return {
            "ENGINE": "django.db.backends.postgresql", "USER": name, "PASSWORD": options.pop("password"),
            "NAME": options.pop("dbname"), "HOST": options.pop("host"), "PORT": options.pop("port"),
            "OPTIONS": {k: v for k, v in options.items() if k != "user"},
        }

    def close(self):
        for name, role, oid in reversed(self.logins):
            need(self.cluster.admin(f"SELECT oid FROM pg_roles WHERE rolname='{name}'") == oid,
                 "Worker login OID changed")
            self.cluster.admin(f"""
                REVOKE CONNECT ON DATABASE {self.cluster.name} FROM {name};
                REVOKE {role} FROM {name};
                DROP ROLE {name};
            """, database=self.cluster.name)
            need(self.cluster.admin(f"SELECT count(*) FROM pg_roles WHERE rolname='{name}'") == "0",
                 "Worker login remains")


@contextmanager
def transport(cluster):
    cluster.verify_receipt(cluster.receipt)
    cluster.inspect_hba()
    hba = cluster.directory / "pg_hba.conf"
    original = hba.read_text(encoding="ascii")
    line = f"host {cluster.name} +{WORKER},+{EXECUTOR} {cluster.gateway}/32 scram-sha-256"
    group = Transport(cluster)
    oids = {}

    def replace_hba(content):
        hba.chmod(0o644)
        hba.write_text(content, encoding="ascii")
        hba.chmod(0o444)
        need(cluster.admin("SELECT pg_reload_conf()") == "t", "Worker HBA reload refused")

    try:
        for role in (WORKER, CUSTODIAN, EXECUTOR, EXECUTOR_CUSTODIAN):
            need(cluster.admin(f"SELECT count(*) FROM pg_roles WHERE rolname='{role}'") == "0",
                 "Worker role already exists")
            oid = cluster.admin(f"""
                CREATE ROLE {role} NOLOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS NOINHERIT;
                GRANT USAGE ON SCHEMA proof TO {role};
                SELECT oid FROM pg_roles WHERE rolname='{role}';
            """, database=cluster.name)
            need(oid.isdecimal(), "Worker role OID missing")
            oids[role] = oid
        cluster.admin(f"""
            GRANT {CUSTODIAN} TO {MIGRATOR} WITH INHERIT FALSE, SET TRUE;
            GRANT {EXECUTOR_CUSTODIAN} TO {MIGRATOR} WITH INHERIT FALSE, SET TRUE;
            GRANT SELECT, INSERT ON proof.identity_extractionjob TO {RUNNER};
            GRANT SELECT ON proof.identity_extractionjob, proof.identity_extractionworker,
                proof.identity_extractionattempt, proof.identity_documentversion, proof.identity_document,
                proof.identity_organization TO {CUSTODIAN};
            -- The organization policy references this column even on the non-resolver branch.
            -- Only the existing grant custodian needs it. Dispatch receives no membership access.
            GRANT SELECT (organization_id) ON proof.identity_membership TO {CUSTODIAN};
            GRANT SELECT, INSERT ON proof.identity_extractionworker TO {EXECUTOR_CUSTODIAN};
            GRANT USAGE ON SEQUENCE proof.identity_extractionworker_id_seq TO {EXECUTOR_CUSTODIAN};
            GRANT SELECT, INSERT ON proof.identity_extractionworkergrant TO {CUSTODIAN};
            GRANT USAGE ON SEQUENCE proof.identity_extractionworkergrant_id_seq TO {CUSTODIAN};
            GRANT SELECT (organization_id, login_role) ON proof.identity_extractionworker TO {WORKER};
            GRANT SELECT (attempt_id, organization_id, state, generation, available_at, lease_until),
                UPDATE (state, generation, lease_owner, lease_until, available_at, failure)
                ON proof.identity_extractionjob TO {WORKER};
            GRANT SELECT (id, is_active, is_staff, is_superuser) ON proof.auth_user TO {EXECUTOR};
            GRANT SELECT ON proof.identity_accountsecurity, proof.identity_sessiongrant,
                proof.identity_organization, proof.identity_membership, proof.identity_casegrant,
                proof.identity_document, proof.identity_documentversion, proof.identity_uploadintent,
                proof.identity_extractionjob, proof.identity_extractionworker, proof.identity_extractionworkergrant,
                proof.identity_extractionattempt, proof.identity_extractiongrant, proof.identity_fieldcandidate TO {EXECUTOR};
            GRANT UPDATE(last_login) ON proof.auth_user TO {EXECUTOR};
            GRANT UPDATE(state,generation,lease_owner,lease_until,available_at,failure,receipt_id)
                ON proof.identity_extractionjob TO {EXECUTOR};
            GRANT UPDATE(state,revision,source_state,failure_code,result_digest,result_grant_id)
                ON proof.identity_extractionattempt TO {EXECUTOR};
            GRANT SELECT, INSERT ON proof.identity_auditdecisionrecord, proof.identity_committedintent TO {EXECUTOR};
            GRANT SELECT, INSERT ON proof.identity_extractionexecutionevidence TO {EXECUTOR};
            GRANT INSERT ON proof.identity_fieldcandidate TO {EXECUTOR};
            GRANT USAGE ON SEQUENCE proof.identity_fieldcandidate_id_seq TO {EXECUTOR};
            ALTER TABLE proof.identity_extractionworker ENABLE ROW LEVEL SECURITY;
            CREATE POLICY dispatch_identity ON proof.identity_extractionworker TO {WORKER}
                USING (login_role = session_user);
            CREATE POLICY executor_identity ON proof.identity_extractionworker TO {EXECUTOR}
                USING (executor_login_role = session_user);
            CREATE POLICY custodial_identity ON proof.identity_extractionworker TO {CUSTODIAN},{EXECUTOR_CUSTODIAN}
                USING (true) WITH CHECK (true);
            ALTER TABLE proof.identity_extractionjob ENABLE ROW LEVEL SECURITY;
            CREATE POLICY worker_proof_tenant ON proof.identity_extractionjob TO {WORKER} USING (EXISTS (
                SELECT 1 FROM proof.identity_extractionworker w
                WHERE w.login_role = session_user AND w.organization_id = identity_extractionjob.organization_id
            ));
            CREATE POLICY executor_proof_tenant ON proof.identity_extractionjob TO {EXECUTOR} USING (EXISTS (
                SELECT 1 FROM proof.identity_extractionworker w
                WHERE w.executor_login_role = session_user AND w.organization_id = identity_extractionjob.organization_id
            ));
            CREATE POLICY worker_proof_backend ON proof.identity_extractionjob TO {RUNNER},{CUSTODIAN}
                USING (true) WITH CHECK (true);
        """, database=cluster.name)
        replace_hba(original.replace("host all all all reject", line + "\n" + "host all all all reject"))
        need(cluster.admin(
            f"SELECT count(*) FROM pg_hba_file_rules WHERE '{cluster.name}' = ANY(database) "
            f"AND '+{WORKER}' = ANY(user_name) AND '+{EXECUTOR}' = ANY(user_name) "
            "AND auth_method='scram-sha-256' AND error IS NULL",
        ) == "1", "Unverified worker SCRAM HBA entry")
        yield group
    finally:
        cluster.verify_receipt(cluster.receipt)
        replace_hba(original)
        cluster.inspect_hba()
        group.close()
        if WORKER in oids:
            cluster.admin("""
                DROP POLICY IF EXISTS worker_proof_tenant ON proof.identity_extractionjob;
                DROP POLICY IF EXISTS executor_proof_tenant ON proof.identity_extractionjob;
                DROP POLICY IF EXISTS worker_proof_backend ON proof.identity_extractionjob;
                ALTER TABLE proof.identity_extractionjob DISABLE ROW LEVEL SECURITY;
                DROP POLICY IF EXISTS dispatch_identity ON proof.identity_extractionworker;
                DROP POLICY IF EXISTS executor_identity ON proof.identity_extractionworker;
                DROP POLICY IF EXISTS custodial_identity ON proof.identity_extractionworker;
                ALTER TABLE proof.identity_extractionworker DISABLE ROW LEVEL SECURITY;
            """, database=cluster.name)
        for role, oid in reversed(tuple(oids.items())):
            need(cluster.admin(f"SELECT oid FROM pg_roles WHERE rolname='{role}'") == oid, "Worker role OID changed")
            cluster.admin(f"""
                REVOKE ALL ON ALL TABLES IN SCHEMA proof FROM {role};
                REVOKE SELECT (organization_id) ON proof.identity_membership FROM {role};
                REVOKE ALL (organization_id, login_role) ON proof.identity_extractionworker FROM {role};
                REVOKE ALL (attempt_id, organization_id, state, generation, available_at, lease_until,
                    lease_owner, failure, receipt_id) ON proof.identity_extractionjob FROM {role};
                REVOKE ALL (id, is_active, is_staff, is_superuser, last_login) ON proof.auth_user FROM {role};
                REVOKE ALL (state, revision, source_state, failure_code, result_digest, result_grant_id)
                    ON proof.identity_extractionattempt FROM {role};
                REVOKE ALL ON ALL SEQUENCES IN SCHEMA proof FROM {role};
                REVOKE USAGE ON SCHEMA proof FROM {role};
                REVOKE {role} FROM {MIGRATOR};
                DROP ROLE {role};
            """, database=cluster.name)
            need(cluster.admin(f"SELECT count(*) FROM pg_roles WHERE rolname='{role}'") == "0", "Worker role remains")
