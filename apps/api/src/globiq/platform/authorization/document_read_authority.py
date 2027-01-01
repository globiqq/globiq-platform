"""Exact-version source-read decisions, separate from intake rights."""

from datetime import UTC
import json

from django.conf import settings
from django.core.signing import Signer
from django.db import connections, transaction
from django.utils import timezone
from django.utils.crypto import constant_time_compare

from ...capabilities.trade_execution.documents.models import DocumentReadGrant, DocumentVersion
from ...capabilities.trade_execution.documents.staging import FIXTURES
from ..identity import tenancy
from ..identity.membership.models import Membership, MembershipStatus, Role
from ..identity.membership.services import Denied, locked_org
from .case_authority import ISSUER

CUSTODIAN = "globiq_doc_read_custodian"
ACTION = "document:read"
PURPOSE = "internal_synthetic_read"
BYTE_SCOPE = "FULL_FIXTURE"
EVIDENCE = "L-018:WP-M3-03"
ROLES = (Role.CONTRIBUTOR, Role.REVIEWER)


def enabled():
    return settings.SYNTHETIC_ORG_BOOTSTRAP and len(settings.DOCUMENT_READ_AUTHORITY_KEY) >= 32


def _scope(version, membership_id):
    return {
        "organization_id": version.organization_id, "case_id": version.case_id,
        "document_id": version.document_id, "version_id": version.pk, "membership_id": membership_id,
        "action": ACTION, "purpose": PURPOSE, "byte_scope": BYTE_SCOPE,
    }


def _signature(grant):
    payload = [
        str(grant.organization_id), str(grant.case_id), str(grant.document_id), str(grant.version_id),
        str(grant.membership_id), grant.role, grant.action, grant.purpose, grant.byte_scope,
        grant.fixture_id, grant.digest, grant.issuer, grant.evidence, grant.revision, grant.revoked,
        grant.effective_at.astimezone(UTC).isoformat(), grant.expires_at.astimezone(UTC).isoformat(),
    ]
    signer = Signer(key=settings.DOCUMENT_READ_AUTHORITY_KEY, salt="globiq.document.read.v1", fallback_keys=[])
    return signer.signature(json.dumps(payload, separators=(",", ":")))


def qualified(member, version, now):
    decision = DocumentReadGrant.objects.filter(**_scope(version, member.pk)).order_by("-revision").first()
    if (not enabled() or decision is None or decision.revoked or decision.role != member.role
            or decision.issuer != ISSUER or decision.evidence != EVIDENCE
            or (decision.fixture_id, decision.digest) != (version.fixture_id, version.digest)
            or not decision.effective_at <= now < decision.expires_at
            or not constant_time_compare(decision.signature, _signature(decision))):
        raise Denied
    return decision


def provision(*, organization_id, case_id, document_id, version_id, membership_id, expires_at,
              revoke=False, using="default"):
    """Append an exact grant or revoke it under the shared organization lock."""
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
        version = DocumentVersion.objects.using(using).select_related("document").filter(
            pk=version_id, organization_id=organization_id, case_id=case_id, document_id=document_id,
        ).first()
        member = Membership.objects.using(using).filter(pk=membership_id, organization_id=organization_id).first()
        if version is None or member is None:
            raise Denied
        fixture = FIXTURES.get(version.fixture_id)
        if fixture is None or (fixture.digest, fixture.family, fixture.number, fixture.byte_count) != (
            version.digest, version.document.family, version.number, version.byte_count,
        ):
            raise Denied

        scope = _scope(version, membership_id)
        decisions = DocumentReadGrant.objects.using(using)
        if revoke:
            prior = decisions.filter(**scope).order_by("-revision").first()
            if prior is None or prior.revoked:
                raise Denied
            role = prior.role
        else:
            role = member.role
            if member.status != MembershipStatus.ACTIVE or role not in ROLES:
                raise Denied
        latest = decisions.filter(organization_id=organization_id).order_by("-revision").first()
        decision = DocumentReadGrant(
            **scope, role=role, fixture_id=version.fixture_id, digest=version.digest, issuer=ISSUER,
            evidence=EVIDENCE, revision=1 if latest is None else latest.revision + 1,
            revoked=revoke, effective_at=now, expires_at=expires_at,
        )
        decision.signature = _signature(decision)
        decision.save(using=using, force_insert=True)
        return decision.pk
