"""Exact-version O20/O21. The caller never supplies authorization facts."""

from contextlib import contextmanager
from dataclasses import dataclass
from uuid import UUID, uuid4

from django.db import DatabaseError, connection, transaction
from django.http import HttpRequest
from django.utils import timezone

from ....platform.audit.intents import Intent, IntentConflict, positive_revision
from ....platform.audit.evidence import Right, record_receipt
from ....platform.audit.services import AppliedDecision, Unavailable, locked_receipt, record_applied
from ....platform.authorization import extraction_authority, review_authority as authority
from ....platform.decision_qualification import services as reliance
from ....platform.authorization.enforcement import LINKED_CHANGE, InternalOperation, OwnerOperation
from ....platform.identity.membership.models import Membership, Role
from ....platform.identity.membership.services import Denied, locked_org, users_locked
from ....platform.identity.models import AccountSecurity
from ....platform.identity.services import Actor, independent_people, resolve
from ..cases.services import UnresolvedIntent
from .extraction_models import FieldCandidate
from .models import DocumentVersion
from .provenance import _history
from .provenance_models import ProvenanceClaim
from .review_models import CorrectionProposal, ReviewEvent
from .staging import FIXTURES


@dataclass(frozen=True)
class Target:
    case_id: UUID
    document_id: UUID
    version_id: UUID
    attempt_id: UUID
    candidate_id: int


def _bound(binding, organization_id):
    if not (type(binding.person_id) is UUID and type(binding.evidence_ref) is UUID
            and positive_revision(binding.identity_revision)):
        raise Denied
    state = AccountSecurity.objects.filter(user_id=binding.actor_id).first()
    if (state is None or state.person_id != binding.person_id
            or state.evidence != AccountSecurity.Evidence.QUALIFIED
            or not Membership.objects.filter(
                pk=binding.membership_id, user_id=binding.actor_id, organization_id=organization_id,
                revision=binding.membership_revision,
            ).exists()):
        raise Denied
    return Actor(binding.actor_id, state.person_id, state.evidence)


@dataclass(frozen=True)
class _Context:
    member: Membership
    candidate: FieldCandidate
    scope: dict
    facts: authority.Facts
    right: authority.Right
    hold_revision: int


# The approved names of O20 and O21. The reviewer read has none and keeps its owner guards only.
REGISTERED = {authority.PROPOSE: ("correction.propose", LINKED_CHANGE),
              authority.CONFIRM: ("review.field.decide", LINKED_CHANGE),
              authority.READ: (InternalOperation.FIELD_REVIEW_READ, ())}
OWNER_OPERATIONS = {authority.PROPOSE: "O20", authority.CONFIRM: "O21"}


def acting_reviewer(owner_operation, actor_id):
    """The current membership of the original actor. Repeat it after every wait."""
    member = owner_operation.member((Role.REVIEWER,))
    if member.user_id != actor_id:
        raise Denied
    return member


