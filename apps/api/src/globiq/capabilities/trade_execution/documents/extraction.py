"""Own the internal request, local producer execution and guarded read boundaries."""

from contextlib import contextmanager
from dataclasses import asdict
import hashlib
import json
from struct import unpack
from uuid import UUID, uuid4

from django.db import DatabaseError, connection, transaction
from django.http import HttpRequest
from django.utils import timezone

from ....platform.audit.intents import Intent, IntentConflict, positive_revision
from ....platform.audit.models import AuditDecisionRecord
from ....platform.audit.evidence import Right, record_receipt
from ....platform.audit.services import AppliedDecision, Unavailable, locked_create_receipt, locked_receipt, record_applied
from ....platform.authorization import case_authority, extraction_authority as rights
from ....platform.authorization.enforcement import LINKED_CHANGE, READ, InternalOperation
from ....platform.identity.membership.services import Denied, actor_now
from ....platform.identity.services import session_digest
from ..cases.services import UnresolvedIntent, locked_member
from . import mock_extractor, storage_lifecycle
from .extraction_job_models import ExtractionJob
from .extraction_models import (
    CANDIDATES, PURPOSE, REQUEST, SOURCE, STATUS, STORE, SUBMIT, ExtractionAttempt, FieldCandidate,
)
from .staging import CustodyUnavailable, extraction_enabled, read_extraction_source


@contextmanager
def _scope(request, case_id, document_id, version_id, action, paths=()):
    if (not extraction_enabled() or not isinstance(request, HttpRequest)
            or any(type(ref) is not UUID for ref in (case_id, document_id, version_id))):
        raise Denied
    if connection.vendor != "postgresql" or connection.in_atomic_block or not connection.get_autocommit():
        raise Unavailable("Top-level PostgreSQL transaction required")
    try:
        with transaction.atomic(durable=True):
            with connection.cursor() as cursor:
                cursor.execute("SHOW transaction_isolation")
                if cursor.fetchone()[0] != "read committed":
                    raise Unavailable("Read committed extraction transaction required")
            member = locked_member(request, rights.ROLES, action, paths)
            version = rights.exact_version(organization_id=member.organization_id, case_id=case_id,
                                           document_id=document_id, version_id=version_id)
            yield member, version
    except DatabaseError:
        raise Unavailable("Extraction transaction could not be verified") from None


def _current_case(request, member, version):
    actor_now(request, member.user_id)
    now = timezone.now()
    if version.case_id not in case_authority.read_grants(member, now, case_id=version.case_id):
        raise Denied
    return now


def _request_grants(request, member, version):
    now = _current_case(request, member, version)
    return tuple(rights.qualified(member, version, action, now) for action in (REQUEST, SOURCE))


def _processing_grants(request, member, version, attempt):
    request_grant, source_grant = _request_grants(request, member, version)
    if (request_grant.pk, source_grant.pk) != (attempt.request_grant_id, attempt.source_grant_id):
        raise Denied
    now = timezone.now()
    return tuple(rights.qualified(member, version, action, now, attempt_id=attempt.pk)
                 for action in (SOURCE, STORE, SUBMIT))


QUEUED_REQUEST = "request_queued_extraction"


def _intent(member, version, *, key, operation, resource_id, revision, extra=()):
    # BE-M12's canonical intent identifiers use lowercase ASCII. Signed grants
    # retain the exact Stage 6 purpose DOCUMENT_EXTRACTION.
    return Intent.bind(
        key=key, actor_id=member.user_id, membership_id=member.pk, organization_id=member.organization_id,
        operation=operation, purpose=PURPOSE.lower(), resource_id=resource_id, resource_revision=revision,
        schema_version=1, fields=(version.case_id, version.document_id, version.pk,
                                  *unpack("!8I", bytes.fromhex(version.digest)), *extra),
    )


