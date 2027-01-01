"""Internal O22 and LINK_READ for explicitly qualified synthetic pairs."""

from dataclasses import dataclass, replace
from hashlib import sha256
import json
from uuid import UUID, uuid4

from django.db import DatabaseError, connection, transaction
from django.http import HttpRequest
from django.utils import timezone

from ....platform.identity.membership.errors import AuthorityUnavailable, private_lookup
from ....platform.audit.intents import Intent, IntentConflict
from ....platform.audit.models import CommittedIntent
from ....platform.audit.evidence import Right, record_receipt
from ....platform.audit.services import AppliedDecision, Unavailable, locked_receipt, record_applied
from ....platform.authorization import extraction_authority, link_authority as rights, scope_review_authority as review
from ....platform.authorization.enforcement import LINKED_CHANGE, InternalOperation, OwnerOperation
from ....platform.decision_qualification import services as reliance
from ....platform.identity.membership.services import Denied, locked_org, users_locked
from ....platform.identity.services import resolve
from ..cases.services import UnresolvedIntent
from ..documents import scope_review
from ..documents.models import DocumentVersion
from ..documents.review import _digest_parts, acting_reviewer
from ..documents.scope_review_models import ScopeReviewCoverage
from .models import VersionScopeLink


CONFIRM_ACTION = "review.link.confirm"


@dataclass(frozen=True)
class Pair:
    case_id: UUID
    invoice_document: UUID
    invoice_version: UUID
    packing_document: UUID
    packing_version: UUID


EXPECTED = scope_review.Expected(reliance.Revisions(1, 1, 1, 1), 2, 1, 1, 1, 1, 1)


def _expected(profile, side):
    """Per-endpoint expectations. The O35 version revision is the approved
    exact version number for that endpoint, not a fixed 1 (L-077 section 5E)."""
    number = profile.expected_number(side)
    return replace(EXPECTED, reliance=replace(EXPECTED.reliance, version=number))


def _session(request):
    current = resolve(request)
    if current is None:
        raise Denied
    return current[1]


