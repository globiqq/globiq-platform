"""Internal BE-M06 mapped-line confirmation for two pinned synthetic endpoints."""

from dataclasses import dataclass
from uuid import UUID, uuid4

from django.db import DatabaseError, connection, transaction
from django.http import HttpRequest
from django.utils import timezone

from ....platform.audit.intents import Intent, IntentConflict, positive_revision
from ....platform.audit.services import AppliedDecision, Unavailable, locked_receipt, record_applied
from ....platform.authorization import extraction_authority, scope_review_authority as authority
from ....platform.decision_qualification import services as reliance
from ....platform.identity.membership.models import Membership, Role
from ....platform.identity.membership.services import Denied, locked_org, users_locked
from ....platform.identity.services import independent_people, resolve
from ..cases.services import UnresolvedIntent
from .extraction_models import ExtractionAttempt, FieldCandidate
from .mock_extractor import PIPELINE, PROFILES
from .models import DocumentVersion
from .provenance import _history
from .provenance_models import ProvenanceClaim
from .review import _bound, _digest_parts
from .scope_review_models import ScopeReviewCoverage, ScopeReviewFieldDecision


@dataclass(frozen=True)
class Target:
    case_id: UUID
    document_id: UUID
    version_id: UUID
    line: str
    attempt_id: UUID


@dataclass(frozen=True)
class Expected:
    reliance: reliance.Revisions
    attempt: int
    maker: int
    rights: int
    evidence: int
    mapping: int
    hold: int


def _validate(request, target, expected, candidate_ids, reconcile_only, package):
    if (not isinstance(request, HttpRequest) or type(target) is not Target or type(expected) is not Expected
            or type(package) is not authority.ReviewPackage
            or type(expected.reliance) is not reliance.Revisions or type(reconcile_only) is not bool
            or any(type(x) is not UUID for x in (target.case_id, target.document_id, target.version_id,
                                                target.attempt_id))
            or type(target.line) is not str or target.line not in package.lines()
            or type(candidate_ids) is not tuple or len(candidate_ids) != len(authority.FIELDS)
            or not all(map(positive_revision, (*candidate_ids, expected.attempt, expected.maker, expected.rights,
                                               expected.evidence, expected.mapping, expected.hold,
                                               expected.reliance.version, expected.reliance.provenance,
                                               expected.reliance.dependency, expected.reliance.policy)))
            or len(set(candidate_ids)) != len(authority.FIELDS)):
        raise Denied
    if connection.vendor != "postgresql" or connection.in_atomic_block or not connection.get_autocommit():
        raise Unavailable("Top-level PostgreSQL transaction required")


def _member(actor_id):
    member = Membership.objects.filter(user_id=actor_id, status="ACTIVE", role=Role.REVIEWER).first()
    if member is None:
        raise Denied
    return member


def _hold(request, target, expected):
    result = reliance.evaluate(
        request, case_id=target.case_id, document_id=target.document_id,
        version_id=target.version_id, expected=expected.reliance,
    )
    if result.outcome is not reliance.Outcome.VERIFIED_NO_HOLD or result.revision != expected.hold:
        raise Denied


def _validities(facts, expected, now):
    periods = (facts.maker_validity, facts.right_validity, facts.evidence_validity, facts.mapping.validity)
    if (tuple(p.revision for p in periods) != (expected.maker, expected.rights, expected.evidence, expected.mapping)
            or not all(p.current(now) for p in periods)):
        raise Denied
    return max(p.effective_at for p in periods), min(p.expires_at for p in periods)


