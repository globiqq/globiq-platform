"""Bounded organization commands. Authentication is supplied by WP-M2-02."""
from datetime import timedelta
import hashlib
import secrets
from uuid import uuid4

from django.conf import settings
from django.contrib.auth import get_user_model
from django.db import IntegrityError, connections, transaction

from ...audit.evidence import record_membership
from ...authorization import eligibility, enforcement
from .. import tenancy
from ..clock import database_now
from ..models import AccountSecurity
from ..services import resolve, session_digest
from .errors import private_lookup
from .errors import AuthorityUnavailable, Conflict, Denied, SessionEnded  # noqa: F401 - owners import them here
from .models import (
    AdminGrant, FounderBootstrap, Invitation, Membership, MembershipEvent,
    MembershipStatus, Organization, Role,
)

MEMBER_CONSTRAINTS = {"identity_one_active_membership", "identity_one_current_org_membership"}
INVITATION_LIFETIME = timedelta(hours=24)  # Synthetic workspace only.
STATUS_ACTIONS = {MembershipStatus.SUSPENDED: "membership.suspend", MembershipStatus.REMOVED: "membership.remove"}
OWNER_OPERATIONS = {"membership.role.change": "O04", "membership.suspend": "O05", "membership.remove": "O05"}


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
    if current is None:
        raise SessionEnded
    if current[1].user_id != expected:
        raise Denied


def session_guard(request, actor_id):
    """Bootstrap and acceptance have no initial membership. Pin their sign-in instead."""
    original = session_digest(request)

    def check():
        current = resolve(request)
        if current is None or not original or session_digest(request) != original:
            raise SessionEnded
        if current[1].user_id != actor_id:
            raise Denied

    return check


def admin_command(request, action):
    """One administrative command. The registry decides it by the Admin Grant and never by a role."""
    return enforcement.OwnerOperation(request, action, enforcement.LINKED_CHANGE)


def admin_now(context, actor_id, org_id):
    """The current session, account, membership and Admin Grant of the original actor.

    The first call pins the actor. Repeat it after the last lock, and after the effect and its audit:
    an insert can wait too.
    """
    actor = context.qualify()
    if (actor.user_id, actor.organization_id, context.basis) != (
        actor_id, org_id, eligibility.Basis.ADMIN_GRANT,
    ):
        raise Denied
    return actor


def another_person(actor, target):
    """Nobody administers their own membership, also not through a second account of the same person."""
    security = AccountSecurity.objects.filter(user_id=target.user_id).first()
    if security is None or eligibility.same_person(
        actor, target.user_id, target.pk, security.evidence, security.person_id,
    ):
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
    return MembershipEvent.objects.create(
        organization=org, actor_id=actor, action=action, target=target,
        before=before or {}, after=after or {}, occurred_at=database_now(),
    )


def create_organization(request, actor_id, *, name, slug):
    check_session = session_guard(request, actor_id)
    if not settings.SYNTHETIC_ORG_BOOTSTRAP:
        raise Denied
    try:
        with transaction.atomic():
            users_locked(actor_id)
            enrollment = FounderBootstrap.objects.select_for_update().filter(user_id=actor_id).first()
            check_session()
            if enrollment is None:
                raise Denied
            if enrollment.organization_id is not None:
                tenancy.enter(enrollment.organization_id, tenancy.Basis.ENROLLMENT)
                org = locked_org(enrollment.organization_id)
                check_session()
                active_admin(org, actor_id)
                if (org.name, org.slug) != (name, slug):
                    raise Conflict
                check_session()
                return org, False
            if tenancy.has_active_membership(actor_id):
                raise Conflict
            new_id = uuid4()  # The proof names the company before its first row.
            tenancy.enter(new_id, tenancy.Basis.ENROLLMENT)
            org = Organization.objects.create(pk=new_id, name=name, slug=slug)  # Waits for another use of the slug.
            check_session()  # The slug insert may have waited.
            tenancy.enter(new_id, tenancy.Basis.ENROLLMENT)
            member = Membership.objects.create(organization=org, user_id=actor_id,
                                               status=MembershipStatus.ACTIVE, role=Role.CONTRIBUTOR)
            AdminGrant.objects.create(membership=member)
            enrollment.organization = org
            enrollment.save(update_fields=["organization"])
            audit(org, actor_id, "BOOTSTRAP", member.pk, after={**state(member), "adminGrant": True})
            check_session()
            return org, True
    except IntegrityError as exc:
        conflict_for(exc, MEMBER_CONSTRAINTS | {"identity_unique_org_slug"})


def token_digest(raw):
    return hashlib.sha256(raw.encode("ascii")).hexdigest()


