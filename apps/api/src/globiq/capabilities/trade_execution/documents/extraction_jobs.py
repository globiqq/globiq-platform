"""Internal PostgreSQL outbox, leased local execution and fenced O18 acceptance."""

from dataclasses import dataclass
from datetime import timedelta
import json
from struct import unpack
from uuid import UUID, uuid4

from django.conf import settings
from django.contrib.auth import get_user_model
from django.db import connection, transaction
from django.db.models import Q

from ....platform.audit.intents import EXTRACTION_RESULT, Intent, IntentConflict, canonical_digest
from ....platform.audit.models import CommittedIntent, ExtractionExecutionEvidence
from ....platform.audit.services import AppliedDecision, Unavailable, locked_receipt, record_applied
from ....platform.authorization import case_authority, extraction_authority as rights, extraction_worker_authority as service
from ....platform.identity.membership.models import Membership, MembershipStatus
from ....platform.identity.membership.services import Denied, locked_org
from ....platform.identity.models import SessionGrant
from . import extraction, mock_extractor, storage_lifecycle
from .extraction_job_models import ExtractionJob
from .extraction_models import PROCESSING_ACTIONS, PRODUCER, PURPOSE, REQUEST, SOURCE, ExtractionAttempt, FieldCandidate
from .staging import CustodyUnavailable

RESULT = EXTRACTION_RESULT


@dataclass(frozen=True)
class Lease:
    job_id: UUID
    owner: UUID
    generation: int


@dataclass(frozen=True)
class Input:
    data: bytes
    version_id: UUID
    digest: str
    fixture_id: str
    family: str
    profile: str
    producer: str = PRODUCER


def enqueue(request, **scope):
    return extraction.request_extraction(request, **scope, queued=True)


def _now():
    with connection.cursor() as cursor:
        cursor.execute("SELECT clock_timestamp()")
        return cursor.fetchone()[0]


def _policy():
    values = (settings.EXTRACTION_WORKER_LEASE_SECONDS, settings.EXTRACTION_WORKER_BACKOFF_SECONDS,
              settings.EXTRACTION_WORKER_MAX_ATTEMPTS)
    if any(type(value) is not int or not 1 <= value <= limit
           for value, limit in zip(values, (60, 30, 5))):
        raise Denied
    return values


def _jobs(worker):
    return ExtractionJob.objects.filter(organization_id=worker.organization_id)


def _quarantine(job, failure):
    job.state, job.failure, job.lease_owner, job.lease_until = "QUARANTINED", failure, None, None
    job.save(update_fields=["state", "failure", "lease_owner", "lease_until"])


def claim():
    """One short claim transaction, locking only the tenant's dispatch row."""
    with transaction.atomic(durable=True):
        organization = service.dispatch_organization()
        lease_seconds, backoff, limit = _policy()
        now = _now()
        job = ExtractionJob.objects.filter(organization_id=organization).only("state", "generation").filter(
            Q(state="READY", available_at__lte=now)
            | Q(state="LEASED", lease_until__lte=now, available_at__lte=now),
        ).order_by("available_at", "pk").select_for_update(skip_locked=True).first()
        if job is None:
            return None
        if job.generation >= limit:
            _quarantine(job, "RETRY_LIMIT")
            return None
        job.state, job.generation, job.lease_owner = "LEASED", job.generation + 1, uuid4()
        job.lease_until = _now() + timedelta(seconds=lease_seconds)
        job.available_at = job.lease_until + timedelta(seconds=backoff)
        job.save(update_fields=["state", "generation", "lease_owner", "lease_until", "available_at"])
        return Lease(job.pk, job.lease_owner, job.generation)


def _assert_fence(job, lease, now):
    if (job.state != "LEASED" or job.lease_owner != lease.owner or job.generation != lease.generation
            or job.lease_until <= now):
        raise IntentConflict("Extraction lease lost")


def _locked(lease):
    worker = service.principal()
    if (type(lease) is not Lease or type(lease.job_id) is not UUID or type(lease.owner) is not UUID
            or type(lease.generation) is not int or not 1 <= lease.generation <= 5):
        raise Denied
    candidate = _jobs(worker).select_related("attempt").filter(pk=lease.job_id).first()
    if candidate is None:
        raise Denied
    if not get_user_model().objects.select_for_update().filter(
        pk=candidate.attempt.actor_id,
    ).values_list("pk", flat=True).first():
        raise Denied
    locked_org(worker.organization_id)
    version = rights.exact_version(
        organization_id=worker.organization_id, case_id=candidate.case_id, document_id=candidate.document_id,
        version_id=candidate.version_id,
    )
    attempt = extraction._attempt(version, candidate.pk, lock=True)
    job = _jobs(worker).select_for_update(no_key=True).filter(pk=attempt.pk, **{
        "case_id": version.case_id, "document_id": version.document_id, "version_id": version.pk,
    }).first()
    if job is None:
        raise Denied
    return worker, job, version, attempt