def _qualify(facts, key, locked, actor, member, version, target, expected, package):
    if (type(facts) is not authority.Facts or facts.scope != key or facts.source_digest != version.digest
            or facts.line != target.line or facts.attempt_id != target.attempt_id
            or facts.issuer != authority.ISSUER or facts.action != authority.ACTION
            or facts.purpose != authority.PURPOSE or facts.evidence_digest != package.evidence_digest
            or facts.complete_makers is not True or not facts.makers
            or any(type(x) is not UUID for x in (facts.maker_ref, facts.right_ref))
            or type(facts.mapping) is not authority.Mapping
            or (facts.mapping.reference, facts.mapping.issuer, facts.mapping.record_digest,
                facts.mapping.fixture_digest) != (
                package.attestation_ref, authority.ISSUER, package.attestation_digest, package.mapping_digest,
            )):
        raise Denied
    reviewer = facts.reviewer
    if ((reviewer.actor_id, reviewer.membership_id, reviewer.membership_revision)
            != (member.user_id, member.pk, member.revision) or _bound(reviewer, key[0]) != actor):
        raise Denied
    history = _history(version)
    recorded = {(history.observed_actor_id, history.observed_membership_id)}
    recorded.update(ProvenanceClaim.objects.filter(**extraction_authority.version_scope(version)).values_list(
        "preparer_actor_id", "preparer_membership_id",
    ))
    if (facts.maker_history_revision != history.claim_revision or history.claim_revision != expected.reliance.provenance
            or len(facts.makers) != len(recorded)
            or {(m.actor_id, m.membership_id) for m in facts.makers} != recorded):
        raise Denied
    for maker in facts.makers:
        if maker.actor_id not in locked or not independent_people(actor, _bound(maker, key[0])):
            raise Denied
    _validities(facts, expected, timezone.now())


def _field_evidence(scope, version, facts, target, expected, candidate_ids):
    attempt = ExtractionAttempt.objects.filter(
        **scope, pk=target.attempt_id, state="COMPLETED", revision=expected.attempt,
        profile=PROFILES[version.document.family], pipeline=PIPELINE,
        digest=version.digest, result_digest=facts.result_digest,
    ).first()
    if (attempt is None or len(attempt.result_digest) != 64
            or any(c not in "0123456789abcdef" for c in attempt.result_digest)):
        raise Denied
    candidates = {row.pk: row for row in FieldCandidate.objects.filter(
        **scope, pk__in=candidate_ids, attempt=attempt,
    )}
    if len(facts.fields) != len(authority.FIELDS):
        raise Denied
    refs = set()
    for field, cid, evidence in zip(authority.FIELDS, candidate_ids, facts.fields, strict=True):
        candidate = candidates.get(cid)
        if (type(evidence) is not authority.FieldEvidence or candidate is None
                or type(evidence.reference) is not UUID or evidence.reference in refs
                or (evidence.field, evidence.candidate_id, evidence.selector) != (field, cid, f"/fields/{field}")
                or evidence.state != "PRESENT" or candidate.value_state != "PRESENT"
                or candidate.field_key != field or candidate.evidence_status != "UNAVAILABLE"
                or evidence.revision != expected.evidence or type(evidence.value) is not type(candidate.normalized_value)
                or evidence.value != candidate.normalized_value):
            raise Denied
        if field == "quantity" and (not positive_revision(evidence.value) or candidate.uom != "carton"):
            raise Denied
        if field == "uom" and evidence.value != "carton":
            raise Denied
        if field == "item_description" and (type(evidence.value) is not str or not evidence.value):
            raise Denied
        refs.add(evidence.reference)
    return attempt


def _intent(member, target, expected, candidate_ids, facts, key):
    return Intent.bind(
        key=key, actor_id=member.user_id, membership_id=member.pk, organization_id=member.organization_id,
        operation=authority.OPERATION, purpose=authority.PURPOSE, resource_id=target.version_id,
        resource_revision=1, schema_version=1,
        fields=(target.case_id, target.document_id, target.attempt_id, *candidate_ids, expected.attempt,
                expected.reliance.version, expected.reliance.provenance, expected.reliance.dependency,
                expected.reliance.policy, expected.maker, expected.rights, expected.evidence, expected.mapping,
                expected.hold, facts.reviewer.person_id, facts.reviewer.identity_revision,
                member.revision, facts.maker_ref, facts.right_ref, *(ev.reference for ev in facts.fields),
                *_digest_parts(facts.source_digest), *_digest_parts(facts.result_digest),
                *_digest_parts(facts.mapping.record_digest), *_digest_parts(facts.evidence_digest)),
    )


