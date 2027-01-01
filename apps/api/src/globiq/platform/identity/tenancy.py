"""The company of the running transaction, proven to the database (IC-EP04-065).

The database shows a protected row only for a company that this module has signed. A proof is good for one
transaction of one connection, and for a minute. Nothing here accepts a value of a client. The company
comes from the resolved actor, the authenticated worker, the custodian, or the person's own enrollment or
invitation, and `Basis` names which. Without a key, or outside a transaction, everything is unavailable.
"""
from contextlib import nullcontext
from enum import StrEnum
import hashlib
import hmac
from uuid import UUID

from django.conf import settings
from django.db import connections, transaction

from .membership.errors import AuthorityUnavailable

RESOLVER = "globiq_actor_resolver"
LIFETIME_SECONDS = 60
MINIMUM_KEY_BYTES = 32


class Basis(StrEnum):
    """Why the server may work in a company. Each one is established before `enter`."""

    ACTOR = "ACTOR"  # The membership of the trusted context.
    ENROLLMENT = "ENROLLMENT"  # A person who creates their company, or repeats that command.
    INVITATION = "INVITATION"  # A person with the secret of an invitation to them.
    WORKER = "WORKER"  # The company of the worker that the database login identifies.
    CUSTODIAN = "CUSTODIAN"  # A restricted database role outside the request path.
    EVIDENCE_READER = "EVIDENCE_READER"  # An appointed reader. Nobody is appointed today.


class Table(StrEnum):
    """What protects each table. A table that is not listed is closed until it is classified."""

    TENANT = "TENANT"  # Forced Row-Level Security.
    IDENTITY = "IDENTITY"  # Accounts and sessions, by the authenticated person. No company.
    POLICY = "POLICY"  # Fixed product text without customer data.
    SIGNAL = "SIGNAL"  # Insert only. The application cannot read it.
    OWNER = "OWNER"  # The owner's scoped queries and composite company keys. No Row-Level Security in VS-001.
    CLOSED = "CLOSED"  # No right for the application.


TABLES = {
    **dict.fromkeys((
        "identity_organization", "identity_membership", "identity_admingrant", "identity_invitation",
        "identity_membershipevent", "identity_membershipversion", "identity_rightsversion",
        "identity_authorizationevidence",
    ), Table.TENANT),
    **dict.fromkeys((
        "auth_user", "identity_accountsecurity", "identity_emailcredential", "identity_sessiongrant",
        "identity_securityevent", "identity_signinfailure", "identity_founderbootstrap",
        "identity_person",
    ), Table.IDENTITY),
    **dict.fromkeys((
        "identity_auditdecisionrecord", "identity_committedintent", "identity_tradecase", "identity_document",
        "identity_documentversion", "identity_uploadintent", "identity_extractionattempt", "identity_fieldcandidate",
        "identity_reviewevent", "identity_correctionproposal", "identity_scopereviewcoverage",
        "identity_scopereviewfielddecision", "identity_versionscopelink", "identity_comparisonrun",
        "identity_finding", "identity_provenanceclaim", "identity_reliancefact", "identity_casegrant",
        "identity_documentgrant", "identity_documentreadgrant", "identity_evidencereadgrant",
        "identity_extractiongrant", "identity_provenancegrant", "identity_extractionjob", "identity_extractionworker",
        "identity_extractionworkergrant", "identity_extractionexecutionevidence",
    ), Table.OWNER),
    "identity_policyversion": Table.POLICY,
    "identity_refusalsignal": Table.SIGNAL,
    "identity_tenantproofkey": Table.CLOSED,
}


def _key():
    key = settings.TENANT_PROOF_KEY.encode("utf-8")
    if len(key) < MINIMUM_KEY_BYTES:
        raise AuthorityUnavailable("No tenant proof key is configured")
    return hashlib.sha256(key).digest()


def in_transaction(using="default"):
    """The caller's transaction, or a short one of its own. A proof means nothing without one."""
    return nullcontext() if connections[using].in_atomic_block else transaction.atomic(using=using)


