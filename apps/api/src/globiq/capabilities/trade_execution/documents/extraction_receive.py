"""Internal receiving function for a validated COMPLETED extraction_result/1 (WP-M5-03 S3c-1).

The contract is PROPOSED and NOT FROZEN until the AI owner agrees in writing. This module grants no authority. It has no
transport, no HTTP route and no request message: the producer identity is a separate argument that the future channel
adapter must supply from its authenticated channel, never from the message body.

Interim rule until S3c-2: only a COMPLETED result is storable. Every FAILED message, PARTIAL_RESULT included, is rejected
whole. Nothing is written for it: the attempt stays REQUESTED, the job stays LEASED, and no audit record, receipt or
candidate exists. Storing a FAILED outcome needs a migration that replaces the 0011 evidence trigger, which is not
authorized, so there is deliberately no FAILED path here.

It lives beside extraction_jobs.py and reuses its lock, fence, authority and receipt helpers, so the lock order is
user, then organization, then resource, exactly as accept(). It writes the same rows, in the same order and through the
same accept_worker_extraction_result audit operation, as accept(), so reconcile() verifies its terminal evidence with no
change.
"""

import json
from uuid import uuid4

from django.db import transaction

from ....platform.audit.intents import IntentConflict
from ....platform.audit.services import AppliedDecision, Unavailable, locked_receipt, record_applied
from ....platform.authorization import extraction_worker_authority as service
from ....platform.identity.membership.services import Denied
from . import extraction, extraction_jobs as jobs, extraction_result, mock_extractor
from .extraction_models import PRODUCER


def receive(lease, result, *, producer):
    """Store one validated COMPLETED result under a current lease, once. A replay has no second effect.

    `producer` comes from the caller's authenticated channel. It is checked against the code-constant allow-list and
    against the producer the signed worker grants name.
    """
    if type(result) is not extraction_result.ValidatedResult or result.processing_status != "COMPLETED":
        raise extraction_result.InvalidResult("Only a validated COMPLETED result is storable until S3c-2")
    with transaction.atomic(durable=True):
        worker, job, version, attempt = jobs._locked(lease)
        if (job.lease_owner, job.generation) != (lease.owner, lease.generation):
            raise IntentConflict("Extraction lease lost")
        if job.state != "COMPLETED":
            jobs._assert_fence(job, lease, jobs._now())
        grants = jobs._qualify(worker, job, version, attempt)
        synthetic = service.enabled() is True
        pipeline = extraction_result.pipeline_for(producer, synthetic=synthetic)
        if producer != PRODUCER or pipeline is None or pipeline != attempt.pipeline:
            raise Denied
        expected = extraction_result.Expected(
            str(attempt.pk), str(version.pk), version.digest, str(version.document.family), attempt.profile,
            attempt.pipeline,
        )
        candidates = extraction_result.recheck(expected, result, synthetic=synthetic).candidates
        source = jobs._read_input(version, attempt)
        mock_extractor.validate_result(candidates, version.document.family)
        payload, digest = extraction.result_payload(candidates)
        origin, human, service_grants = grants
        intent = jobs._result_intent(worker, job, attempt, origin, digest)
        prior = locked_receipt(intent)
        if job.state == "COMPLETED":
            jobs._verify_completed(worker, job, attempt)
            if prior is None or prior.pk != job.receipt_id or digest != attempt.result_digest:
                raise IntentConflict("Conflicting extraction result")
            return
        if prior is not None or attempt.state != "REQUESTED" or attempt.revision != 1:
            raise Unavailable("Inconsistent extraction terminal evidence")
        # While only the mock producer is allow-listed, its output is a copy of the verified source. Compare every
        # field with the same bytes the custody read just returned. Drop this only when a non-mock producer is listed.
        fields = json.loads(source.data)["fields"]
        if any(
            candidate.value_reason or fields[candidate.field_key] != {
                "state": candidate.value_state, "raw_value": candidate.raw_value,
                "normalized_value": candidate.normalized_value, "uom": candidate.uom,
            }
            for candidate in candidates
        ):
            raise mock_extractor.InvalidResult
        if jobs._qualify(worker, job, version, attempt) != grants:
            raise Denied
        jobs._assert_fence(job, lease, jobs._now())
        extraction.persist_result(version, attempt, payload, digest, "VERIFIED", "", human[-1])
        receipt = record_applied(intent, AppliedDecision(
            uuid4(), None, service_grants[-1].revision, 2, attempt.pk,
        ))
        changed = jobs._jobs(worker).filter(
            pk=job.pk, state="LEASED", generation=lease.generation, lease_owner=lease.owner,
            lease_until__gt=jobs._now(),
        ).update(state="COMPLETED", receipt=receipt)
        if changed != 1:
            raise IntentConflict("Extraction lease lost")
