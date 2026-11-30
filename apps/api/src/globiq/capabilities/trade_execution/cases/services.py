"""Own case scope, authorization, disclosure and transactional creation."""

from dataclasses import dataclass
import hashlib
import json
from struct import unpack
from uuid import UUID, uuid4

from django.core.signing import BadSignature, Signer
from django.db import connection, transaction
from django.utils import timezone

from ....platform.audit.intents import Intent, IntentConflict
from ....platform.audit.services import AppliedDecision, locked_create_receipt, locked_receipt, record_applied
from ....platform.authorization import case_authority
from ....platform.identity.membership.models import Membership, MembershipStatus, Role
from ....platform.identity.membership.services import Denied, actor_now, locked_org, users_locked
from ....platform.identity.services import resolve
from .models import TradeCase


class BadCursor(ValueError):
    pass


class UnresolvedIntent(Exception):
    pass


@dataclass(frozen=True)
class Created:
    first_commit: bool
    projection: dict | None


def locked_member(request, roles):
    resolved = resolve(request)
    if not case_authority.enabled() or connection.vendor != "postgresql" or resolved is None:
        raise Denied
    actor_id = resolved[1].user_id
    users_locked(actor_id)
    member = Membership.objects.filter(user_id=actor_id, status=MembershipStatus.ACTIVE).first()
    if member is None or member.role not in roles:
        raise Denied
    locked_org(member.organization_id)
    actor_now(request, actor_id)
    return member


def _cases(member):
    return TradeCase.objects.filter(organization_id=member.organization_id)


def _projection(case):
    return {"case_id": str(case.pk), "title": case.title}


def _disclose(member, case):
    if case.pk not in case_authority.read_grants(member, timezone.now(), case_id=case.pk):
        return None
    return _projection(case)


def create(request, key, title, *, reconcile_only=False):
    title = case_authority.qualified_title(title)
    # Pass typed words from the canonical title hash through existing strict
    # Intent validation. The raw title is never placed in evidence records.
    fields = unpack("!8I", hashlib.sha256(title.encode("utf-8")).digest())
    with transaction.atomic(durable=True):
        member = locked_member(request, (Role.CONTRIBUTOR,))
        case_authority.create_grant(member, timezone.now())
        prior = locked_create_receipt(member.user_id, key)
        if prior is None and reconcile_only:
            raise UnresolvedIntent
        case_id = prior.audit.resource_id if prior is not None else uuid4()
        intent = Intent.bind(
            key=key, actor_id=member.user_id, membership_id=member.pk, organization_id=member.organization_id,
            operation="create_trade_case", purpose=case_authority.PURPOSE,
            resource_id=case_id, resource_revision=1, schema_version=1, fields=fields,
        )
        if prior is not None:
            locked_receipt(intent)
            case = _cases(member).filter(pk=case_id, revision=prior.audit.after_revision).first()
            if case is None or prior.effect_id != case_id:
                raise Denied
        actor_now(request, member.user_id)
        grant = case_authority.create_grant(member, timezone.now())
        if prior is None:
            case = TradeCase.objects.create(pk=case_id, organization_id=member.organization_id, title=title)
            # The tenant-scoped grant revision names a unique signed authority
            # record. Its manifest evidence and revocation history stay separate.
            record_applied(intent, AppliedDecision(uuid4(), member.revision, grant.revision, case.revision, case.pk))
        actor_now(request, member.user_id)
        return Created(prior is None, _disclose(member, case))


def detail(request, case_id):
    with transaction.atomic(durable=True):
        member = locked_member(request, (Role.CONTRIBUTOR, Role.REVIEWER))
        case = _cases(member).filter(pk=case_id).first()
        if case is None:
            raise Denied
        actor_now(request, member.user_id)
        projection = _disclose(member, case)
        if projection is None:
            raise Denied
        return projection


def _cursor_binding(member, revision):
    values = [member.user_id, str(member.pk), str(member.organization_id), member.role, member.revision,
              case_authority.READ, case_authority.PURPOSE, revision]
    return hashlib.sha256(json.dumps(values, separators=(",", ":")).encode("ascii")).hexdigest()


def _cursor_boundary(cursor, member, visible):
    if not cursor:
        return None
    try:
        raw_id, binding = Signer(salt="globiq.case.page.v1").unsign_object(cursor)
        boundary = UUID(raw_id)
        if boundary in visible and binding == _cursor_binding(member, visible[boundary]):
            return boundary
    except (BadSignature, ValueError, TypeError, AttributeError):
        pass
    raise BadCursor


def list_cases(request, *, cursor, limit):
    with transaction.atomic(durable=True):
        member = locked_member(request, (Role.CONTRIBUTOR, Role.REVIEWER))
        # Qualify before the page query. The org lock serializes decisions;
        # the user lock serializes membership and session changes.
        actor_now(request, member.user_id)
        visible = case_authority.read_grants(member, timezone.now())
        boundary = _cursor_boundary(cursor, member, visible)
        queryset = _cases(member).filter(pk__in=visible)
        if boundary is not None:
            queryset = queryset.filter(pk__gt=boundary)
        rows = list(queryset.order_by("pk")[:limit + 1])
        # Time can advance without any change to the locked records.
        actor_now(request, member.user_id)
        if visible != case_authority.read_grants(member, timezone.now()):
            raise Denied
        next_cursor = None
        if len(rows) > limit:
            last = rows[limit - 1].pk
            next_cursor = Signer(salt="globiq.case.page.v1").sign_object(
                [str(last), _cursor_binding(member, visible[last])],
            )
        return {"cases": [_projection(row) for row in rows[:limit]], "next_cursor": next_cursor}
