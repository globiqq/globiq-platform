"""Resolve the database-authenticated worker and its signed, exact-job rights."""

from datetime import UTC
import json

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.signing import Signer
from django.db import connections, transaction
from django.utils import timezone
from django.utils.crypto import constant_time_compare

from ...capabilities.trade_execution.documents.extraction_job_models import (
    EXECUTOR_PRINCIPAL, PRINCIPAL, ExtractionJob, ExtractionWorker, ExtractionWorkerGrant,
)
from ...capabilities.trade_execution.documents.extraction_models import PROCESSING_ACTIONS, PRODUCER, PURPOSE
from ...capabilities.trade_execution.documents.models import DocumentVersion
from ..identity import tenancy
from ..identity.membership.services import Denied, locked_org
from ..identity.models import SessionGrant
from .case_authority import ISSUER

WORKER_ROLE = "globiq_extraction_worker"
CUSTODIAN = "globiq_extraction_worker_custodian"
EXECUTOR_ROLE = "globiq_extraction_executor"
EXECUTOR_CUSTODIAN = "globiq_extraction_executor_custodian"
EVIDENCE = "L-018:WP-M5-02"
POLICY = 1


def enabled():
    return settings.SYNTHETIC_ORG_BOOTSTRAP and len(settings.EXTRACTION_WORKER_AUTHORITY_KEY) >= 32


def _connection_identity(*, using):
    db = connections[using]
    if not settings.SYNTHETIC_ORG_BOOTSTRAP or db.vendor != "postgresql":
        raise Denied
    with db.cursor() as cursor:
        cursor.execute("SELECT current_user, session_user, current_setting('transaction_isolation')")
        role, login, isolation = cursor.fetchone()
    if isolation != "read committed":
        raise Denied
    return role, login


def dispatch_organization():
    role, login = _connection_identity(using="default")
    if role != WORKER_ROLE:
        raise Denied
    organization = ExtractionWorker.objects.filter(login_role=login).order_by("organization_id").values_list(
        "organization_id", flat=True,
    ).first()
    if organization is None:
        raise Denied
    return organization


def principal():
    role, login = _connection_identity(using="default")
    if role != EXECUTOR_ROLE or not enabled():
        raise Denied
    worker = ExtractionWorker.objects.filter(
        executor_login_role=login, principal=PRINCIPAL, executor_principal=EXECUTOR_PRINCIPAL,
    ).first()
    if worker is None:
        raise Denied
    actor = worker.audit_actor_id
    if (not get_user_model().objects.filter(pk=actor, is_active=False, is_staff=False, is_superuser=False).exists()
            or tenancy.has_membership(actor)
            or SessionGrant.objects.filter(user_id=actor).exists()):
        raise Denied
    # Its own company only, and only what its queries already read there.
    tenancy.enter(worker.organization_id, tenancy.Basis.WORKER)
    return worker


def _selectors(job):
    return {"organization_id": job.organization_id, "case_id": job.case_id,
            "document_id": job.document_id, "version_id": job.version_id}


def _signature(grant):
    payload = [
        str(grant.job_id), grant.worker_id, str(grant.organization_id), str(grant.case_id),
        str(grant.document_id), str(grant.version_id), grant.action, grant.purpose, grant.producer,
        grant.digest, grant.family, grant.profile, grant.issuer, grant.evidence, grant.revision,
        grant.policy_revision, grant.revoked, grant.effective_at.astimezone(UTC).isoformat(),
        grant.expires_at.astimezone(UTC).isoformat(),
    ]
    signer = Signer(key=settings.EXTRACTION_WORKER_AUTHORITY_KEY, salt="globiq.extraction.worker.v1", fallback_keys=[])
    return signer.signature(json.dumps(payload, separators=(",", ":")))


def qualified(worker, job, version, now):
    if worker.organization_id != job.organization_id:
        raise Denied
    records = []
    for action in PROCESSING_ACTIONS:
        grant = ExtractionWorkerGrant.objects.filter(
            **_selectors(job), worker=worker, job=job, action=action, purpose=PURPOSE, producer=PRODUCER,
        ).order_by("-revision").first()
        if (grant is None or grant.revoked or not grant.effective_at <= now < grant.expires_at
                or (grant.issuer, grant.evidence, grant.policy_revision) != (ISSUER, EVIDENCE, POLICY)
                or (grant.digest, grant.family, grant.profile) != (
                    version.digest, version.document.family, job.attempt.profile,
                ) or not constant_time_compare(grant.signature, _signature(grant))):
            raise Denied
        records.append(grant)
    return tuple(records)


def provision(*, job_id, organization_id, action, expires_at, revoke=False, using="default"):
    """Append a synthetic worker decision via the restricted non-HTTP connection."""
    if action not in PROCESSING_ACTIONS:
        raise Denied
    with transaction.atomic(using=using):
        if not enabled() or _connection_identity(using=using)[0] != CUSTODIAN:
            raise Denied
        tenancy.enter(organization_id, tenancy.Basis.CUSTODIAN, using=using)
        locked_org(organization_id, using=using)
        now = timezone.now()
        if timezone.is_naive(expires_at) or expires_at <= now:
            raise Denied
        worker = ExtractionWorker.objects.using(using).filter(organization_id=organization_id).first()
        job = ExtractionJob.objects.using(using).select_related("attempt").filter(
            pk=job_id, organization_id=organization_id,
        ).first()
        if worker is None or job is None:
            raise Denied
        version = DocumentVersion.objects.using(using).select_related("document").get(pk=job.version_id)
        scope = dict(**_selectors(job), worker=worker, job=job, action=action, purpose=PURPOSE, producer=PRODUCER)
        prior = ExtractionWorkerGrant.objects.using(using).filter(**scope).order_by("-revision").first()
        if revoke and (prior is None or prior.revoked):
            raise Denied
        grant = ExtractionWorkerGrant(
            **scope, issuer=ISSUER, evidence=EVIDENCE, digest=version.digest, family=version.document.family,
            profile=job.attempt.profile, policy_revision=POLICY, revision=1 if prior is None else prior.revision + 1,
            effective_at=now, expires_at=expires_at, revoked=revoke,
        )
        grant.signature = _signature(grant)
        grant.save(using=using, force_insert=True)
        return grant.pk