@contextmanager
def _qualified(request, target, expected, attempt_revision, operation):
    if (not isinstance(request, HttpRequest) or type(target) is not Target or type(expected) is not reliance.Revisions
            or any(type(v) is not UUID for v in (target.case_id, target.document_id, target.version_id, target.attempt_id))
            or not all(map(positive_revision, (target.candidate_id, attempt_revision, expected.version,
                                               expected.provenance, expected.dependency, expected.policy)))):
        raise Denied
    if connection.vendor != "postgresql" or connection.in_atomic_block or not connection.get_autocommit():
        raise Unavailable("Top-level PostgreSQL transaction required")
    try:
        with transaction.atomic(durable=True):
            session = resolve(request)
            if session is None:
                raise Denied
            actor_id = session[1].user_id
            acting = OwnerOperation(request, *REGISTERED[operation])
            member = acting_reviewer(acting, actor_id)
            key = (member.organization_id, target.case_id, target.document_id, target.version_id)
            preview = authority.qualified_facts(key, actor_id)
            if type(preview) is not authority.Facts:
                raise Denied
            locked = users_locked(actor_id, *(m.actor_id for m in preview.makers))
            locked_org(key[0])
            # O35 uses the existing membership and exact-version locks and
            # holds them through the caller's effect, audit and receipt.
            hold = reliance.evaluate(
                request, case_id=target.case_id, document_id=target.document_id,
                version_id=target.version_id, expected=expected,
            )
            if hold.outcome is not reliance.Outcome.VERIFIED_NO_HOLD or not positive_revision(hold.revision):
                raise Denied
            now = timezone.now()
            current = resolve(request)
            member = acting_reviewer(acting, actor_id)
            facts = authority.qualified_facts(key, actor_id)
            if (current is None or current[1].user_id != actor_id or type(facts) is not authority.Facts
                    or facts.scope != key or facts.issuer != authority.ISSUER or facts.complete is not True
                    or not facts.makers or not facts.maker_validity.current(now)
                    or type(facts.maker_decision_ref) is not UUID):
                raise Denied
            version = extraction_authority.exact_version(
                organization_id=key[0], case_id=key[1], document_id=key[2], version_id=key[3],
            )
            fixture = FIXTURES["IV-01"]
            if (version.fixture_id != "IV-01" or version.digest != fixture.digest or version.number != expected.version
                    or DocumentVersion.objects.filter(organization_id=key[0], case_id=key[1],
                                                       document_id=key[2], number__gt=version.number).exists()):
                raise Denied
            scope = extraction_authority.version_scope(version)
            # Every recorded possible in-platform maker must be covered by the
            # qualified set. Observations and pending claims confer no authority.
            history = _history(version)
            recorded = {(history.observed_actor_id, history.observed_membership_id)}
            recorded.update(ProvenanceClaim.objects.filter(**scope).values_list(
                "preparer_actor_id", "preparer_membership_id",
            ))
            if (facts.maker_history_revision != history.claim_revision
                    or {(m.actor_id, m.membership_id) for m in facts.makers} != recorded
                    or len(facts.makers) != len(recorded)):
                raise Denied
            for maker in facts.makers:
                if maker.actor_id not in locked or not independent_people(current[1], _bound(maker, key[0])):
                    raise Denied
            right = _right(facts, member, current[1], operation, now)
            candidate = FieldCandidate.objects.select_related("attempt").filter(
                **scope, pk=target.candidate_id, attempt_id=target.attempt_id, attempt__state="COMPLETED",
                attempt__revision=attempt_revision, attempt__digest=version.digest, field_key="quantity",
            ).first()
            ev = facts.evidence
            if (candidate is None or candidate.value_state != "PRESENT" or candidate.evidence_status != "UNAVAILABLE"
                    or type(ev) is not authority.Evidence or type(ev.ref) is not UUID
                    or ev.digest != authority.FIELD_EVIDENCE_DIGEST
                    or len(candidate.attempt.result_digest) != 64
                    or any(c not in "0123456789abcdef" for c in candidate.attempt.result_digest)
                    or (ev.source_digest, ev.attempt_id, ev.result_digest, ev.candidate_id, ev.field,
                        ev.original_quantity, ev.unit, ev.reviewer_person_id) != (
                        version.digest, candidate.attempt_id, candidate.attempt.result_digest, candidate.pk, "quantity",
                        candidate.normalized_value, candidate.uom, current[1].person_id)
                    or type(ev.original_quantity) is not int or ev.original_quantity != 100
                    or type(ev.corrected_quantity) is not int or ev.corrected_quantity != 101 or ev.unit != "carton"):
                raise Denied
            yield _Context(member, candidate, scope, facts, right, hold.revision)
    except DatabaseError:
        raise Unavailable("Review transaction could not be verified") from None


def _right(facts, member, actor, operation, now):
    grants = [r for r in facts.grants if r.operation == operation]
    if len(grants) != 1:
        raise Denied
    right = grants[0]
    binding = right.actor
    if ((binding.actor_id, binding.membership_id, binding.membership_revision, right.purpose, right.field)
            != (member.user_id, member.pk, member.revision, authority.PURPOSE, "quantity")
            or _bound(binding, member.organization_id) != actor or not right.validity.current(now)):
        raise Denied
    return right


def _project(request, ctx, record):
    now = timezone.now()
    current = resolve(request)
    if current is None or authority.qualified_facts(ctx.facts.scope, ctx.member.user_id) != ctx.facts:
        raise Denied
    if not ctx.facts.maker_validity.current(now):
        raise Denied
    _right(ctx.facts, ctx.member, current[1], authority.READ, now)
    return {
        "reference": str(record.pk),
        "revision": record.revision,
        "disposition": "CONFIRMED" if isinstance(record, ReviewEvent) else "PROPOSED",
    }


def _series(ctx, model):
    return model.objects.filter(**ctx.scope)


def _head(ctx):
    return max(
        (_series(ctx, model).order_by("-revision").values_list("revision", flat=True).first() or 1)
        for model in (CorrectionProposal, ReviewEvent)
    )


def _matches(ctx, record):
    ev = ctx.facts.evidence
    return (record.candidate_id, record.attempt_id, record.source_digest, record.evidence_ref,
            record.evidence_digest, record.quantity) == (
        ev.candidate_id, ev.attempt_id, ev.source_digest, ev.ref, ev.digest, ev.corrected_quantity,
    )


def _digest_parts(digest):
    data = bytes.fromhex(digest)
    return UUID(bytes=data[:16]), UUID(bytes=data[16:])


