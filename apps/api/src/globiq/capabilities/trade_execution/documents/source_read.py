"""Guard the internal handoff of one exact verified source buffer."""

from contextlib import contextmanager
from uuid import UUID

from django.db import DatabaseError, connection, transaction
from django.http import HttpRequest
from django.utils import timezone

from ....platform.authorization import case_authority, document_read_authority as rights
from ....platform.authorization.enforcement import InternalOperation
from ....platform.identity.membership.services import Denied, actor_now
from ..cases.services import locked_member
from . import storage_lifecycle
from .models import DocumentVersion
from .staging import CustodyUnavailable, FIXTURES, read_verified


def _qualify(request, member, version):
    actor_now(request, member.user_id)
    now = timezone.now()
    if version.case_id not in case_authority.read_grants(member, now, case_id=version.case_id):
        raise Denied
    return rights.qualified(member, version, now)


@contextmanager
def open_verified_source(request, *, case_id, document_id, version_id):
    """Yield a bounded buffer to a synchronous internal consumer under lock.

    Callers must finish the internal handoff inside the context. Any later
    disclosure or processing requires separate current authorization.
    """
    if (not rights.enabled() or not isinstance(request, HttpRequest)
            or any(type(ref) is not UUID for ref in (case_id, document_id, version_id))):
        raise Denied
    if connection.vendor != "postgresql":
        raise CustodyUnavailable
    try:
        if connection.in_atomic_block or not connection.get_autocommit():
            raise CustodyUnavailable
        with transaction.atomic(durable=True):
            # A waiting reader must see the grant revision committed by the lock holder.
            with connection.cursor() as cursor:
                cursor.execute("SHOW transaction_isolation")
                if cursor.fetchone()[0] != "read committed":
                    raise CustodyUnavailable
            member = locked_member(request, rights.ROLES, InternalOperation.SOURCE_READ)
            version = DocumentVersion.objects.select_related("document").filter(
                pk=version_id, document_id=document_id, case_id=case_id, organization_id=member.organization_id,
                document__organization_id=member.organization_id, document__case_id=case_id,
            ).first()
            if version is None:
                raise Denied
            decision = _qualify(request, member, version)
            fixture = FIXTURES.get(version.fixture_id)
            if fixture is None or (fixture.digest, fixture.byte_count, fixture.family, fixture.number) != (
                version.digest, version.byte_count, version.document.family, version.number,
            ):
                raise CustodyUnavailable
            if storage_lifecycle.is_managed(version.intent):
                data = storage_lifecycle.read_committed(version)
            else:
                _, data = read_verified(version.fixture_id, version.document.family)
            if _qualify(request, member, version).pk != decision.pk:
                raise Denied
            yield data
    except DatabaseError:
        raise CustodyUnavailable from None