def _attempt(version, attempt_id, *, member=None, lock=False):
    if type(attempt_id) is not UUID:
        raise Denied
    attempts = ExtractionAttempt.objects.filter(pk=attempt_id, **rights.version_scope(version))
    if member is not None:
        attempts = attempts.filter(membership_id=member.pk, actor_id=member.user_id)
    if lock:
        attempts = attempts.select_for_update(no_key=True)
    attempt = attempts.first()
    if attempt is None:
        raise Denied
    if (attempt.digest, attempt.profile, attempt.pipeline) != (
        version.digest, mock_extractor.PROFILES[version.document.family], mock_extractor.PIPELINE,
    ):
        raise Unavailable("Inconsistent extraction attempt")
    return attempt


def _status(attempt):
    return {"attempt_id": str(attempt.pk), "state": attempt.state, "revision": attempt.revision,
            "failure_code": attempt.failure_code or None}


def request_extraction(request, *, case_id, document_id, version_id, key, reconcile_only=False, queued=False):
    """Create an internal attempt. Its status is disclosed only with separate rights."""
    with _scope(request, case_id, document_id, version_id, "extraction.request", LINKED_CHANGE) as (member, version):
        request_grant, source_grant = _request_grants(request, member, version)
        reference = session_digest(request) if queued else None
        if queued:
            from ....platform.authorization.extraction_worker_authority import enabled

            if (not enabled() or not reference or not storage_lifecycle.enabled()
                    or not storage_lifecycle.is_managed(version.intent)):
                raise Denied
        prior = locked_create_receipt(member.user_id, key)
        if prior is None and reconcile_only:
            raise UnresolvedIntent("UNKNOWN")
        attempt_id = prior.effect_id if prior is not None else uuid4()
        intent = _intent(member, version, key=key, operation=QUEUED_REQUEST if queued else "request_extraction",
                         resource_id=attempt_id, revision=1,
                         extra=unpack("!8I", bytes.fromhex(reference)) if queued else ())
        receipt = locked_receipt(intent)
        if _request_grants(request, member, version) != (request_grant, source_grant):
            raise Denied
        if receipt is None:
            attempt = ExtractionAttempt.objects.create(
                **rights.version_scope(version), id=attempt_id, actor_id=member.user_id, membership_id=member.pk,
                digest=version.digest, profile=mock_extractor.PROFILES[version.document.family],
                pipeline=mock_extractor.PIPELINE, request_grant=request_grant, source_grant=source_grant,
            )
            if queued:
                ExtractionJob.objects.create(attempt=attempt, session_ref=reference, **rights.version_scope(version))
            applied = record_applied(
                intent, AppliedDecision(uuid4(), member.revision, request_grant.revision, 1, attempt.pk))
            record_receipt(request, "extraction.request", "O16", applied, Right.signed(request_grant))
        else:
            attempt = _attempt(version, receipt.effect_id, member=member)
            if queued and not ExtractionJob.objects.filter(pk=attempt.pk, **rights.version_scope(version)).exists():
                raise Unavailable("Queued extraction evidence is inconsistent")
        # Denied disclosure does not undo an otherwise authorized request.
        try:
            rights.qualified(member, version, STATUS, _current_case(request, member, version))
        except Denied:
            return None
        return _status(attempt)


def _produce(version, attempt, recheck):
    """Run only the fixed local producer over exact, already authorized bytes."""
    try:
        if storage_lifecycle.is_managed(version.intent):
            data = storage_lifecycle.read_committed(version)
        else:
            _, data = read_extraction_source(version.fixture_id, version.document.family)
    except CustodyUnavailable:
        return (), "UNAVAILABLE", "SOURCE_UNAVAILABLE"
    recheck()
    try:
        candidates = mock_extractor.extract(
            data, fixture_id=version.fixture_id, family=version.document.family, profile=attempt.profile,
        )
        mock_extractor.validate_result(candidates, version.document.family)
    except mock_extractor.InvalidResult:
        return (), "VERIFIED", "INVALID_RESULT"
    return candidates, "VERIFIED", ""