def _write(scope, member, version, attempt, facts, expected, now):
    effective, expiry = _validities(facts, expected, now)
    coverage = ScopeReviewCoverage.objects.create(
        **scope, source_digest=version.digest, attempt_id=attempt.pk, attempt_revision=expected.attempt,
        result_digest=attempt.result_digest, family=version.document.family, profile=attempt.profile, line=facts.line,
        actor_id=member.user_id, membership_id=member.pk, membership_revision=member.revision,
        reviewer_person_id=facts.reviewer.person_id, identity_revision=facts.reviewer.identity_revision,
        maker_ref=facts.maker_ref, maker_revision=expected.maker, provenance_revision=expected.reliance.provenance,
        right_ref=facts.right_ref, rights_revision=expected.rights, evidence_digest=facts.evidence_digest,
        evidence_revision=expected.evidence, attestation_ref=facts.mapping.reference,
        mapping_digest=facts.mapping.fixture_digest, attestation_digest=facts.mapping.record_digest,
        mapping_revision=expected.mapping, dependency_revision=expected.reliance.dependency,
        policy_revision=expected.reliance.policy, hold_revision=expected.hold,
        effective_at=effective, expires_at=expiry, recorded_at=now,
    )
    ScopeReviewFieldDecision.objects.bulk_create([
        ScopeReviewFieldDecision(
            **scope, coverage=coverage, attempt_id=attempt.pk, candidate_id=ev.candidate_id,
            field_key=ev.field, selector=ev.selector, evidence_ref=ev.reference,
            evidence_revision=ev.revision, confirmed_value=ev.value,
        ) for ev in facts.fields
    ])
    return coverage.pk


def confirm(request, target, *, expected, candidate_ids, key, reconcile_only=False, package=None):
    """Record three independent field decisions and coverage. Return no protected data."""
    resolved = authority.resolve_package(package)
    if resolved is None:
        raise Denied
    _validate(request, target, expected, candidate_ids, reconcile_only, resolved)
    try:
        with transaction.atomic(durable=True):
            session = resolve(request)
            if session is None:
                raise Denied
            actor_id = session[1].user_id
            member = _member(actor_id)
            scope = {"organization_id": member.organization_id, "case_id": target.case_id,
                     "document_id": target.document_id, "version_id": target.version_id}
            scope_key = tuple(scope.values())
            preview = authority.qualified_facts(scope_key, actor_id)
            if type(preview) is not authority.Facts:
                raise Denied
            locked = users_locked(actor_id, *(m.actor_id for m in preview.makers))
            locked_org(member.organization_id)
            _hold(request, target, expected)
            current = resolve(request)
            member = _member(actor_id)
            version = extraction_authority.exact_version(**scope)
            if (current is None or current[1].user_id != actor_id or member.organization_id != scope_key[0]
                    or resolved.line_for(version.fixture_id) != target.line
                    or DocumentVersion.objects.filter(
                        organization_id=scope_key[0], case_id=target.case_id,
                        document_id=target.document_id, number__gt=version.number,
                    ).exists()):
                raise Denied
            facts = authority.qualified_facts(scope_key, actor_id)
            _qualify(facts, scope_key, locked, current[1], member, version, target, expected, resolved)
            attempt = _field_evidence(scope, version, facts, target, expected, candidate_ids)
            intent = _intent(member, target, expected, candidate_ids, facts, key)
            receipt = locked_receipt(intent)
            _hold(request, target, expected)
            now = timezone.now()
            if resolve(request) != current or authority.qualified_facts(scope_key, actor_id) != facts:
                raise Denied
            _validities(facts, expected, now)
            if receipt is not None:
                if not ScopeReviewCoverage.objects.filter(**scope, pk=receipt.effect_id,
                                                         actor_id=actor_id, attempt_id=attempt.pk).exists():
                    raise Unavailable("Committed scope review evidence is inconsistent")
                return
            if reconcile_only:
                raise UnresolvedIntent
            if ScopeReviewCoverage.objects.filter(**scope).exists():
                raise IntentConflict("Scope review already recorded")
            effect = _write(scope, member, version, attempt, facts, expected, now)
            record_applied(intent, AppliedDecision(uuid4(), member.revision, authority.POLICY, 1, effect))
    except DatabaseError:
        raise Unavailable("Scope review transaction could not be verified") from None
