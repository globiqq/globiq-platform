"""Password hashing, server-side sessions and CSRF tokens. All handwritten: FastAPI ships none of these.

The cookie holds a random token; the database holds only its SHA-256. The CSRF
token is an HMAC keyed by the session token, so it is bound to exactly one
session and nothing extra is stored. Expiry is judged by the database clock.
"""
import hashlib
import hmac
import secrets
from datetime import timedelta

from sqlalchemy import delete, func, select

from .models import LoginSession, User

COOKIE = 'wpm103_session'
CSRF_HEADER = 'x-csrf-token'
LIFETIME = timedelta(hours=1)
SCRYPT = {'n': 2 ** 14, 'r': 8, 'p': 1}


def hash_password(raw):
    salt = secrets.token_bytes(16)
    derived = hashlib.scrypt(raw.encode('utf-8'), salt=salt, **SCRYPT)
    return f'scrypt${salt.hex()}${derived.hex()}'


def verify_password(raw, stored):
    try:
        scheme, salt, expected = stored.split('$')
        derived = hashlib.scrypt(raw.encode('utf-8'), salt=bytes.fromhex(salt), **SCRYPT)
    except ValueError:
        return False
    return scheme == 'scrypt' and hmac.compare_digest(derived.hex(), expected)


_NO_SUCH_USER = hash_password(secrets.token_urlsafe())      # keeps unknown names as slow as wrong passwords


def check_credentials(db, username, raw):
    user = db.scalar(select(User).where(User.username == username))
    matches = verify_password(raw, user.password_hash if user else _NO_SUCH_USER)
    return user if user and matches else None


def digest(token):
    return hashlib.sha256(token.encode('utf-8')).hexdigest()


def find_session(db, token):
    """The unexpired session of this cookie token, or None."""
    if not token:
        return None
    return db.scalar(select(LoginSession)
                     .where(LoginSession.token_digest == digest(token), LoginSession.expires_at > func.now()))


def start_session(db, user_id, replaced_token=None):
    """A new token on every sign-in; the presented one stops working (no fixation)."""
    if replaced_token:
        db.execute(delete(LoginSession).where(LoginSession.token_digest == digest(replaced_token)))
    token = secrets.token_urlsafe(32)
    db.add(LoginSession(token_digest=digest(token), user_id=user_id, expires_at=func.now() + LIFETIME))
    return token


def csrf_token(session_token):
    return hmac.new(session_token.encode('utf-8'), b'wpm103-csrf', hashlib.sha256).hexdigest()


def csrf_matches(session_token, presented):
    return bool(presented) and hmac.compare_digest(csrf_token(session_token).encode(), presented.encode('utf-8'))