def _prove(kind, subject, using):
    key, db = _key(), connections[using]
    if db.vendor != "postgresql" or not db.in_atomic_block:
        raise AuthorityUnavailable("A PostgreSQL transaction is required")
    with db.cursor() as cursor:
        cursor.execute("SELECT pg_backend_pid(), pg_current_xact_id()::text, "
                       "floor(extract(epoch FROM clock_timestamp()))::bigint")
        backend, transaction_id, now = cursor.fetchone()
        text = f"v1|{kind}|{subject}|{backend}|{transaction_id}|{now + LIFETIME_SECONDS}"
        proof = f"{text}|{hmac.new(key, text.encode('ascii'), hashlib.sha256).hexdigest()}"
        # The database must agree. Otherwise a wrong key would look like a company without rows.
        cursor.execute("WITH proof AS MATERIALIZED (SELECT set_config(%s, %s, true)) "
                       "SELECT globiq_proven(%s) FROM proof", (f"globiq.{kind}_proof", proof, kind))
        if cursor.fetchone()[0] != str(subject):
            raise AuthorityUnavailable("The database does not accept the tenant proof")


def enter(organization_id, basis, *, using="default"):
    """Work in this company until the transaction ends. The proof is no authorization of anything."""
    if type(basis) is not Basis:
        raise TypeError("The basis of the proof is required")
    _prove("tenant", UUID(str(organization_id)), using)


def prove_actor(user_id):
    """Let the resolver answer the own facts of this person, in this transaction."""
    if type(user_id) is not int:
        raise TypeError("A person is required")
    _prove("actor", user_id, "default")


def _own(user_id, question, *parameters):
    prove_actor(user_id)
    with connections["default"].cursor() as cursor:
        cursor.execute(question, parameters)
        return cursor.fetchone()[0]


def has_membership(user_id):
    """Any membership of this person, in any company and state."""
    return _own(user_id, "SELECT globiq_has_membership()")


def has_active_membership(user_id):
    return _own(user_id, "SELECT jsonb_array_length(globiq_own_memberships()) > 0")


def invited_to(user_id, digest):
    """The company of the invitation to this person with this secret, or None."""
    return _own(user_id, "SELECT globiq_own_invitation(%s)", digest)


def provisioning(schema):
    """Statements for the database administrator, after the migrations and after each new key.

    Send them one by one, in one transaction. The first ones create the resolver role when it is missing, and
    give it four tables to read and the functions that answer the actor. No application role is a member of it.
    The final statement takes two binary parameters. Never interpolate the pads into SQL.
    Only an administrator can complete the logging controls before binding the parameters.
    """
    if not schema.isidentifier() or not schema.isascii():
        raise ValueError("A plain schema name is required")
    return [f"""
        DO $$ BEGIN
            IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = '{RESOLVER}') THEN
                CREATE ROLE {RESOLVER} NOLOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS NOINHERIT;
            END IF;
            IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname = '{RESOLVER}'
                       AND (rolcanlogin OR rolsuper OR rolcreatedb OR rolcreaterole OR rolreplication OR rolbypassrls))
               OR EXISTS (SELECT 1 FROM pg_auth_members
                          WHERE '{RESOLVER}'::regrole IN (roleid, member)) THEN
                RAISE EXCEPTION 'The resolver role must have no attributes and no members';
            END IF;
        END $$;""", f"""
        GRANT USAGE ON SCHEMA {schema} TO {RESOLVER};
        GRANT SELECT ON {schema}.identity_membership, {schema}.identity_organization, {schema}.identity_admingrant,
            {schema}.identity_invitation TO {RESOLVER};
        ALTER FUNCTION {schema}.globiq_own_memberships() OWNER TO {RESOLVER};
        ALTER FUNCTION {schema}.globiq_has_membership() OWNER TO {RESOLVER};
        ALTER FUNCTION {schema}.globiq_own_invitation(text) OWNER TO {RESOLVER};""",
        "SET LOCAL log_statement = 'none';", "SET LOCAL log_min_error_statement = 'panic';",
        "SET LOCAL log_min_duration_statement = -1;", "SET LOCAL log_min_duration_sample = -1;",
        "SET LOCAL log_transaction_sample_rate = 0;", "SET LOCAL log_parameter_max_length = 0;",
        "SET LOCAL log_parameter_max_length_on_error = 0;", f"""
        INSERT INTO {schema}.identity_tenantproofkey (singleton, inner_pad, outer_pad)
            VALUES (true, %s, %s)
            ON CONFLICT (singleton) DO UPDATE SET inner_pad = EXCLUDED.inner_pad, outer_pad = EXCLUDED.outer_pad;"""]


def proof_parameters():
    key = _key().ljust(64, b"\0")
    inner, outer = (bytes(byte ^ mask for byte in key) for mask in (0x36, 0x5C))
    return inner, outer
