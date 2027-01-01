"""Internal services for the address of an account. None of them has a public route.

A result that says whether an address is taken is for the caller only, never for a public
answer. A returned token goes to the mailbox of the new address and nowhere else.
"""
from datetime import timedelta
import hashlib
import secrets
from uuid import uuid4

from django.contrib.auth import get_user_model
from django.db import connection, models, transaction

from .addresses import email_key
from .clock import database_now
from .models import AccountSecurity, EmailCredential, SecurityEvent, SessionGrant
from .services import locked_user, record_event

INTENT_LIFETIME = timedelta(hours=24)
State = EmailCredential.State


class EmailUnavailable(Exception):
    """The address cannot be used. For the calling service, never for a public answer."""


def _digest(token):
    return hashlib.sha256(token.encode("ascii")).hexdigest()


def _key(address):
    key = email_key(address)
    if key is None:
        raise EmailUnavailable
    return key


def _lock_key(key):
    # Two transactions that want one address take turns. The unique key stays the final guard.
    with connection.cursor() as cursor:
        cursor.execute("SELECT pg_advisory_xact_lock(hashtextextended(%s, 0))", (f"globiq.email:{key}",))


def _usable(user):
    return user.is_active and AccountSecurity.objects.filter(user=user, locked=False).exists()


def _intent(now):
    token = secrets.token_urlsafe(32)
    return token, {"intent_digest": _digest(token), "intent_expires_at": now + INTENT_LIFETIME}


def provision(address, password):
    """Create one pending identity, or change nothing for an address that is known.

    Returns the token of a new verification intent, or None. A repeat keeps the first
    password and the state of the account. It renews only an intent that has expired.
    """
    key = _key(address)
    if type(password) is not str or not 1 <= len(password) <= 128:
        raise ValueError("Password length")
    with transaction.atomic(durable=True):
        _lock_key(key)
        now = database_now()
        token, intent = _intent(now)
        known = EmailCredential.objects.filter(email_key=key).first()
        if known is None:
            # The username is opaque. It is never an address, and never signs anyone in.
            user = get_user_model().objects.create_user(username=f"account-{uuid4().hex}", password=password)
            AccountSecurity.objects.create(user=user)
            EmailCredential.objects.create(user=user, email_key=key, state=State.PENDING, created_at=now, **intent)
            return token
        renewed = EmailCredential.objects.filter(
            pk=known.pk, state=State.PENDING, intent_expires_at__lte=now,
        ).exclude(user__emailcredential__state=State.VERIFIED)
        return token if renewed.update(**intent) else None


def request_change(user_id, address):
    """Reserve a new address before it is verified. The present one keeps working."""
    key = _key(address)
    with transaction.atomic(durable=True):
        user = locked_user(user_id)
        if not _usable(user) or not EmailCredential.objects.filter(user=user, state=State.VERIFIED).exists():
            raise EmailUnavailable
        _lock_key(key)
        held = EmailCredential.objects.filter(email_key=key).first()
        if held is not None and (held.user_id != user.pk or held.state == State.VERIFIED):
            raise EmailUnavailable
        # An earlier unproven request of this account ends here, with its intent.
        superseded = EmailCredential.objects.filter(user=user, state=State.PENDING).exclude(email_key=key)
        # A renewed claim on a retired address must never release that key to another user.
        superseded.filter(prior_verification__isnull=False).update(
            state=State.RETIRED, verified_at=models.F("prior_verification"), prior_verification=None,
            intent_digest=None, intent_expires_at=None,
        )
        superseded.delete()
        now = database_now()
        token, intent = _intent(now)
        EmailCredential.objects.update_or_create(email_key=key, defaults={
            "user": user, "state": State.PENDING, "created_at": now, "verified_at": None, **intent,
            "prior_verification": (held.verified_at or held.prior_verification) if held else None,
        })
        return token


def verify(token):
    """Prove control of a pending address. For an existing account this is the atomic swap.

    The old address stops signing in, and stays reserved for this account. Every outstanding
    grant ends. The user, person evidence, memberships and audit links are not touched.
    """
    if type(token) is not str or len(token) != 43 or not token.isascii():
        raise EmailUnavailable
    owner = EmailCredential.objects.filter(intent_digest=_digest(token)).values_list("user_id", flat=True).first()
    if owner is None:
        raise EmailUnavailable
    with transaction.atomic(durable=True):
        user = locked_user(owner)
        pending = EmailCredential.objects.select_for_update().filter(
            user=user, state=State.PENDING, intent_digest=_digest(token),
        ).first()
        now = database_now()
        if pending is None or pending.intent_expires_at <= now or not _usable(user):
            raise EmailUnavailable
        changed = EmailCredential.objects.filter(user=user, state=State.VERIFIED).update(state=State.RETIRED)
        pending.state, pending.verified_at = State.VERIFIED, now
        pending.prior_verification = pending.intent_digest = pending.intent_expires_at = None
        pending.save()
        if changed:
            SessionGrant.objects.filter(user=user, revoked_at__isnull=True).update(revoked_at=now)
        record_event(user, SecurityEvent.Action.EMAIL_CHANGED if changed else SecurityEvent.Action.EMAIL_VERIFIED, now)
        return user.pk


# --- Accounts from before email sign-in -------------------------------------------------------

def classify():
    """Every account and why it can or cannot move. The report holds no address.

    A stored address was never verified, so a clean one is still only UNVERIFIED. A username
    that looks like an address is not read at all.
    """
    enrolled = set(EmailCredential.objects.filter(state=State.VERIFIED).values_list("user_id", flat=True))
    rows = list(get_user_model().objects.order_by("pk").values_list("pk", "email"))
    owners = {}
    for user_id, address in rows:
        owners.setdefault(email_key(address), set()).add(user_id)
    result = {}
    for user_id, address in rows:
        key = email_key(address)
        if user_id in enrolled:
            result[user_id] = "ENROLLED"
        elif not address:
            result[user_id] = "MISSING"
        elif key is None:
            result[user_id] = "MALFORMED"
        else:
            result[user_id] = "SHARED" if len(owners[key]) > 1 else "UNVERIFIED"
    return result


def enroll(resolutions):
    """Move accounts whose address a person has verified, all of them or none.

    `resolutions` maps a user to the address that was proven for that user. An address that
    another account also stores is refused until that account is enrolled or is resolved to
    another address in the same call. Nothing is picked or merged.
    """
    keys = {user_id: _key(address) for user_id, address in resolutions.items()}
    if len(set(keys.values())) != len(keys):
        raise EmailUnavailable
    with transaction.atomic(durable=True):
        users = {u.pk: u for u in get_user_model().objects.select_for_update().filter(
            pk__in=keys).order_by("pk")}
        if set(users) != set(keys):
            raise EmailUnavailable
        for key in sorted(keys.values()):
            _lock_key(key)
        states = classify()
        unresolved = {email_key(address) for user_id, address in
                      get_user_model().objects.values_list("pk", "email")
                      if user_id not in keys and states[user_id] != "ENROLLED"}
        if (
            any(states[user_id] == "ENROLLED" for user_id in keys) or unresolved & set(keys.values())
            or EmailCredential.objects.filter(email_key__in=keys.values()).exists()
        ):
            raise EmailUnavailable
        now = database_now()
        for user_id, key in sorted(keys.items()):
            EmailCredential.objects.create(user=users[user_id], email_key=key, state=State.VERIFIED,
                                           created_at=now, verified_at=now)
            record_event(users[user_id], SecurityEvent.Action.EMAIL_VERIFIED, now)
    return len(keys)
