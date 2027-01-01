"""Is the process alive, and can it serve people. For probes inside the private network, with fixed answers."""
import logging

from django.conf import settings
from django.db import DatabaseError, connection, transaction
from django.http import JsonResponse
from django.views.decorators.http import require_safe

from ..platform.identity import tenancy
from ..platform.identity.membership.errors import AuthorityUnavailable

logger = logging.getLogger(__name__)
# The application's own login, without any way around the tenant policies.
RESTRICTED = """
    SELECT session_user = current_user AND rolname = %s
        AND NOT (rolsuper OR rolbypassrls OR rolcreaterole OR rolcreatedb OR rolreplication)
        AND NOT EXISTS (SELECT 1 FROM pg_auth_members WHERE member = r.oid)
        AND NOT EXISTS (SELECT 1 FROM pg_database WHERE datdba = r.oid)
        AND NOT EXISTS (SELECT 1 FROM pg_class WHERE relowner = r.oid)
        AND NOT EXISTS (SELECT 1 FROM pg_proc WHERE proowner = r.oid)
        AND NOT has_schema_privilege(r.oid, 'public', 'CREATE')
        AND NOT has_database_privilege(current_database(), 'CREATE')
        AND NOT EXISTS (
            SELECT 1 FROM pg_database WHERE datname IN ('globiq_development', 'globiq_staging')
            AND datname <> current_database() AND has_database_privilege(oid, 'CONNECT'))
        AND NOT EXISTS (
            SELECT 1 FROM pg_class c WHERE c.relnamespace = 'public'::regnamespace AND (
                (c.relname = 'identity_tenantproofkey' AND has_any_column_privilege(c.oid, 'SELECT,INSERT,UPDATE'))
                OR (c.relname = 'auth_user' AND has_column_privilege(c.oid, 'password', 'UPDATE'))
                OR (c.relname = 'identity_emailcredential' AND has_any_column_privilege(c.oid, 'INSERT,UPDATE'))
            ))
        AND current_setting('server_version_num')::int / 10000 = 17
    FROM pg_roles r WHERE rolname = current_user"""


def login_is_restricted():
    with connection.cursor() as cursor:
        cursor.execute(RESTRICTED, (settings.RUNTIME_LOGIN,))
        return cursor.fetchone() == (True,)


def _problem():
    if not login_is_restricted():
        return "the database login is not the restricted application role on PostgreSQL 17"
    with transaction.atomic():
        # Fails before migration 0020, before the preparation of tenant isolation, and with another proof key.
        tenancy.has_membership(0)
    with connection.cursor() as cursor:
        # Check the five auth routes without inserting a session, incrementing a limit or changing a user.
        cursor.execute("""
            SELECT has_table_privilege('identity_sessiongrant', 'INSERT')
               AND has_table_privilege('identity_signinfailure', 'INSERT')
               AND has_table_privilege('identity_securityevent', 'INSERT')
               AND has_column_privilege('identity_sessiongrant', 'revoked_at', 'UPDATE')
               AND has_column_privilege('auth_user', 'last_login', 'UPDATE')
               AND has_sequence_privilege('identity_securityevent_id_seq', 'USAGE')
               AND has_sequence_privilege('identity_signinfailure_id_seq', 'USAGE')
               AND NOT EXISTS (
                   SELECT 1 FROM unnest(ARRAY['auth_user', 'identity_emailcredential', 'identity_accountsecurity',
                       'identity_sessiongrant', 'identity_signinfailure', 'identity_membership', 'identity_organization',
                       'identity_admingrant']) AS required(tbl) WHERE NOT has_table_privilege(tbl, 'SELECT'))
        """)
        return None if cursor.fetchone()[0] else "the application role lacks required auth privileges"


@require_safe
def live(request):
    return JsonResponse({"status": "ok"})


@require_safe
def ready(request):
    try:
        problem = _problem()
    except (DatabaseError, AuthorityUnavailable) as exc:
        problem = type(exc).__name__  # The text of a database error can name the host.
    if problem is None:
        return JsonResponse({"status": "ok"})
    logger.error("Not ready: %s", problem)
    return JsonResponse({"status": "unavailable"}, status=503)
