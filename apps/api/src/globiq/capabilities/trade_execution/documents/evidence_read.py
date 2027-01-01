"""Internal O15 handoff of an explicitly qualified, exact synthetic JSON object."""

from contextlib import contextmanager
from dataclasses import dataclass
from uuid import UUID

from django.db import DatabaseError, connection, transaction
from django.http import HttpRequest
from django.utils import timezone

from ....platform.authorization import case_authority, evidence_authority
from ....platform.authorization.enforcement import READ
from ....platform.identity.membership.services import Denied, actor_now
from ..cases.services import locked_member
from .models import DocumentVersion
from .private_source import CustodyUnavailable
from .storage_lifecycle import read_committed


@dataclass(frozen=True)
class VerifiedEvidence:
    content: bytes
    original_locator_status: str = "UNAVAILABLE"


@contextmanager
def open_evidence(request, *, case_id, document_id, version_id):
    """Consume the verified buffer within the guarded synchronous context."""
    if (not evidence_authority.enabled() or not isinstance(request, HttpRequest)
            or any(type(ref) is not UUID for ref in (case_id, document_id, version_id))):
        raise Denied
    if connection.vendor != "postgresql" or connection.in_atomic_block or not connection.get_autocommit():
        raise CustodyUnavailable
    try:
        with transaction.atomic(durable=True):
            with connection.cursor() as cursor:
                cursor.execute("SHOW transaction_isolation")
                if cursor.fetchone()[0] != "read committed":
                    raise CustodyUnavailable
            member = locked_member(request, evidence_authority.ROLES, "extraction.evidence.read", READ)
            version = DocumentVersion.objects.select_related("document", "intent").filter(
                pk=version_id, document_id=document_id, case_id=case_id, organization_id=member.organization_id,
                document__organization_id=member.organization_id, document__case_id=case_id,
            ).first()
            if version is None:
                raise Denied

            def qualify():
                actor_now(request, member.user_id)
                now = timezone.now()
                if case_id not in case_authority.read_grants(member, now, case_id=case_id):
                    raise Denied
                return evidence_authority.qualified(member, version, now).pk

            decision = qualify()
            data = read_committed(version)
            if qualify() != decision:
                raise Denied
            yield VerifiedEvidence(data)
    except DatabaseError:
        raise CustodyUnavailable from None
