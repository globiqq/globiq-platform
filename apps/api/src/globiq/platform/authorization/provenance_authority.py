"""Founder-custodied, signed decisions for two independent provenance operations."""

from datetime import UTC
import json

from django.conf import settings
from django.core.signing import Signer
from django.db import connections, transaction
from django.utils import timezone
from django.utils.crypto import constant_time_compare

from ...capabilities.trade_execution.documents.models import DocumentVersion
from ...capabilities.trade_execution.documents.provenance_models import ProvenanceGrant
from ...capabilities.trade_execution.documents.staging import FIXTURES
from ..identity import tenancy
from ..identity.membership.models import Membership, MembershipStatus, Role
from ..identity.membership.services import Denied, locked_org
from .case_authority import ISSUER

CUSTODIAN = "globiq_provenance_custodian"
SUBMIT = "provenance:submit"
METADATA = "provenance:metadata:read"
PURPOSE = "internal_synthetic_provenance"
EVIDENCE = "L-018:WP-M3-04"
ROLES = (Role.CONTRIBUTOR, Role.REVIEWER)
POLICY_REVISION = 1
FIXTURE_IDS = frozenset(("IV-01", "PV-01", "IV-02"))
METADATA_FIELDS = ("version_id", "document_id", "provenance_revision", "evidence_availability", "observed_at")


def enabled():
    return settings.SYNTHETIC_ORG_BOOTSTRAP and len(settings.PROVENANCE_AUTHORITY_KEY) >= 32


def exact_version(*, organization_id, case_id, document_id, version_id, using="default"):
    version = DocumentVersion.objects.using(using).select_related("document").filter(
        pk=version_id, document_id=document_id, case_id=case_id, organization_id=organization_id,
        document__case_id=case_id, document__organization_id=organization_id,
    ).first()
    if version is None or version.fixture_id not in FIXTURE_IDS:
        raise Denied
    fixture = FIXTURES[version.fixture_id]
    if (fixture.digest, fixture.family, fixture.number, fixture.byte_count) != (
        version.digest, version.document.family, version.number, version.byte_count,
    ):
        raise Denied
    return version


def _scope(version, membership_id, action):
    if action not in (SUBMIT, METADATA):
        raise Denied
    return {
        "organization_id": version.organization_id, "case_id": version.case_id,
        "document_id": version.document_id, "version_id": version.pk,
        "membership_id": membership_id, "action": action, "purpose": PURPOSE,
    }


def _signature(grant):
    payload = [
        str(grant.organization_id), str(grant.case_id), str(grant.document_id), str(grant.version_id),
        str(grant.membership_id), grant.role, grant.action, grant.purpose,
        METADATA_FIELDS if grant.action == METADATA else (),
        grant.fixture_id, grant.digest, grant.issuer, grant.evidence,
        grant.policy_revision, grant.revision, grant.revoked,
        grant.effective_at.astimezone(UTC).isoformat(), grant.expires_at.astimezone(UTC).isoformat(),
    ]
    signer = Signer(key=settings.PROVENANCE_AUTHORITY_KEY, salt="globiq.provenance.v1", fallback_keys=[])
    return signer.signature(json.dumps(payload, separators=(",", ":")))


def qualified(member, version, action, now):
    decision = ProvenanceGrant.objects.filter(**_scope(version, member.pk, action)).order_by("-revision").first()
    if (not enabled() or decision is None or decision.revoked or decision.role != member.role
            or decision.issuer != ISSUER or decision.evidence != EVIDENCE or decision.policy_revision != POLICY_REVISION
            or (decision.fixture_id, decision.digest) != (version.fixture_id, version.digest)
            or not decision.effective_at <= now < decision.expires_at
            or not constant_time_compare(decision.signature, _signature(decision))):
        raise Denied
    return decision


def provision(*, organization_id, case_id, document_id, version_id, membership_id, action, expires_at,
              revoke=False, using="default"):
    """Append a grant or revocation using only the explicitly selected custodian role."""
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
        version = exact_version(organization_id=organization_id, case_id=case_id, document_id=document_id,
                                version_id=version_id, using=using)
        member = Membership.objects.using(using).filter(pk=membership_id, organization_id=organization_id).first()
        if member is None:
            raise Denied
        scope = _scope(version, member.pk, action)
        prior = ProvenanceGrant.objects.using(using).filter(**scope).order_by("-revision").first()
        if revoke:
            if prior is None or prior.revoked:
                raise Denied
            role = prior.role
        else:
            role = member.role
            if member.status != MembershipStatus.ACTIVE or role not in ROLES:
                raise Denied
        decision = ProvenanceGrant(
            **scope, role=role, fixture_id=version.fixture_id, digest=version.digest, issuer=ISSUER,
            evidence=EVIDENCE, policy_revision=POLICY_REVISION, revision=1 if prior is None else prior.revision + 1,
            revoked=revoke, effective_at=now, expires_at=expires_at,
        )
        decision.signature = _signature(decision)
        decision.save(using=using, force_insert=True)
        return decision.pk