def process(request, *, case_id, document_id, version_id, attempt_id, expected_revision, key, reconcile_only=False):
    """Execute and accept only the fixed in-process producer. No result ingress."""
    if not positive_revision(expected_revision):
        raise Denied
    with _scope(request, case_id, document_id, version_id,
                InternalOperation.EXTRACTION_PROCESS) as (member, version):
        attempt = _attempt(version, attempt_id, member=member, lock=True)
        if AuditDecisionRecord.objects.filter(
            actor_id=member.user_id, organization_id=member.organization_id,
            resource_id=attempt.pk, operation=QUEUED_REQUEST,
        ).exists():
            raise Denied
        grants = _processing_grants(request, member, version, attempt)
        intent = _intent(member, version, key=key, operation="accept_local_extraction_result",
                         resource_id=attempt.pk, revision=expected_revision)
        receipt = locked_receipt(intent)

        def recheck():
            if _processing_grants(request, member, version, attempt) != grants:
                raise Denied

        recheck()
        if receipt is not None:
            if (receipt.effect_id != attempt.pk or attempt.state == "REQUESTED"
                    or attempt.revision != expected_revision + 1):
                raise Unavailable("Inconsistent extraction receipt")
            return
        if reconcile_only:
            raise UnresolvedIntent("UNKNOWN")
        if attempt.state != "REQUESTED" or attempt.revision != expected_revision:
            raise IntentConflict("Stale extraction attempt")
        candidates, source_state, failure = _produce(version, attempt, recheck)
        payload, digest = result_payload(candidates)
        recheck()
        producer_grant = grants[-1]
        persist_result(version, attempt, payload, digest, source_state, failure, producer_grant)
        record_applied(intent, AppliedDecision(
            uuid4(), member.revision, producer_grant.revision, expected_revision + 1, attempt.pk,
        ))


def result_payload(candidates):
    payload = [asdict(candidate) for candidate in candidates]
    digest = hashlib.sha256(json.dumps(payload, separators=(",", ":")).encode()).hexdigest() if payload else ""
    return payload, digest


def persist_result(version, attempt, payload, digest, source_state, failure, producer_grant):
    """Storage within the authorization owner's already locked transaction."""
    if payload:
        FieldCandidate.objects.bulk_create([
            FieldCandidate(**rights.version_scope(version), attempt=attempt, **fields) for fields in payload
        ])
    changed = ExtractionAttempt.objects.filter(pk=attempt.pk, state="REQUESTED", revision=attempt.revision).update(
        state="FAILED" if failure else "COMPLETED", source_state=source_state, result_digest=digest,
        failure_code=failure, result_grant=producer_grant, revision=attempt.revision + 1,
    )
    if changed != 1:
        raise IntentConflict("Stale extraction attempt")


def attempt_status(request, *, case_id, document_id, version_id, attempt_id):
    with _scope(request, case_id, document_id, version_id, "extraction.status.read", READ) as (member, version):
        rights.qualified(member, version, STATUS, _current_case(request, member, version))
        attempt = _attempt(version, attempt_id)
        rights.qualified(member, version, STATUS, _current_case(request, member, version))
        return _status(attempt)


def field_candidates(request, *, case_id, document_id, version_id, attempt_id):
    with _scope(request, case_id, document_id, version_id, "extraction.candidate.read", READ) as (member, version):
        grant = rights.qualified(member, version, CANDIDATES, _current_case(request, member, version))
        attempt = _attempt(version, attempt_id)
        fields = list(FieldCandidate.objects.filter(
            **rights.version_scope(version), attempt=attempt, field_key__in=grant.fields, attempt__state="COMPLETED",
        ).order_by("field_key").values(
            "field_key", "value_state", "normalized_value", "uom", "evidence_status", "evidence_reason",
        ))
        if rights.qualified(member, version, CANDIDATES, _current_case(request, member, version)) != grant:
            raise Denied
        return fields