def invite(request, actor_id, org_id, *, recipient_id, role):
    if actor_id == recipient_id or role not in Role.values:
        raise Denied
    context = admin_command(request, "membership.invite")
    try:
        with transaction.atomic():
            admin_now(context, actor_id, org_id)  # Before any lock or fact of the recipient.
            with private_lookup():  # Until the recipient is accepted, an outage must look like no such person.
                users = users_locked(actor_id, recipient_id)
                org = locked_org(org_id)
                issuer = admin_now(context, actor_id, org_id)
                if not usable(users[recipient_id]):
                    raise Denied
            if Membership.objects.filter(organization=org, user_id=recipient_id).exclude(
                status=MembershipStatus.REMOVED,
            ).exists():
                raise Conflict
            now = database_now()
            pending = Invitation.objects.filter(organization=org, recipient_id=recipient_id, closed_at__isnull=True)
            if pending.filter(expires_at__gt=now).exists():
                raise Conflict
            # Expiry permits a new credential, while keeping the original record.
            pending.update(closed_at=now)
            raw = secrets.token_urlsafe(32)
            invitation = Invitation.objects.create(
                issuer_id=issuer.membership_id, organization=org, recipient_id=recipient_id, role=role,
                digest=token_digest(raw), expires_at=now + INVITATION_LIFETIME,
            )
            event = audit(org, actor_id, "INVITE", invitation.pk, after={"recipientId": recipient_id, "role": role})
            record_membership(context, "O02", event, invitation, before=0, after=1)
            admin_now(context, actor_id, org_id)
            return invitation, raw
    except IntegrityError as exc:
        conflict_for(exc, {"identity_one_pending_invitation"})


def accept(request, actor_id, *, invitation_token):
    check_session = session_guard(request, actor_id)
    key = token_digest(invitation_token)
    try:
        with transaction.atomic():
            # Scope the lookup to the authenticated recipient. No public existence probe.
            company = tenancy.invited_to(actor_id, key)
            if company is None:
                raise Denied
            tenancy.enter(company, tenancy.Basis.INVITATION)
            candidate = Invitation.objects.filter(digest=key, recipient_id=actor_id, organization_id=company).values(
                "id", "organization_id", "issuer_id", "issuer__user_id",
            ).first()
            if candidate is None:
                raise Denied
            issuer_id = candidate["issuer__user_id"]
            users = users_locked(actor_id, issuer_id)
            org = locked_org(candidate["organization_id"])
            invitation = Invitation.objects.select_for_update().filter(
                pk=candidate["id"], digest=key, organization=org, recipient_id=actor_id,
                issuer_id=candidate["issuer_id"],
            ).first()
            if invitation is None:
                raise Denied

            def qualified():
                """The recipient's session, the issuer's authority and the invitation's deadline, now."""
                check_session()
                tenancy.enter(company, tenancy.Basis.INVITATION)  # A wait may have used up the last proof.
                issuer = active_admin(org, issuer_id)
                if issuer.pk != invitation.issuer_id or not usable(users[issuer_id]):
                    raise Denied
                now = database_now()
                if invitation.expires_at <= now:
                    raise Conflict
                return now

            now = qualified()
            if invitation.closed_at is not None:
                raise Conflict
            if tenancy.has_active_membership(actor_id) or (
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
            qualified()
            return member
    except IntegrityError as exc:
        conflict_for(exc, MEMBER_CONSTRAINTS)


@transaction.atomic
def change_member(request, actor_id, org_id, member_id, *, revision, role=None, status=None):
    if role in Role.values and status is None:
        name = "membership.role.change"
    elif role is None and status in STATUS_ACTIONS:
        name = STATUS_ACTIONS[status]
    else:
        raise Denied
    context = admin_command(request, name)
    admin_now(context, actor_id, org_id)  # Before any fact of the target is read.
    with private_lookup():  # Until the target is accepted, an outage must look like a missing member.
        target_user = Membership.objects.filter(pk=member_id, organization_id=org_id).values_list(
            "user_id", flat=True,
        ).first()
        if target_user is None or target_user == actor_id:
            raise Denied
        users = users_locked(actor_id, target_user)
        org = locked_org(org_id)
        member = Membership.objects.select_for_update().filter(
            pk=member_id, organization=org, user_id=target_user,
        ).first()
        actor = admin_now(context, actor_id, org_id)
        if member is None or AdminGrant.objects.filter(membership=member, revoked_at__isnull=True).exists():
            # Every active admin-holder uses a separate secure path, including the
            # last admin. No routine operation may remove their authority.
            raise Denied
        another_person(actor, member)
    if member.revision != revision:
        raise Conflict
    before = state(member)
    if status is None:
        if member.status != MembershipStatus.ACTIVE or not usable(users[target_user]):
            raise Denied
        if member.role == role:
            admin_now(context, actor_id, org_id)
            return member
        member.role = role
        action = "ROLE_CHANGE"
    else:
        if member.status == status or member.status == MembershipStatus.REMOVED:
            raise Conflict
        if member.status != MembershipStatus.ACTIVE:
            raise Denied  # Suspension and removal need another ACTIVE member.
        member.status = status
        action = "SUSPEND" if status == MembershipStatus.SUSPENDED else "REMOVE"
    member.revision += 1
    member.save(update_fields=["status", "role", "revision"])
    event = audit(org, actor_id, action, member.pk, before=before, after=state(member))
    record_membership(context, OWNER_OPERATIONS[name], event, member, before=before["revision"], after=member.revision)
    admin_now(context, actor_id, org_id)
    return member