def _input_fields(job, version):
    return (version.case_id, version.document_id, version.pk,
            *unpack("!8I", bytes.fromhex(version.digest)), *unpack("!8I", bytes.fromhex(job.session_ref)))


def _qualify(worker, job, version, attempt):
    current = service.principal()
    if current.pk != worker.pk:
        raise Denied
    now = _now()
    member = Membership.objects.filter(
        pk=attempt.membership_id, user_id=attempt.actor_id, organization_id=job.organization_id,
        status=MembershipStatus.ACTIVE, role__in=rights.ROLES,
    ).first()
    if member is None or not SessionGrant.objects.filter(
        pk=job.session_ref, user_id=attempt.actor_id, user__is_active=True,
        binding__isnull=False, issued_at__lte=now,
        user__accountsecurity__locked=False, revoked_at__isnull=True, expires_at__gt=now,
    ).exists() or job.case_id not in case_authority.read_grants(member, now, case_id=job.case_id):
        raise Denied
    origin = _origin(job, attempt)
    if origin is None or origin.payload_digest != canonical_digest(1, _input_fields(job, version)):
        raise Denied
    initial = tuple(rights.qualified(member, version, action, now).pk for action in (REQUEST, SOURCE))
    if initial != (attempt.request_grant_id, attempt.source_grant_id):
        raise Denied
    human = tuple(rights.qualified(member, version, action, now, attempt_id=attempt.pk) for action in PROCESSING_ACTIONS)
    return origin, human, service.qualified(worker, job, version, now)


def _origin(job, attempt):
    return CommittedIntent.objects.filter(
        actor_id=attempt.actor_id, audit__actor_id=attempt.actor_id, audit__membership_id=attempt.membership_id,
        audit__organization_id=job.organization_id, audit__resource_id=attempt.pk,
        audit__operation=extraction.QUEUED_REQUEST, audit__purpose=PURPOSE.lower(), effect_id=attempt.pk,
    ).first()


def _read_input(version, attempt):
    if not storage_lifecycle.is_managed(version.intent):
        raise Denied
    data = storage_lifecycle.read_committed(version)
    return Input(data, version.pk, version.digest, version.fixture_id, version.document.family, attempt.profile)


def read_input(lease):
    """Hand off verified bounded bytes and release locks before local execution."""
    with transaction.atomic(durable=True):
        worker, job, version, attempt = _locked(lease)
        _assert_fence(job, lease, _now())
        if attempt.state != "REQUESTED" or attempt.revision != 1:
            raise IntentConflict("Stale extraction job")
        grants = _qualify(worker, job, version, attempt)
        data = _read_input(version, attempt)
        if _qualify(worker, job, version, attempt) != grants:
            raise Denied
        _assert_fence(job, lease, _now())
        return data


def _verify_completed(worker, job, attempt):
    receipt = job.receipt
    origin = _origin(job, attempt)
    if (attempt.state != "COMPLETED" or attempt.revision != 2 or receipt is None
            or receipt.actor_id != worker.audit_actor_id or receipt.effect_id != attempt.pk
            or receipt.audit.operation != RESULT or receipt.audit.resource_id != attempt.pk
            or receipt.audit.organization_id != job.organization_id
            or receipt.audit.actor_id != worker.audit_actor_id
            or receipt.audit.membership_id is not None or receipt.audit.membership_revision is not None
            or origin is None or not ExtractionExecutionEvidence.objects.filter(
                pk=receipt.audit_id, origin_receipt=origin, generation=job.generation,
            ).exists()
            or (receipt.audit.resource_revision, receipt.audit.after_revision) != (1, 2)):
        raise Unavailable("Inconsistent extraction terminal evidence")
    fields = {row.field_key: row for row in FieldCandidate.objects.filter(attempt=attempt)}
    if set(fields) != set(mock_extractor.FIELD_KEYS):
        raise Unavailable("Inconsistent extraction terminal evidence")
    candidates = tuple(mock_extractor.Candidate(
        row.field_key, row.value_state, row.raw_value, row.normalized_value, row.uom, row.value_reason,
        row.evidence_status, row.evidence_reason,
    ) for row in (fields[key] for key in mock_extractor.FIELD_KEYS))
    _, digest = extraction.result_payload(candidates)
    intent = _result_intent(worker, job, attempt, origin, digest)
    if (digest, receipt.payload_digest, receipt.key_digest) != (
        attempt.result_digest, intent.payload_digest, intent.key_digest,
    ):
        raise Unavailable("Inconsistent extraction terminal evidence")