def _coverage(scope, fixture, family, digest, line, profile, actor, member, locked, side):
    org, case, doc, vid = scope
    expected = _expected(profile, side)
    number = profile.expected_number(side)
    selectors = dict(organization_id=org, case_id=case, document_id=doc, version_id=vid)
    version = extraction_authority.exact_version(**selectors)
    # Exact-version scope: this endpoint must be the approved version number and
    # must not itself be superseded. A predecessor is permitted and required for
    # an approved successor endpoint; a successor is never permitted.
    if ((version.fixture_id, version.digest, version.number, version.document.family)
            != (fixture, digest, number, family)
            or DocumentVersion.objects.filter(organization_id=org, case_id=case, document_id=doc,
                                              number__gt=version.number).exists()):
        raise Denied
    c = ScopeReviewCoverage.objects.filter(**selectors).first()
    if c is None or not c.effective_at <= timezone.now() < c.expires_at:
        raise Denied
    facts = review.qualified_facts(scope, actor.user_id)
    target = scope_review.Target(case, doc, vid, line, c.attempt_id)
    package = review.resolve_package(profile.package)
    if package is None:
        raise Denied
    scope_review._qualify(facts, scope, locked, actor, member, version, target, expected, package)
    ids = tuple(f.candidate_id for f in facts.fields)
    attempt = scope_review._field_evidence(selectors, version, facts, target, expected, ids)
    bindings = dict(
        source_digest=digest, family=family, profile=attempt.profile, line=target.line,
        attempt_revision=attempt.revision, result_digest=attempt.result_digest, actor_id=actor.user_id,
        reviewer_person_id=actor.person_id, identity_revision=facts.reviewer.identity_revision,
        membership_id=member.pk, membership_revision=member.revision, maker_ref=facts.maker_ref,
        maker_revision=1, provenance_revision=1, right_ref=facts.right_ref, rights_revision=1,
        evidence_digest=profile.evidence_digest, evidence_revision=1, attestation_ref=profile.attestation_ref,
        mapping_digest=profile.mapping_digest, attestation_digest=profile.attestation_digest,
        mapping_revision=profile.revision, dependency_revision=1, policy_revision=1, hold_revision=1,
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


def _grant(scope, actor, member, coverages, action, profile):
    grant = rights.qualified_grant(scope, actor.user_id, action)
    if (type(grant) is not rights.Grant or type(grant.reference) is not UUID
            or grant.issuer != review.ISSUER or grant.actor.actor_id != actor.user_id
            or grant.actor.membership_id != member.pk or grant.actor.membership_revision != member.revision
            or grant.actor.identity_revision != 1 or scope_review._bound(grant.actor, scope[0]) != actor
            or grant.scope != scope or grant.coverage != tuple(c.pk for c in coverages)
            or grant.relation != profile.relation or grant.mapping_ref != profile.mapping_ref
            or grant.attestation_digest != profile.attestation_digest or grant.action != action
            or grant.purpose != rights.PURPOSE or grant.fields != (rights.PROJECTION if action == "LINK_READ" else ())
            or (grant.scope_revision, grant.policy_revision, grant.validity.revision) != (profile.revision, 1, 1)
            or not grant.validity.current(timezone.now())):
        raise Denied
    return grant


def _check_holds(request, ordered, profile):
    for side, (_, case, doc, vid) in ordered:
        expected = _expected(profile, side)
        decision = reliance.evaluate(request, case_id=case, document_id=doc, version_id=vid,
                                     expected=expected.reliance)
        if decision.outcome is not reliance.Outcome.VERIFIED_NO_HOLD or decision.revision != expected.hold:
            raise Denied


def _acting(request, action, profile, registered=None):
    """Who acts, before any fact of the pair is read. An outage here says nothing about a pair."""
    # The pair profile fixes which command operations may use it at all.
    if not profile.permits(action):
        raise Denied
    actor = _session(request)
    acting = (OwnerOperation(request, registered, LINKED_CHANGE) if registered
              else OwnerOperation(request, InternalOperation.LINK_READ))
    return actor, acting, acting_reviewer(acting, actor.user_id)


def _qualified(request, pair, action, *, profile=rights.S1, registered=None, begun=None):
    """`registered` is the approved action name of the owner that calls. A link read has none."""
    actor, acting, member = begun or _acting(request, action, profile, registered)
    scope = (member.organization_id, pair.case_id, pair.invoice_document, pair.invoice_version,
             pair.packing_document, pair.packing_version)
    endpoints = (("invoice", scope[:4]), ("packing", scope[:2] + scope[4:]))
    actors = {actor.user_id}
    for _, endpoint in endpoints:
        facts = review.qualified_facts(endpoint, actor.user_id)
        if type(facts) is not review.Facts:
            raise Denied
        actors.update(m.actor_id for m in facts.makers)
    locked = users_locked(*actors)
    locked_org(scope[0])
    ordered = sorted(endpoints, key=lambda item: item[1][-1])
    _check_holds(request, ordered, profile)
    current_member = acting_reviewer(acting, actor.user_id)
    if _session(request) != actor or current_member.pk != member.pk:
        raise Denied
    member = current_member
    coverages = tuple(_coverage(endpoint, *definition[1:], line, profile, actor, member, locked, side)
                      for (side, endpoint), definition, line
                      in zip(endpoints, profile.endpoints, profile.relation[2:], strict=True))
    # The second exact-version lock may have waited beyond the first decision's validity.
    _check_holds(request, ordered, profile)
    now = timezone.now()
    if not all(c.effective_at <= now < c.expires_at for c in coverages):
        raise Denied
    return member, coverages, _grant(scope, actor, member, coverages, action, profile)


def _lookup(member, pair, coverage, *, profile=rights.S1):
    return VersionScopeLink.objects.filter(organization_id=member.organization_id, case_id=pair.case_id,
        invoice_version_id=pair.invoice_version, packing_version_id=pair.packing_version,
        invoice_coverage_id=coverage[0].pk, packing_coverage_id=coverage[1].pk,
        mapping_ref=profile.mapping_ref, attestation_ref=profile.attestation_ref,
        attestation_digest=profile.attestation_digest, issuer=review.ISSUER, revision=profile.revision)


def _pins(profile):
    """Canonical digest of the registered pair profile's qualification pins."""
    return sha256(json.dumps([
        profile.package, profile.pair_ref, profile.mapping_ref, profile.revision, profile.mapping_digest,
        profile.attestation_ref, profile.attestation_digest, profile.evidence_digest,
        profile.relation, profile.version_numbers, profile.operations,
    ], separators=(",", ":")).encode("ascii")).hexdigest()


def _validate(request, pair):
    if (not isinstance(request, HttpRequest) or type(pair) is not Pair
            or not all(type(x) is UUID for x in vars(pair).values())
            or pair.invoice_version == pair.packing_version or pair.invoice_document == pair.packing_document):
        raise Denied
    if connection.vendor != "postgresql" or connection.in_atomic_block or not connection.get_autocommit():
        raise Unavailable("Top-level PostgreSQL transaction required")


def _resolve(mapping_ref, pair_ref):
    """Resolve one registered immutable profile. A pair reference wins because
    the M402 profiles share a mapping reference and differ by exact version."""
    if pair_ref is not None:
        return rights.profile_for_pair(pair_ref)
    return rights.profile_for(mapping_ref)


def confirm(request, pair, *, key, reconcile_only=False, mapping_ref=rights.MAPPING, pair_ref=None):
    """Commit exact linkage without disclosing protected information, including on replay."""
    _validate(request, pair)
    profile = _resolve(mapping_ref, pair_ref)
    if profile is None or type(reconcile_only) is not bool:
        raise Denied
    try:
        with transaction.atomic(durable=True):
            member, coverage, grant = _qualified(request, pair, "O22", profile=profile, registered=CONFIRM_ACTION)
            fields = (pair.case_id, pair.invoice_document, pair.invoice_version, pair.packing_document,
                      pair.packing_version, *(c.pk for c in coverage), grant.reference, grant.validity.revision,
                      grant.actor.person_id, member.revision, grant.scope_revision, grant.policy_revision)
            schema_version = 1
            if profile is rights.S2:
                schema_version = 2
                fields += (profile.revision, *_digest_parts(profile.mapping_digest),
                           *_digest_parts(profile.attestation_digest))
            elif profile.pair_ref is not None:
                # One grouped digest binds every consequential M402 package pin,
                # including the exact pair and both approved version numbers.
                schema_version = 3
                fields += (profile.revision, *_digest_parts(_pins(profile)))
            intent = Intent.bind(key=key, actor_id=member.user_id, membership_id=member.pk,
                organization_id=member.organization_id, operation=rights.OPERATION, purpose=rights.PURPOSE,
                resource_id=pair.invoice_version, resource_revision=1, schema_version=schema_version, fields=fields)
            receipt = locked_receipt(intent)
            current, current_coverage, current_grant = _qualified(request, pair, "O22", profile=profile,
                                                                 registered=CONFIRM_ACTION)
            if current.revision != member.revision or current_coverage != coverage or current_grant != grant:
                raise Denied
            rows = _lookup(member, pair, coverage, profile=profile)
            if receipt is not None:
                if not rows.filter(pk=receipt.effect_id, actor_id=member.user_id, right_ref=grant.reference).exists():
                    raise Unavailable("Committed link is inconsistent")
                return
            if reconcile_only:
                raise UnresolvedIntent
            if rows.exists():
                raise IntentConflict("Exact pair already linked")
            attrs = {}
            for (side, *_), c in zip(profile.endpoints, coverage, strict=True):
                for suffix, value in (("document_id", c.document_id), ("version_id", c.version_id),
                                      ("coverage_id", c.pk), ("attempt_id", c.attempt_id), ("digest", c.source_digest)):
                    attrs[f"{side}_{suffix}"] = value
            link = VersionScopeLink.objects.create(**attrs, organization_id=member.organization_id, case_id=pair.case_id,
                actor_id=member.user_id, membership_id=member.pk, right_ref=grant.reference, rights_revision=1,
                revision=profile.revision, mapping_ref=profile.mapping_ref, issuer=review.ISSUER,
                attestation_ref=profile.attestation_ref, attestation_digest=profile.attestation_digest,
                recorded_at=timezone.now())
            applied = record_applied(intent, AppliedDecision(uuid4(), member.revision, 1, 1, link.pk))
            record_receipt(request, CONFIRM_ACTION, "O22", applied,
                           Right.fact("link_authority", grant.reference, grant.validity))
    except DatabaseError:
        raise Unavailable("Link transaction unavailable") from None


def read(request, pair, *, mapping_ref=rights.MAPPING, pair_ref=None):
    _validate(request, pair)
    profile = _resolve(mapping_ref, pair_ref)
    if profile is None:
        raise Denied
    try:
        with transaction.atomic(durable=True):
            begun = _acting(request, "LINK_READ", profile)
            with private_lookup():
                member, coverage, _ = _qualified(request, pair, "LINK_READ", profile=profile, begun=begun)
                link = _lookup(member, pair, coverage, profile=profile).first()
                if link is None or not CommittedIntent.objects.filter(effect_id=link.pk,
                        audit__operation=rights.OPERATION, audit__organization_id=member.organization_id,
                        audit__resource_id=pair.invoice_version, audit__decision="APPLIED").exists():
                    raise Denied
            return {"reference": link.pk, "revision": link.revision, "disposition": "QUALIFIED"}
    except AuthorityUnavailable:
        raise
    except DatabaseError:
        raise Unavailable("Link read unavailable") from None
