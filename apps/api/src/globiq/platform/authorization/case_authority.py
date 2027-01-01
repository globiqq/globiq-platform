"""BE-M02 qualification for the bounded WP-M3-01 synthetic authority."""

from datetime import UTC
import hashlib
import json
from pathlib import Path
import unicodedata

from django.conf import settings
from django.core.signing import Signer
from django.db import connections, transaction
from django.utils import timezone
from django.utils.crypto import constant_time_compare

from ...capabilities.trade_execution.cases.models import CaseGrant, TradeCase
from ..identity import tenancy
from ..identity.membership.models import Membership, MembershipStatus, Role
from ..identity.membership.services import Denied, locked_org

CREATE = "case:create"
READ = "case:read"
PURPOSE = "internal_synthetic_case"
ISSUER = "founder_backend_lead"
CUSTODIAN = "globiq_case_custodian"
PROJECTION = "case_id,title"
MANIFEST_SHA256 = "575b85eae060d403e908161b849a00817a1c2afb3bbe57396b2beba613c46087"


def enabled():
    return settings.SYNTHETIC_ORG_BOOTSTRAP and len(settings.CASE_AUTHORITY_KEY) >= 32


def qualified_title(value):
    if type(value) is not str or len(value) > 80:
        raise ValueError("Unqualified title")
    title = unicodedata.normalize("NFC", " ".join(value.split()))
    if not enabled():
        raise Denied
    try:
        manifest = Path(settings.CASE_MANIFEST_PATH).read_bytes()
    except OSError:
        raise Denied from None
    if hashlib.sha256(manifest).hexdigest() != MANIFEST_SHA256:
        raise Denied
    if title not in json.loads(manifest)["titles"]:
        raise ValueError("Unqualified title")
    return title


def _signature(grant):
    def instant(value):
        return value.astimezone(UTC).isoformat()

    values = [
        str(grant.organization_id), str(grant.case_id), str(grant.recipient_id), grant.audience,
        grant.action, grant.purpose, grant.fields, grant.issuer, grant.evidence,
        instant(grant.effective_at), instant(grant.expires_at), grant.revoked, grant.revision,
    ]
    signer = Signer(key=settings.CASE_AUTHORITY_KEY, salt="globiq.case.rights.v1", fallback_keys=[])
    return signer.signature(json.dumps(values, separators=(",", ":")))


def _qualified(grant, now):
    return (
        grant is not None and not grant.revoked and grant.issuer == ISSUER
        and grant.evidence == MANIFEST_SHA256 and grant.effective_at <= now < grant.expires_at
        and constant_time_compare(grant.signature, _signature(grant))
    )


def create_grant(member, now):
    grant = CaseGrant.objects.filter(
        organization_id=member.organization_id, action=CREATE, purpose=PURPOSE,
        recipient_id=member.pk, audience="MEMBERSHIP", case_id__isnull=True,
    ).order_by("-revision").first()
    if not _qualified(grant, now):
        raise Denied
    return grant


def read_grants(member, now, *, case_id=None):
    scope = CaseGrant.objects.filter(
        organization_id=member.organization_id, action=READ, purpose=PURPOSE, fields=PROJECTION,
    )
    if member.role == Role.CONTRIBUTOR:
        scope = scope.filter(audience="MEMBERSHIP", recipient_id=member.pk)
    elif member.role == Role.REVIEWER:
        scope = scope.filter(audience="REVIEWER", recipient_id__isnull=True)
    else:
        raise Denied
    if case_id is not None:
        scope = scope.filter(case_id=case_id)
    return {
        decision.case_id: decision.revision
        for decision in scope.order_by("case_id", "-revision").distinct("case_id")
        if _qualified(decision, now)
    }


def provision(*, organization_id, action, recipient_id, case_id, expires_at, revoke=False, using="default"):
    """Called by the restricted synthetic custodian, outside the request path."""
    db = connections[using]
    if not enabled() or db.vendor != "postgresql":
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
        if recipient_id is not None:
            recipient = Membership.objects.using(using).filter(pk=recipient_id, organization_id=organization_id)
            if not revoke:
                recipient = recipient.filter(role=Role.CONTRIBUTOR, status=MembershipStatus.ACTIVE)
            if not recipient.exists():
                raise Denied
        if action == CREATE and case_id is None and recipient_id is not None:
            fields = ""
        elif action == READ and case_id is not None:
            case = TradeCase.objects.using(using).filter(pk=case_id, organization_id=organization_id).first()
            if case is None:
                raise Denied
            qualified_title(case.title)
            fields = PROJECTION
        else:
            raise Denied
        latest = CaseGrant.objects.using(using).filter(organization_id=organization_id).order_by("-revision").first()
        grant = CaseGrant(
            organization_id=organization_id, case_id=case_id, recipient_id=recipient_id,
            audience="MEMBERSHIP" if recipient_id is not None else "REVIEWER",
            action=action, purpose=PURPOSE, fields=fields, issuer=ISSUER, evidence=MANIFEST_SHA256,
            effective_at=now, expires_at=expires_at, revoked=revoke,
            revision=1 if latest is None else latest.revision + 1,
        )
        grant.signature = _signature(grant)
        grant.save(force_insert=True, using=using)
        return grant.pk