def _result_intent(worker, job, attempt, origin, result_digest):
    return Intent.bind_extraction_result(
        key=str(job.pk), actor_id=worker.audit_actor_id, origin_receipt_id=origin.pk, generation=job.generation,
        organization_id=job.organization_id, purpose=PURPOSE.lower(),
        resource_id=attempt.pk, resource_revision=1, schema_version=1,
        fields=(attempt.version_id, job.generation, *unpack("!8I", bytes.fromhex(attempt.digest)),
                *unpack("!8I", bytes.fromhex(result_digest))),
    )


def reconcile(job_id):
    """Inspect durable state after an uncertain outcome. Never runs the producer."""
    with transaction.atomic(durable=True):
        worker = service.principal()
        job = _jobs(worker).select_related("attempt", "receipt__audit").filter(
            pk=job_id,
        ).select_for_update(of=("self",), no_key=True).first()
        if job is None:
            raise Denied
        if job.state == "COMPLETED":
            _verify_completed(worker, job, job.attempt)
        elif job.attempt.state != "REQUESTED" or job.receipt_id is not None:
            raise Unavailable("Inconsistent extraction terminal evidence")
        return job.state


def accept(lease, source, candidates):
    """Accept the trusted local producer envelope once under a current fence."""
    with transaction.atomic(durable=True):
        worker, job, version, attempt = _locked(lease)
        if (job.lease_owner, job.generation) != (lease.owner, lease.generation):
            raise IntentConflict("Extraction lease lost")
        if job.state != "COMPLETED":
            _assert_fence(job, lease, _now())
        grants = _qualify(worker, job, version, attempt)
        if type(source) is not Input or source != _read_input(version, attempt):
            raise IntentConflict("Extraction input changed")
        mock_extractor.validate_result(candidates, version.document.family)
        payload, digest = extraction.result_payload(candidates)
        origin, human, service_grants = grants
        intent = _result_intent(worker, job, attempt, origin, digest)
        prior = locked_receipt(intent)
        if job.state == "COMPLETED":
            _verify_completed(worker, job, attempt)
            if prior is None or prior.pk != job.receipt_id or digest != attempt.result_digest:
                raise IntentConflict("Conflicting extraction result")
            return
        if prior is not None or attempt.state != "REQUESTED" or attempt.revision != 1:
            raise Unavailable("Inconsistent extraction terminal evidence")
        # This producer is a source copy. Compare the bounded fields against
        # the same verified input without running a producer under the locks.
        fields = json.loads(source.data)["fields"]
        if any(
            candidate.value_reason or fields[candidate.field_key] != {
                "state": candidate.value_state, "raw_value": candidate.raw_value,
                "normalized_value": candidate.normalized_value, "uom": candidate.uom,
            }
            for candidate in candidates
        ):
            raise mock_extractor.InvalidResult
        if _qualify(worker, job, version, attempt) != grants:
            raise Denied
        _assert_fence(job, lease, _now())
        extraction.persist_result(version, attempt, payload, digest, "VERIFIED", "", human[-1])
        receipt = record_applied(intent, AppliedDecision(
            uuid4(), None, service_grants[-1].revision, 2, attempt.pk,
        ))
        changed = _jobs(worker).filter(pk=job.pk, state="LEASED", generation=lease.generation,
                                       lease_owner=lease.owner, lease_until__gt=_now()).update(
            state="COMPLETED", receipt=receipt,
        )
        if changed != 1:
            raise IntentConflict("Extraction lease lost")


def _fail(lease, reason):
    with transaction.atomic(durable=True):
        worker = service.principal()
        job = _jobs(worker).select_for_update(no_key=True).get(pk=lease.job_id)
        _assert_fence(job, lease, _now())
        _quarantine(job, reason)


def execute(lease):
    """Execute the local producer without locks; DB uncertainty leaves recovery to reconciliation."""
    try:
        source = read_input(lease)
        candidates = mock_extractor.extract(
            source.data, fixture_id=source.fixture_id, family=source.family, profile=source.profile,
        )
        accept(lease, source, candidates)
    except Denied:
        _fail(lease, "AUTHORITY_UNAVAILABLE")
    except CustodyUnavailable:
        _fail(lease, "SOURCE_UNAVAILABLE")
    except mock_extractor.InvalidResult:
        _fail(lease, "INVALID_RESULT")