def _command(request, target, *, expected, attempt_revision, review_revision, hold_revision, evidence_ref,
             quantity, key, operation, proposal_id=None, reconcile_only=False):
    if (not all(map(positive_revision, (review_revision, hold_revision, quantity)))
            or type(evidence_ref) is not UUID or (proposal_id is not None and type(proposal_id) is not UUID)
            or type(reconcile_only) is not bool):
        raise Denied
    model = CorrectionProposal if operation == authority.PROPOSE else ReviewEvent
    with _qualified(request, target, expected, attempt_revision, operation) as ctx:
        ev = ctx.facts.evidence
        intent = Intent.bind(
            key=key, actor_id=ctx.member.user_id, membership_id=ctx.member.pk,
            organization_id=ctx.member.organization_id, operation=operation, purpose=authority.PURPOSE,
            resource_id=target.version_id, resource_revision=review_revision, schema_version=1,
            fields=(target.case_id, target.document_id, target.attempt_id, target.candidate_id,
                    expected.version, attempt_revision, expected.provenance, expected.dependency, expected.policy,
                    hold_revision, evidence_ref, quantity, proposal_id,
                    *_digest_parts(ev.source_digest), *_digest_parts(ev.result_digest), *_digest_parts(ev.digest)),
        )
        receipt = locked_receipt(intent)
        if ctx.hold_revision != hold_revision or (evidence_ref, quantity) != (ev.ref, ev.corrected_quantity):
            raise Denied
        series = _series(ctx, model)
        if receipt is not None:
            row = series.filter(pk=receipt.effect_id, revision=review_revision + 1,
                                membership_id=ctx.member.pk, actor_id=ctx.member.user_id).first()
            if row is None or not _matches(ctx, row):
                raise Unavailable("Committed review evidence is inconsistent")
        else:
            if reconcile_only:
                raise UnresolvedIntent
            if _head(ctx) != review_revision or not positive_revision(review_revision + 1):
                raise IntentConflict("Stale review revision")
            extra = {}
            if model is ReviewEvent:
                proposal = _series(ctx, CorrectionProposal).filter(pk=proposal_id, revision=review_revision).first()
                if (proposal is None or not _matches(ctx, proposal)
                        or proposal.provenance_revision != expected.provenance
                        or proposal.maker_decision_ref != ctx.facts.maker_decision_ref
                        or proposal.maker_revision != ctx.facts.maker_validity.revision):
                    raise Denied
                extra["proposal"] = proposal
            decision = reliance.evaluate(
                request, case_id=target.case_id, document_id=target.document_id, version_id=target.version_id,
                expected=expected,
            )
            now = timezone.now()
            if (decision.outcome is not reliance.Outcome.VERIFIED_NO_HOLD or decision.revision != hold_revision
                    or authority.qualified_facts(ctx.facts.scope, ctx.member.user_id) != ctx.facts
                    or not ctx.facts.maker_validity.current(now) or not ctx.right.validity.current(now)):
                raise Denied
            row = model.objects.create(
                **ctx.scope, **extra, candidate_id=ev.candidate_id, attempt_id=ev.attempt_id,
                source_digest=ev.source_digest, evidence_ref=ev.ref, evidence_digest=ev.digest,
                actor_id=ctx.member.user_id, membership_id=ctx.member.pk,
                maker_decision_ref=ctx.facts.maker_decision_ref, maker_revision=ctx.facts.maker_validity.revision,
                provenance_revision=expected.provenance, rights_revision=ctx.right.validity.revision,
                hold_revision=hold_revision, revision=review_revision + 1, quantity=quantity, recorded_at=now,
            )
            applied = record_applied(intent, AppliedDecision(
                uuid4(), ctx.member.revision, authority.POLICY, row.revision, row.pk,
            ))
            right = ctx.right
            record_receipt(
                request, REGISTERED[operation][0], OWNER_OPERATIONS[operation], applied,
                Right.fact("review_authority", f"{right.actor.person_id}:{operation}:{right.field}", right.validity),
            )
        try:
            projection = _project(request, ctx, row)
        except Denied:
            projection = None
    return projection


def propose(request, target, **intent):
    return _command(request, target, operation=authority.PROPOSE, **intent)


def confirm(request, target, *, proposal_id, **intent):
    if type(proposal_id) is not UUID:
        raise Denied
    return _command(request, target, operation=authority.CONFIRM, proposal_id=proposal_id, **intent)


def read(request, target, *, expected, attempt_revision, reference):
    if type(reference) is not UUID:
        raise Denied
    with _qualified(request, target, expected, attempt_revision, authority.READ) as ctx:
        for model in (ReviewEvent, CorrectionProposal):
            row = _series(ctx, model).filter(pk=reference, candidate_id=target.candidate_id).first()
            if row is not None and _matches(ctx, row):
                return _project(request, ctx, row)
        raise Denied
