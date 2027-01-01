"""Six independent synthetic extraction rights under signed, non-HTTP custody."""

from datetime import UTC
import json
from uuid import UUID

from django.conf import settings
from django.core.signing import Signer
from django.db import connections, transaction
from django.utils import timezone
from django.utils.crypto import constant_time_compare

from ...capabilities.trade_execution.documents.extraction_models import (
    ACTIONS, CANDIDATES, PROCESSING_ACTIONS, PRODUCER, PURPOSE, SOURCE, STORE, SUBMIT,
    ExtractionAttempt, ExtractionGrant,
)
from ...capabilities.trade_execution.documents.mock_extractor import FIELD_KEYS
from ...capabilities.trade_execution.documents.models import DocumentVersion
from ...capabilities.trade_execution.documents.staging import EXTRACTION_FIXTURES, extraction_enabled
from ..identity import tenancy
from ..identity.membership.models import Membership, MembershipStatus, Role
from ..identity.membership.services import Denied, locked_org
from .case_authority import ISSUER

CUSTODIAN = "globiq_extraction_custodian"
EVIDENCE = "L-018:WP-M3-05"
POLICY_REVISION = 1
ROLES = (Role.CONTRIBUTOR, Role.REVIEWER)


def version_scope(version):
    return {"organization_id": version.organization_id, "case_id": version.case_id,
            "document_id": version.document_id, "version_id": version.pk}


def exact_version(*, organization_id, case_id, document_id, version_id, using="default"):
    version = DocumentVersion.objects.using(using).select_related("document").filter(
        id=version_id, document_id=document_id, case_id=case_id, organization_id=organization_id,
        document__case_id=case_id, document__organization_id=organization_id,
    ).first()
    fixture = EXTRACTION_FIXTURES.get(version.fixture_id) if version else None
    if fixture is None or (version.digest, version.byte_count, version.number, version.document.family) != (
        fixture.digest, fixture.byte_count, fixture.number, fixture.family,
    ):
        raise Denied
    return version


def _scope(member, version, action, attempt_id):
    if (action not in ACTIONS or (attempt_id is not None and type(attempt_id) is not UUID)
            or (action in (STORE, SUBMIT) and attempt_id is None)
            or (action not in PROCESSING_ACTIONS and attempt_id is not None)):
        raise Denied
    return {
        **version_scope(version), "membership_id": member.pk, "actor_id": member.user_id,
        "action": action, "purpose": PURPOSE, "attempt_id": attempt_id,
        "producer": PRODUCER if action in PROCESSING_ACTIONS else "",
    }


def _valid_fields(action, fields):
    if type(fields) is not list or len(fields) > len(FIELD_KEYS):
        return False
    if action != CANDIDATES:
        return not fields
    return bool(fields) and all(type(key) is str and key in FIELD_KEYS for key in fields) and (
        len(fields) == len(set(fields))
    )


def _signature(grant):
    payload = [
        str(grant.organization_id), str(grant.case_id), str(grant.document_id), str(grant.version_id),
        str(grant.membership_id), grant.actor_id, grant.role, str(grant.attempt_id), grant.producer,
        grant.action, grant.purpose, grant.fields, grant.fixture_id, grant.digest, grant.issuer,
        grant.evidence, grant.policy_revision, grant.revision, grant.revoked,
        grant.effective_at.astimezone(UTC).isoformat(), grant.expires_at.astimezone(UTC).isoformat(),
    ]
    signer = Signer(key=settings.EXTRACTION_AUTHORITY_KEY, salt="globiq.extraction.v1", fallback_keys=[])
    return signer.signature(json.dumps(payload, separators=(",", ":")))


def qualified(member, version, action, now, *, attempt_id=None):
    if not extraction_enabled():
        raise Denied
    decision = ExtractionGrant.objects.filter(**_scope(member, version, action, attempt_id)).order_by("-revision").first()
    if (decision is None or decision.revoked or decision.role != member.role
            or decision.issuer != ISSUER or decision.evidence != EVIDENCE
            or decision.policy_revision != POLICY_REVISION or (decision.fixture_id, decision.digest) != (
                version.fixture_id, version.digest,
            ) or not decision.effective_at <= now < decision.expires_at
            or not _valid_fields(action, decision.fields)
            or not constant_time_compare(decision.signature, _signature(decision))):
        raise Denied
    return decision


def provision(*, organization_id, case_id, document_id, version_id, membership_id, action, expires_at,
              attempt_id=None, fields=None, revoke=False, using="default"):
    """Append a rights decision under the same organization lock as effects."""
    db = connections[using]
    if not extraction_enabled() or db.vendor != "postgresql":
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
        scope = _scope(member, version, action, attempt_id)
        if attempt_id is not None and not ExtractionAttempt.objects.using(using).filter(
            **version_scope(version), pk=attempt_id, membership_id=member.pk, actor_id=member.user_id,
        ).exists():
            raise Denied
        prior = ExtractionGrant.objects.using(using).filter(**scope).order_by("-revision").first()
        if revoke:
            if prior is None or prior.revoked or fields is not None:
                raise Denied
            role, fields = prior.role, prior.fields
        else:
            role = member.role
            fields = [] if fields is None else fields
            if member.status != MembershipStatus.ACTIVE or role not in ROLES or not _valid_fields(action, fields):
                raise Denied
        decision = ExtractionGrant(
            **scope, role=role, fields=fields, fixture_id=version.fixture_id, digest=version.digest,
            issuer=ISSUER, evidence=EVIDENCE, policy_revision=POLICY_REVISION,
            revision=1 if prior is None else prior.revision + 1, revoked=revoke,
            effective_at=now, expires_at=expires_at,
        )
        decision.signature = _signature(decision)
        decision.save(using=using, force_insert=True)
        return decision.pk
