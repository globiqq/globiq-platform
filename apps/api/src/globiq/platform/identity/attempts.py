"""Rolling sign-in limits per canonical email and per trusted client source."""
from datetime import timedelta
from ipaddress import ip_address

from django.conf import settings
from django.db import connection
from django.utils.crypto import salted_hmac

from .clock import database_now
from .models import SignInFailure

EMAIL_LIMIT = 10
SOURCE_LIMIT = 50
WINDOW = timedelta(minutes=15)
MICROSECOND = timedelta(microseconds=1)


class RateLimited(Exception):
    def __init__(self, retry_after):
        super().__init__("Sign-in attempt limit reached")
        self.retry_after = retry_after


def _address(value):
    if "%" in value:
        raise ValueError("Scoped addresses are not client sources")
    address = ip_address(value.strip())
    return getattr(address, "ipv4_mapped", None) or address


def from_trusted_proxy(request):
    try:
        peer = _address(request.META.get("REMOTE_ADDR", ""))
    except ValueError:
        return False
    return any(peer in network for network in settings.TRUSTED_PROXIES)


def client_source(request):
    """The direct peer, or the address that a configured proxy reports for its own peer.

    The forwarded list is read from the right, past the trusted proxies only. What stands
    further left was written by the client, so it is never used.
    """
    try:
        direct = str(_address(request.META.get("REMOTE_ADDR", "")))
    except ValueError:
        return "unknown"
    if not from_trusted_proxy(request):
        return direct
    source = _address(direct)
    try:
        for entry in reversed(request.META.get("HTTP_X_FORWARDED_FOR", "").split(",")):
            source = _address(entry)
            if not any(source in network for network in settings.TRUSTED_PROXIES):
                break
    except ValueError:
        return direct
    return str(source)


def _hash(kind, value):
    return salted_hmac(f"globiq.sign-in.{kind}", value, algorithm="sha256").hexdigest()


def retry_after(decisive, now):
    """Whole seconds until every reached limit permits an attempt, or None.

    `decisive` holds, for each limit, the failure that must age out: the tenth newest for
    an email and the fiftieth newest for a source, or None below the limit.
    """
    waits = [moment + WINDOW - now for moment in decisive if moment is not None]
    longest = max(waits, default=timedelta(0))
    return -(-(longest // MICROSECOND) // 1_000_000) if longest > timedelta(0) else None


class Attempt:
    """The counters of one sign-in attempt."""

    def __init__(self, email_key, source):
        self.hashes = {"email_hash": _hash("email", email_key), "source_hash": _hash("source", source)}

    def _decisive(self, now):
        for (field, value), limit in zip(self.hashes.items(), (EMAIL_LIMIT, SOURCE_LIMIT), strict=True):
            yield SignInFailure.objects.filter(
                **{field: value}, occurred_at__gt=now - WINDOW,
            ).order_by("-occurred_at").values_list("occurred_at", flat=True)[limit - 1:limit].first()

    def check(self):
        now = database_now()
        wait = retry_after(list(self._decisive(now)), now)
        if wait is not None:
            raise RateLimited(wait)

    def lock(self):
        """Serialize the outcomes of one email and of one source. Email first, always."""
        with connection.cursor() as cursor:
            for value in self.hashes.values():
                cursor.execute("SELECT pg_advisory_xact_lock(hashtextextended(%s, 0))",
                               (f"globiq.sign-in:{value}",))

    def record_failure(self):
        SignInFailure.objects.create(**self.hashes, occurred_at=database_now())


def purge_expired():
    """Remove failures that no limit counts any more. For the operator, not for a request."""
    return SignInFailure.objects.filter(occurred_at__lte=database_now() - WINDOW).delete()[0]
