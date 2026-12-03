"""Internal O22 and LINK_READ for the single attested synthetic relationship."""

from dataclasses import dataclass
from uuid import UUID, uuid4

from django.db import DatabaseError, connection, transaction
from django.http import HttpRequest
from django.utils import timezone

from ....platform.audit.intents import Intent, IntentConflict
from ....platform.audit.models import CommittedIntent
from ....platform.audit.services import AppliedDecision, Unavailable, locked_receipt, record_applied
from ....platform.authorization import extraction_authority, link_authority as rights, scope_review_authority as review
from ....platform.decision_qualification import services as reliance
from ....platform.identity.membership.services import Denied, locked_org, users_locked
from ....platform.identity.services import resolve
from ..cases.services import UnresolvedIntent
from ..documents import scope_review
from ..documents.models import DocumentVersion, Family
from ..documents.scope_review_models import ScopeReviewCoverage
from .models import VersionScopeLink


@dataclass(frozen=True)
class Pair:
    case_id: UUID
    invoice_document: UUID
    invoice_version: UUID
    packing_document: UUID
    packing_version: UUID


EXPECTED = scope_review.Expected(reliance.Revisions(1, 1, 1, 1), 2, 1, 1, 1, 1, 1)
ENDPOINTS = (
    ("invoice", "IV-01", Family.INVOICE, "1302f028f0fca6467d082422ae2e7e13f390b2227548bc1017059da438e87b26"),
    ("packing", "PV-01", Family.PACKING, "f40e5d173f197f84f920a21594bd2815756b2a6229561cde8cb9fefb7538f6da"),
)


def _session(request):
    current = resolve(request)
    if current is None:
        raise Denied
    return current[1]


def _coverage(scope, fixture, family, digest, actor, member, locked):
    org, case, doc, vid = scope
    selectors = dict(organization_id=org, case_id=case, document_id=doc, version_id=vid)
    version = extraction_authority.exact_version(**selectors)
    if ((version.fixture_id, version.digest, version.number, version.document.family) != (fixture, digest, 1, family)
            or DocumentVersion.objects.filter(organization_id=org, case_id=case, document_id=doc, number__gt=1).exists()):
        raise Denied
    c = ScopeReviewCoverage.objects.filter(**selectors).first()
    if c is None or not c.effective_at <= timezone.now() < c.expires_at:
        raise Denied
    facts = review.qualified_facts(scope, actor.user_id)
    target = scope_review.Target(case, doc, vid, review.ENDPOINT_LINES[fixture], c.attempt_id)
    scope_review._qualify(facts, scope, locked, actor, member, version, target, EXPECTED)
    ids = tuple(f.candidate_id for f in facts.fields)
    attempt = scope_review._field_evidence(selectors, version, facts, target, EXPECTED, ids)
    bindings = dict(
        source_digest=digest, family=family, profile=attempt.profile, line=target.line,
        attempt_revision=attempt.revision, result_digest=attempt.result_digest, actor_id=actor.user_id,
        reviewer_person_id=actor.person_id, identity_revision=facts.reviewer.identity_revision,
        membership_id=member.pk, membership_revision=member.revision, maker_ref=facts.maker_ref,
        maker_revision=1, provenance_revision=1, right_ref=facts.right_ref, rights_revision=1,
        evidence_digest=facts.evidence_digest, evidence_revision=1, attestation_ref=review.ATTESTATION_REF,
        mapping_digest=review.MAPPING_DIGEST, attestation_digest=review.ATTESTATION_DIGEST,
        mapping_revision=1, dependency_revision=1, policy_revision=1, hold_revision=1,
    )
    if any(getattr(c, name) != value for name, value in bindings.items()):
        raise Denied
    decisions = {d.field_key: d for d in c.scopereviewfielddecision_set.all()}
    if set(decisions) != set(review.FIELDS):
        raise Denied
    for f in facts.fields:
        d = decisions[f.field]
        if ((d.selector, d.candidate_id, d.evidence_ref, d.evidence_revision) !=
                (f.selector, f.candidate_id, f.reference, f.revision)
                or type(d.confirmed_value) is not type(f.value) or d.confirmed_value != f.value):
            raise Denied
    if not CommittedIntent.objects.filter(effect_id=c.pk, actor_id=c.actor_id, audit__operation=review.OPERATION,
            audit__resource_id=vid, audit__organization_id=org, audit__membership_id=c.membership_id,
            audit__decision="APPLIED").exists():
        raise Denied
    return c


def _grant(scope, actor, member, coverages, action):
    grant = rights.qualified_grant(scope, actor.user_id, action)
    if (type(grant) is not rights.Grant or type(grant.reference) is not UUID
            or grant.issuer != review.ISSUER or grant.actor.actor_id != actor.user_id
            or grant.actor.membership_id != member.pk or grant.actor.membership_revision != member.revision
            or grant.actor.identity_revision != 1 or scope_review._bound(grant.actor, scope[0]) != actor
            or grant.scope != scope or grant.coverage != tuple(c.pk for c in coverages)
            or grant.relation != rights.RELATION or grant.mapping_ref != rights.MAPPING
            or grant.attestation_digest != review.ATTESTATION_DIGEST or grant.action != action
            or grant.purpose != rights.PURPOSE or grant.fields != (rights.PROJECTION if action == "LINK_READ" else ())
            or (grant.scope_revision, grant.policy_revision, grant.validity.revision) != (1, 1, 1)
            or not grant.validity.current(timezone.now())):
        raise Denied
    return grant


