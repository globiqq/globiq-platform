"""Independent, signed synthetic document rights under restricted non-HTTP custody."""

from datetime import UTC
import json

from django.conf import settings
from django.core.signing import Signer
from django.db import connections, transaction
from django.utils import timezone
from django.utils.crypto import constant_time_compare

from ...capabilities.trade_execution.cases.models import TradeCase
from ...capabilities.trade_execution.documents.models import DocumentGrant
from ...capabilities.trade_execution.documents.staging import intake_fixture
from ..identity import tenancy
from ..identity.membership.models import Membership, MembershipStatus, Role
from ..identity.membership.services import Denied, locked_org
from .case_authority import ISSUER

CUSTODIAN = "globiq_document_custodian"
PURPOSE = "internal_synthetic_intake"
UPLOAD = "document:upload"
STORE = "document:store"
COMMIT = "document:commit"


def enabled():
    return settings.SYNTHETIC_ORG_BOOTSTRAP and len(settings.DOCUMENT_AUTHORITY_KEY) >= 32


def _signature(grant):
    payload = [
        str(grant.organization_id), str(grant.case_id), str(grant.membership_id), grant.action,
        grant.purpose, grant.fixture_id, grant.digest, grant.issuer,
        grant.effective_at.astimezone(UTC).isoformat(), grant.expires_at.astimezone(UTC).isoformat(),
        grant.revision, grant.revoked,
    ]
    return Signer(key=settings.DOCUMENT_AUTHORITY_KEY, salt="globiq.document.rights.v1", fallback_keys=[]).signature(
        json.dumps(payload, separators=(",", ":")),
    )


def qualified(member, case, fixture_id, action, now):
    fixture = intake_fixture(fixture_id)
    if fixture is None:
        raise Denied
    decision = DocumentGrant.objects.filter(
        organization_id=member.organization_id, case_id=case.pk, membership_id=member.pk,
        fixture_id=fixture_id, action=action, purpose=PURPOSE,
    ).order_by("-revision").first()
    if (decision is None or decision.revoked or decision.issuer != ISSUER or decision.digest != fixture.digest
            or not decision.effective_at <= now < decision.expires_at
            or not constant_time_compare(decision.signature, _signature(decision))):
        raise Denied
    return decision


def provision(*, organization_id, case_id, membership_id, action, fixture_id, expires_at, revoke=False,
              using="default"):
    """Append a decision. Revocation uses the same organization lock as effects."""
    fixture = intake_fixture(fixture_id)
    db = connections[using]
    if not enabled() or db.vendor != "postgresql" or fixture is None or action not in (UPLOAD, STORE, COMMIT):
        raise Denied
    with transaction.atomic(using=using):
        with db.cursor() as cursor:
            cursor.execute("SELECT current_user")
            if cursor.fetchone()[0] != CUSTODIAN:
                raise Denied
        tenancy.enter(organization_id, tenancy.Basis.CUSTODIAN, using=using)
        locked_org(organization_id, using=using)
        now = timezone.now()
        if timezone.is_naive(expires_at) or expires_at <= now:
            raise ValueError("Invalid expiry")
        recipient = Membership.objects.using(using).filter(pk=membership_id, organization_id=organization_id)
        if not revoke:
            recipient = recipient.filter(status=MembershipStatus.ACTIVE, role=Role.CONTRIBUTOR)
        if not recipient.exists() or not TradeCase.objects.using(using).filter(
            pk=case_id, organization_id=organization_id,
        ).exists():
            raise Denied
        latest = DocumentGrant.objects.using(using).filter(organization_id=organization_id).order_by("-revision").first()
        decision = DocumentGrant(
            organization_id=organization_id, case_id=case_id, membership_id=membership_id, action=action,
            purpose=PURPOSE, fixture_id=fixture_id, digest=fixture.digest, issuer=ISSUER, effective_at=now,
            expires_at=expires_at, revision=1 if latest is None else latest.revision + 1, revoked=revoke,
        )
        decision.signature = _signature(decision)
        decision.save(using=using, force_insert=True)
        return decision.pk
