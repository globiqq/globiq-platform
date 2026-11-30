"""Bounded organization commands. Authentication is supplied by WP-M2-02."""
from datetime import timedelta
import hashlib
import secrets

from django.conf import settings
from django.contrib.auth import get_user_model
from django.db import IntegrityError, connections, transaction
from django.utils import timezone

from ..models import AccountSecurity
from ..services import resolve
from .models import (
    AdminGrant, FounderBootstrap, Invitation, Membership, MembershipEvent,
    MembershipStatus, Organization, Role,
)

MEMBER_CONSTRAINTS = {"identity_one_active_membership", "identity_one_current_org_membership"}
INVITATION_LIFETIME = timedelta(hours=24)  # Synthetic workspace only.


class Denied(Exception):
    pass


class Conflict(Exception):
    pass


def conflict_for(exc, names):
    if getattr(getattr(exc.__cause__, "diag", None), "constraint_name", None) in names:
        raise Conflict from exc
    raise exc


def users_locked(*ids):
    # The identity service locks this same row before issuing or revoking a
    # session or applying a security lock. Always lock users before the org.
    keys = set(ids)
    result = {u.pk: u for u in get_user_model().objects.select_for_update().filter(
        pk__in=keys,
    ).order_by("pk")}
    if set(result) != keys:
        raise Denied
    return result


def actor_now(request, expected):
    current = resolve(request)
    if current is None or current[1].user_id != expected:
        raise Denied


def usable(user):
    return user.is_active and AccountSecurity.objects.filter(user=user, locked=False).exists()


def locked_org(org_id, *, using="default"):
    # Serialize organization commands without granting the runtime UPDATE on
    # organization rows. User and membership locks still protect actor state.
    with connections[using].cursor() as cursor:
        cursor.execute("SELECT pg_advisory_xact_lock(hashtextextended(%s, 0))",
                       (f"globiq.membership:{org_id}",))
    org = Organization.objects.using(using).filter(pk=org_id).first()
    if org is None:
        raise Denied
    return org


def active_admin(org, user_id):
    membership = Membership.objects.filter(
        organization=org, user_id=user_id, status=MembershipStatus.ACTIVE,
        admingrant__isnull=False, admingrant__revoked_at__isnull=True,
    ).first()
    if membership is None:
        raise Denied
    return membership


def state(member):
    return {"status": member.status, "role": member.role, "revision": member.revision}


def audit(org, actor, action, target, *, before=None, after=None):
    MembershipEvent.objects.create(
        organization=org, actor_id=actor, action=action, target=target,
        before=before or {}, after=after or {}, occurred_at=timezone.now(),
    )


def create_organization(request, actor_id, *, name, slug):
    if not settings.SYNTHETIC_ORG_BOOTSTRAP:
        raise Denied
    try:
        with transaction.atomic():
            users_locked(actor_id)
            actor_now(request, actor_id)
            enrollment = FounderBootstrap.objects.select_for_update().filter(user_id=actor_id).first()
            if enrollment is None:
                raise Denied
            if enrollment.organization_id is not None:
                org = locked_org(enrollment.organization_id)
                active_admin(org, actor_id)
                if (org.name, org.slug) != (name, slug):
                    raise Conflict
                return org, False
            if Membership.objects.filter(user_id=actor_id, status=MembershipStatus.ACTIVE).exists():
                raise Conflict
            org = Organization.objects.create(name=name, slug=slug)
            member = Membership.objects.create(organization=org, user_id=actor_id,
                                               status=MembershipStatus.ACTIVE, role=Role.CONTRIBUTOR)
            AdminGrant.objects.create(membership=member)
            enrollment.organization = org
            enrollment.save(update_fields=["organization"])
            audit(org, actor_id, "BOOTSTRAP", member.pk, after={**state(member), "adminGrant": True})
            return org, True
    except IntegrityError as exc:
        conflict_for(exc, MEMBER_CONSTRAINTS | {"identity_unique_org_slug"})


def token_digest(raw):
    return hashlib.sha256(raw.encode("ascii")).hexdigest()