def _check_holds(request, ordered):
    for _, case, doc, vid in ordered:
        decision = reliance.evaluate(request, case_id=case, document_id=doc, version_id=vid,
                                     expected=EXPECTED.reliance)
        if decision.outcome is not reliance.Outcome.VERIFIED_NO_HOLD or decision.revision != EXPECTED.hold:
            raise Denied


def _qualified(request, pair, action):
    actor = _session(request)
    member = scope_review._member(actor.user_id)
    scope = (member.organization_id, pair.case_id, pair.invoice_document, pair.invoice_version,
             pair.packing_document, pair.packing_version)
    endpoints = (scope[:4], scope[:2] + scope[4:])
    actors = {actor.user_id}
    for endpoint in endpoints:
        facts = review.qualified_facts(endpoint, actor.user_id)
        if type(facts) is not review.Facts:
            raise Denied
        actors.update(m.actor_id for m in facts.makers)
    locked = users_locked(*actors)
    locked_org(scope[0])
    ordered = sorted(endpoints, key=lambda endpoint: endpoint[-1])
    _check_holds(request, ordered)
    current_member = scope_review._member(actor.user_id)
    if _session(request) != actor or current_member.pk != member.pk:
        raise Denied
    member = current_member
    coverages = tuple(_coverage(endpoint, *definition[1:], actor, member, locked)
                      for endpoint, definition in zip(endpoints, ENDPOINTS, strict=True))
    # The second exact-version lock may have waited beyond the first decision's validity.
    _check_holds(request, ordered)
    now = timezone.now()
    if not all(c.effective_at <= now < c.expires_at for c in coverages):
        raise Denied
    return member, coverages, _grant(scope, actor, member, coverages, action)


def _lookup(member, pair, coverage):
    return VersionScopeLink.objects.filter(organization_id=member.organization_id, case_id=pair.case_id,
        invoice_version_id=pair.invoice_version, packing_version_id=pair.packing_version,
        invoice_coverage_id=coverage[0].pk, packing_coverage_id=coverage[1].pk,
        mapping_ref=rights.MAPPING, attestation_ref=review.ATTESTATION_REF,
        attestation_digest=review.ATTESTATION_DIGEST, issuer=review.ISSUER, revision=1)


def _validate(request, pair):
    if (not isinstance(request, HttpRequest) or type(pair) is not Pair
            or not all(type(x) is UUID for x in vars(pair).values())
            or pair.invoice_version == pair.packing_version or pair.invoice_document == pair.packing_document):
        raise Denied
    if connection.vendor != "postgresql" or connection.in_atomic_block or not connection.get_autocommit():
        raise Unavailable("Top-level PostgreSQL transaction required")


def confirm(request, pair, *, key, reconcile_only=False):
    """Commit exact linkage without disclosing protected information, including on replay."""
    _validate(request, pair)
    if type(reconcile_only) is not bool:
        raise Denied
    try:
        with transaction.atomic(durable=True):
            member, coverage, grant = _qualified(request, pair, "O22")
            intent = Intent.bind(key=key, actor_id=member.user_id, membership_id=member.pk,
                organization_id=member.organization_id, operation=rights.OPERATION, purpose=rights.PURPOSE,
                resource_id=pair.invoice_version, resource_revision=1, schema_version=1,
                fields=(pair.case_id, pair.invoice_document, pair.invoice_version, pair.packing_document,
                        pair.packing_version, *(c.pk for c in coverage), grant.reference, grant.validity.revision,
                        grant.actor.person_id, member.revision, grant.scope_revision, grant.policy_revision))
            receipt = locked_receipt(intent)
            current, current_coverage, current_grant = _qualified(request, pair, "O22")
            if current.revision != member.revision or current_coverage != coverage or current_grant != grant:
                raise Denied
            rows = _lookup(member, pair, coverage)
            if receipt is not None:
                if not rows.filter(pk=receipt.effect_id, actor_id=member.user_id, right_ref=grant.reference).exists():
                    raise Unavailable("Committed link is inconsistent")
                return
            if reconcile_only:
                raise UnresolvedIntent
            if rows.exists():
                raise IntentConflict("Exact pair already linked")
            attrs = {}
            for (side, *_), c in zip(ENDPOINTS, coverage, strict=True):
                for suffix, value in (("document_id", c.document_id), ("version_id", c.version_id),
                                      ("coverage_id", c.pk), ("attempt_id", c.attempt_id), ("digest", c.source_digest)):
                    attrs[f"{side}_{suffix}"] = value
            link = VersionScopeLink.objects.create(**attrs, organization_id=member.organization_id, case_id=pair.case_id,
                actor_id=member.user_id, membership_id=member.pk, right_ref=grant.reference, rights_revision=1,
                revision=1, mapping_ref=rights.MAPPING, issuer=review.ISSUER, attestation_ref=review.ATTESTATION_REF,
                attestation_digest=review.ATTESTATION_DIGEST, recorded_at=timezone.now())
            record_applied(intent, AppliedDecision(uuid4(), member.revision, 1, 1, link.pk))
    except DatabaseError:
        raise Unavailable("Link transaction unavailable") from None


def read(request, pair):
    _validate(request, pair)
    try:
        with transaction.atomic(durable=True):
            member, coverage, _ = _qualified(request, pair, "LINK_READ")
            link = _lookup(member, pair, coverage).first()
            if link is None or not CommittedIntent.objects.filter(effect_id=link.pk,
                    audit__operation=rights.OPERATION, audit__organization_id=member.organization_id,
                    audit__resource_id=pair.invoice_version, audit__decision="APPLIED").exists():
                raise Denied
            return {"reference": link.pk, "revision": link.revision, "disposition": "QUALIFIED"}
    except DatabaseError:
        raise Unavailable("Link read unavailable") from None
