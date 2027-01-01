"""Authoritative session and account-security operations."""
from dataclasses import dataclass
import hashlib
import re
import secrets
from datetime import timedelta

from django.conf import settings
from django.contrib.auth import authenticate, get_user_model, login
from django.db import transaction
from django.db.models import Q
from django.utils.crypto import constant_time_compare

from .attempts import Attempt
from .clock import ClockTimestamp, database_now
from .models import AccountSecurity, EmailCredential, SecurityEvent, SessionGrant

SESSION_NONCE = "globiq_session_nonce"
# IC-EP01-SESSION v3.1.0: at most one hour. A stricter platform setting wins.
MAX_SESSION = timedelta(seconds=3600)
# 32 random bytes in canonical base64url, so the last character carries two zero bits.
BINDING = re.compile(r"[A-Za-z0-9_-]{42}[AEIMQUYcgkosw048]")
# What makes a grant and its account valid now, for every read that has to decide it.
CURRENT_GRANT = Q(revoked_at__isnull=True, binding__isnull=False,
                  issued_at__lte=ClockTimestamp(), expires_at__gt=ClockTimestamp())
ELIGIBLE_ACCOUNT = Q(user__is_active=True, user__accountsecurity__locked=False)


class AuthenticationFailed(Exception):
    """The one neutral refusal of a sign-in, whatever its reason."""


class AuthenticationRequired(Exception):
    """No valid session. The reason is never told apart."""


class BindingMismatch(Exception):
    """The session is valid, and it is not the one that the client expected."""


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


def _current_grant(request):
    user = request.user
    key = session_digest(request)
    if not user.is_authenticated or key is None:
        return None
    grant = SessionGrant.objects.select_related("user", "user__accountsecurity").filter(
        CURRENT_GRANT, ELIGIBLE_ACCOUNT, pk=key, user_id=user.pk,
    ).first()
    if grant is None or not constant_time_compare(
        grant.user.get_session_auth_hash(), user.get_session_auth_hash(),
    ):
        return None
    return grant


def resolve(request):
    """One current DB read of session, account and person evidence; no tenant context."""
    grant = _current_grant(request)
    if grant is None:
        return None
    state = grant.user.accountsecurity
    return grant.user, Actor(grant.user_id, state.person_id, state.evidence)


def current_session(request):
    """The numeric user and the binding of the presented session, from one read."""
    grant = _current_grant(request)
    if grant is None:
        raise AuthenticationRequired
    return grant.user_id, grant.binding


def record_event(user, action, now):
    SecurityEvent.objects.create(user=user, action=action, occurred_at=now)


def locked_user(user_id):
    return get_user_model().objects.select_for_update().get(pk=user_id)


def _eligible(user, candidate, email_key):
    """Read the account again under its lock. The password was checked before the wait."""
    return (
        user.is_active
        and AccountSecurity.objects.filter(user=user, locked=False).exists()
        and EmailCredential.objects.filter(
            user=user, email_key=email_key, state=EmailCredential.State.VERIFIED,
        ).exists()
        and constant_time_compare(user.get_session_auth_hash(), candidate.get_session_auth_hash())
    )


def sign_in(request, email_key, password, source):
    """Issue one fresh grant, or refuse. Nothing but a counted failure outlives a refusal.

    Order of the contract: limits, then credentials and eligibility, then the grant. The
    limits are read once before the password work, and again under their locks, so parallel
    guesses cannot pass a limit together.
    """
    attempt = Attempt(email_key, source)
    attempt.check()
    # Django handles credential verification, including the unknown-user hash path.
    candidate = authenticate(request, email_key=email_key, password=password)
    key = session_digest(request)
    with transaction.atomic(durable=True):
        user = None
        if candidate is not None:
            # The presented credential may belong to another person. Lock both accounts, in
            # the order that every command uses, before the limits and before any grant.
            holder = SessionGrant.objects.filter(pk=key).values_list("user_id", flat=True).first() if key else None
            ids = {candidate.pk} if holder is None else {candidate.pk, holder}
            accounts = {u.pk: u for u in get_user_model().objects.select_for_update().filter(
                pk__in=ids).order_by("pk")}
            user = accounts.get(candidate.pk)
        attempt.lock()
        attempt.check()
        granted = user is not None and _eligible(user, candidate, email_key)
        if granted:
            now = database_now()
            if key is not None:
                SessionGrant.objects.filter(pk=key, revoked_at__isnull=True).update(revoked_at=now)
            nonce = secrets.token_hex(32)
            lifetime = min(MAX_SESSION, timedelta(seconds=settings.SESSION_COOKIE_AGE))
            SessionGrant.objects.create(
                digest=digest(nonce), user=user, issued_at=now, expires_at=now + lifetime,
                binding=secrets.token_urlsafe(32),
            )
            record_event(user, SecurityEvent.Action.LOGIN, now)
            # Nothing of the presented session survives. login() rotates CSRF and binds
            # Django's authentication hash.
            request.session.flush()
            login(request, user, backend=candidate.backend)
            request.session[SESSION_NONCE] = nonce
        else:
            attempt.record_failure()
    if not granted:
        raise AuthenticationFailed


def sign_out(request, expected_binding):
    """Revoke the presented grant and record it, or change nothing.

    The cookie is left alone: a late answer must never remove the cookie of a newer sign-in.
    """
    key = session_digest(request)
    if key is None or not request.user.is_authenticated:
        raise AuthenticationRequired
    with transaction.atomic(durable=True):
        user = get_user_model().objects.select_for_update().filter(pk=request.user.pk).first()
        grant = SessionGrant.objects.select_for_update().filter(pk=key).first()
        if user is None or grant is None:
            raise AuthenticationRequired
        now = database_now()
        if (
            grant.user_id != user.pk or not user.is_active or grant.binding is None
            or grant.revoked_at is not None or not grant.issued_at <= now < grant.expires_at
            or not AccountSecurity.objects.filter(user=user, locked=False).exists()
            or not constant_time_compare(user.get_session_auth_hash(), request.user.get_session_auth_hash())
        ):
            raise AuthenticationRequired
        if not constant_time_compare(grant.binding, expected_binding):
            raise BindingMismatch
        grant.revoked_at = now
        grant.save(update_fields=["revoked_at"])
        record_event(user, SecurityEvent.Action.SIGN_OUT, now)


@transaction.atomic
def revoke_all(user_id):
    """Internal account-security primitive, never published as an HTTP endpoint."""
    user = locked_user(user_id)
    now = database_now()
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
    now = database_now()
    if locked:
        SessionGrant.objects.filter(user=user, revoked_at__isnull=True).update(revoked_at=now)
    action = SecurityEvent.Action.LOCK if locked else SecurityEvent.Action.UNLOCK
    record_event(user, action, now)