def invite(request, actor_id, org_id, *, recipient_id, role):
    if actor_id == recipient_id or role not in Role.values:
        raise Denied
    try:
        with transaction.atomic():
            users = users_locked(actor_id, recipient_id)
            actor_now(request, actor_id)
            org = locked_org(org_id)
            issuer = active_admin(org, actor_id)
            if not usable(users[recipient_id]):
                raise Denied
            if Membership.objects.filter(organization=org, user_id=recipient_id).exclude(
                status=MembershipStatus.REMOVED,
            ).exists():
                raise Conflict
            now = timezone.now()
            pending = Invitation.objects.filter(organization=org, recipient_id=recipient_id, closed_at__isnull=True)
            if pending.filter(expires_at__gt=now).exists():
                raise Conflict
            # Expiry permits a new credential, while keeping the original record.
            pending.update(closed_at=now)
            raw = secrets.token_urlsafe(32)
            invitation = Invitation.objects.create(
                issuer=issuer, organization=org, recipient_id=recipient_id, role=role,
                digest=token_digest(raw), expires_at=now + INVITATION_LIFETIME,
            )
            audit(org, actor_id, "INVITE", invitation.pk, after={"recipientId": recipient_id, "role": role})
            return invitation, raw
    except IntegrityError as exc:
        conflict_for(exc, {"identity_one_pending_invitation"})


def accept(request, actor_id, *, invitation_token):
    # Scope the lookup to the authenticated recipient. No public existence probe.
    key = token_digest(invitation_token)
    candidate = Invitation.objects.filter(digest=key, recipient_id=actor_id).values(
        "id", "organization_id", "issuer_id", "issuer__user_id",
    ).first()
    if candidate is None:
        raise Denied
    issuer_id = candidate["issuer__user_id"]
    try:
        with transaction.atomic():
            users = users_locked(actor_id, issuer_id)
            actor_now(request, actor_id)
            org = locked_org(candidate["organization_id"])
            invitation = Invitation.objects.select_for_update().filter(
                pk=candidate["id"], digest=key, organization=org, recipient_id=actor_id,
                issuer_id=candidate["issuer_id"],
            ).first()
            if invitation is None:
                raise Denied
            now = timezone.now()
            issuer = active_admin(org, issuer_id)
            if issuer.pk != invitation.issuer_id or not usable(users[issuer_id]):
                raise Denied
            if invitation.closed_at is not None or invitation.expires_at <= now:
                raise Conflict
            if Membership.objects.filter(user_id=actor_id, status=MembershipStatus.ACTIVE).exists() or (
                Membership.objects.filter(organization=org, user_id=actor_id)
                .exclude(status=MembershipStatus.REMOVED).exists()
            ):
                raise Conflict
            member = Membership.objects.create(
                organization=org, user_id=actor_id, status=MembershipStatus.ACTIVE, role=invitation.role,
            )
            invitation.closed_at = now
            invitation.save(update_fields=["closed_at"])
            audit(org, actor_id, "ACCEPT", member.pk,
                  after={**state(member), "invitationId": str(invitation.pk)})
            return member
    except IntegrityError as exc:
        conflict_for(exc, MEMBER_CONSTRAINTS)


@transaction.atomic
def change_member(request, actor_id, org_id, member_id, *, revision, role=None, status=None):
    target_user = Membership.objects.filter(pk=member_id, organization_id=org_id).values_list(
        "user_id", flat=True,
    ).first()
    if target_user is None or target_user == actor_id:
        raise Denied
    users = users_locked(actor_id, target_user)
    actor_now(request, actor_id)
    org = locked_org(org_id)
    active_admin(org, actor_id)
    member = Membership.objects.select_for_update().filter(
        pk=member_id, organization=org, user_id=target_user,
    ).first()
    if member is None or AdminGrant.objects.filter(membership=member, revoked_at__isnull=True).exists():
        # Every active admin-holder uses a separate secure path, including the
        # last admin. No routine operation may remove their authority.
        raise Denied
    if member.revision != revision:
        raise Conflict
    before = state(member)
    if role in Role.values and status is None:
        if member.status != MembershipStatus.ACTIVE or not usable(users[target_user]):
            raise Denied
        if member.role == role:
            return member
        member.role = role
        action = "ROLE_CHANGE"
    elif role is None and status in (MembershipStatus.SUSPENDED, MembershipStatus.REMOVED):
        if member.status == status or member.status == MembershipStatus.REMOVED:
            raise Conflict
        if member.status != MembershipStatus.ACTIVE and status != MembershipStatus.REMOVED:
            raise Denied
        member.status = status
        action = "SUSPEND" if status == MembershipStatus.SUSPENDED else "REMOVE"
    else:
        raise Denied
    member.revision += 1
    member.save(update_fields=["status", "role", "revision"])
    audit(org, actor_id, action, member.pk, before=before, after=state(member))
    return member
