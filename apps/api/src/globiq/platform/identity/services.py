"""Authoritative session and account-security operations."""
from dataclasses import dataclass
import hashlib
import secrets
from datetime import timedelta

from django.conf import settings
from django.contrib.auth import authenticate, get_user_model, login, logout
from django.db import transaction
from django.utils import timezone
from django.utils.crypto import constant_time_compare

from .models import AccountSecurity, SecurityEvent, SessionGrant

SESSION_NONCE = "globiq_session_nonce"


class IdentityDenied(Exception):
    """A neutral authentication failure."""


@dataclass(frozen=True)
class Actor:
    user_id: int
    person_id: object | None
    person_evidence: str


def independent_people(left, right):
    return (
        left.user_id != right.user_id
        and left.person_evidence == right.person_evidence == AccountSecurity.Evidence.QUALIFIED
        and left.person_id is not None and right.person_id is not None
        and left.person_id != right.person_id
    )


def digest(nonce):
    return hashlib.sha256(nonce.encode("ascii")).hexdigest()


def session_digest(request):
    nonce = request.session.get(SESSION_NONCE)
    if isinstance(nonce, str) and len(nonce) == 64 and nonce.isascii():
        return digest(nonce)
    return None


def resolve(request):
    """One current DB read of session, account and person evidence; no tenant context."""
    user = request.user
    key = session_digest(request)
    if not user.is_authenticated or key is None:
        return None
    grant = SessionGrant.objects.select_related("user", "user__accountsecurity").filter(
        pk=key, user_id=user.pk, user__is_active=True, user__accountsecurity__locked=False,
        revoked_at__isnull=True, expires_at__gt=timezone.now(),
    ).first()
    if grant is None or not constant_time_compare(
        grant.user.get_session_auth_hash(), user.get_session_auth_hash(),
    ):
        return None
    state = grant.user.accountsecurity
    return grant.user, Actor(grant.user_id, state.person_id, state.evidence)


def record_event(user, action, now):
    SecurityEvent.objects.create(user=user, action=action, occurred_at=now)


def locked_user(user_id):
    return get_user_model().objects.select_for_update().get(pk=user_id)


def issue(request, username, password):
    # Django handles credential verification, including the unknown-user hash path.
    candidate = authenticate(request, username=username, password=password)
    if candidate is None:
        raise IdentityDenied
    old_actor = resolve(request)
    if old_actor is not None and old_actor[1].user_id != candidate.pk:
        raise IdentityDenied
    with transaction.atomic():
        user = locked_user(candidate.pk)
        state = AccountSecurity.objects.filter(user=user).first()
        if (
            not user.is_active or state is None or state.locked
            or not constant_time_compare(user.get_session_auth_hash(), candidate.get_session_auth_hash())
        ):
            raise IdentityDenied
        now = timezone.now()
        key = session_digest(request)
        if key is not None:
            SessionGrant.objects.filter(pk=key, user=user, revoked_at__isnull=True).update(revoked_at=now)
        nonce = secrets.token_hex(32)
        SessionGrant.objects.create(
            digest=digest(nonce), user=user, issued_at=now,
            expires_at=now + timedelta(seconds=settings.SESSION_COOKIE_AGE),
        )
        record_event(user, SecurityEvent.Action.LOGIN, now)
        # login() rotates CSRF and binds Django's authentication hash. The fresh
        # nonce rotates the signed session even on a same-user re-login.
        login(request, user, backend=candidate.backend)
        request.session[SESSION_NONCE] = nonce


def end(request, actor):
    with transaction.atomic():
        user = locked_user(actor.user_id)
        now = timezone.now()
        revoked = SessionGrant.objects.filter(
            pk=session_digest(request), user=user, revoked_at__isnull=True,
        ).update(revoked_at=now)
        if revoked:
            record_event(user, SecurityEvent.Action.LOGOUT, now)
    logout(request)


@transaction.atomic
def revoke_all(user_id):
    """Internal account-security primitive, never published as an HTTP endpoint."""
    user = locked_user(user_id)
    now = timezone.now()
    SessionGrant.objects.filter(user=user, revoked_at__isnull=True).update(revoked_at=now)
    record_event(user, SecurityEvent.Action.REVOKE, now)


@transaction.atomic
def set_account_lock(user_id, *, locked):
    """Internal containment primitive. Unlocking does not clear revocations."""
    user = locked_user(user_id)
    state = AccountSecurity.objects.get(user=user)
    if state.locked == locked:
        return
    state.locked = locked
    state.save(update_fields=["locked"])
    now = timezone.now()
    if locked:
        SessionGrant.objects.filter(user=user, revoked_at__isnull=True).update(revoked_at=now)
    action = SecurityEvent.Action.LOCK if locked else SecurityEvent.Action.UNLOCK
    record_event(user, action, now)
