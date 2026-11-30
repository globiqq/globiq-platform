"""FastAPI surface of the reference slice. Identity comes only from the server-side session."""
import math
import re
from dataclasses import dataclass
from typing import Annotated

from fastapi import Depends, FastAPI, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import AfterValidator, BaseModel, BeforeValidator, ConfigDict, Field
from starlette.middleware.trustedhost import TrustedHostMiddleware

from . import security, services

# These two look the same to the caller, so a foreign or absent resource discloses nothing.
HIDDEN = ('NOT_FOUND', 'NO_ACTIVE_MEMBERSHIP')
# No telemetry of any kind: no spans, metrics or logs, and no exporter set up from the environment.
NO_TELEMETRY = {'tracing': False, 'metrics': False, 'logs': False, 'operation_spans': False,
                'auto_configure': False}


class Strict(BaseModel):
    """Unknown fields are refused, so a client cannot supply an actor, role or tenant.

    The validators below make FastAPI accept and refuse the same values as the Django candidate
    (L-033 D7). Pydantic's own strict and lax modes both differ from it.
    """
    model_config = ConfigDict(extra='forbid', coerce_numbers_to_str=True)


def finite(value):
    if isinstance(value, float) and not math.isfinite(value):
        raise ValueError('not a finite number')
    return value


def storable(value):
    """Refuse NUL and unpaired surrogates, which a PostgreSQL text value cannot hold."""
    if '\x00' in value:
        raise ValueError('NUL characters are not allowed')
    value.encode('utf-8')                       # UnicodeEncodeError is a ValueError
    return value


def text_field(limit):
    """Text, or a number written as text; surrounding whitespace removed; 1 to `limit` characters."""
    def check(value):
        value = value.strip()
        if not 1 <= len(value) <= limit:
            raise ValueError(f'must have 1 to {limit} characters')
        return storable(value)
    return Annotated[str, BeforeValidator(finite), AfterValidator(check)]


def whole_number(value):
    """A boolean is not a number. Text and floats are read as a whole number, optionally ending in '.0'."""
    if isinstance(value, bool):
        raise ValueError('a boolean is not a number')
    if isinstance(value, (str, float)):
        text = str(value)
        if len(text) > 1000:
            raise ValueError('too long')
        return int(re.sub(r'\.0*\s*$', '', text))
    return value


Revision = Annotated[int, BeforeValidator(whole_number), Field(ge=0)]


class ReviewIntent(Strict):
    reviewed_field: text_field(64)
    resolution: text_field(128)
    evidence_ref: text_field(128)
    expected_review_revision: Revision
    expected_maker_revision: Revision


class Credentials(Strict):
    username: text_field(150)
    password: Annotated[str, BeforeValidator(finite), Field(min_length=1, max_length=128), AfterValidator(storable)]


class NoInput(Strict):
    pass


KNOWN_FIELDS = {name for model in (ReviewIntent, Credentials) for name in model.model_fields}


class Refused(Exception):
    def __init__(self, status, body):
        super().__init__(status)
        self.status, self.body = status, body


@dataclass(frozen=True)
class Principal:
    user_id: int


def database(request: Request):
    return request.app.state.sessions


Database = Annotated[object, Depends(database)]


def require_csrf(request, token):
    if not security.csrf_matches(token, request.headers.get(security.CSRF_HEADER)):
        raise Refused(403, {'outcome': 'DENIED', 'reason': 'CSRF'})


def media_type(request):
    return request.headers.get('content-type', '').split(';')[0].strip().lower()


def refuse_json_variants(request):
    """FastAPI also parses `application/*+json`; the Django candidate accepts only application/json."""
    if media_type(request).endswith('+json') and request.headers.get('content-length') != '0':
        raise Refused(415, {'outcome': 'INVALID', 'errors': []})


def signed_in(request: Request, sessions: Database):
    """401 without a valid signed-in session; then, for anything but GET, the session's own CSRF token."""
    token = request.cookies.get(security.COOKIE)
    with sessions.begin() as db:
        found = security.find_session(db, token)
        user_id = found.user_id if found else None
    if user_id is None:
        raise Refused(401, {'outcome': 'UNAUTHENTICATED'})
    if request.method != 'GET':
        require_csrf(request, token)
        refuse_json_variants(request)
    return Principal(user_id)


SignedIn = Annotated[Principal, Depends(signed_in)]


def before_sign_in(request: Request, sessions: Database):
    """Sign-in has no identity yet but still needs a live session and its CSRF token."""
    token = request.cookies.get(security.COOKIE)
    with sessions.begin() as db:
        found = security.find_session(db, token)
    if found is None:
        raise Refused(403, {'outcome': 'DENIED', 'reason': 'CSRF'})
    require_csrf(request, token)
    refuse_json_variants(request)
    return token


def set_session_cookie(response, token):
    # Not marked Secure: the candidate is only ever served over loopback HTTP.
    response.set_cookie(security.COOKIE, token, max_age=int(security.LIFETIME.total_seconds()), path='/',
                        httponly=True, samesite='lax')


def not_found():
    return JSONResponse({'outcome': 'NOT_FOUND'}, status_code=404)


def denied(denial):
    return JSONResponse({'outcome': 'DENIED', 'reason': denial.reason}, status_code=403)


def not_committed():
    return JSONResponse({'outcome': 'NOT_COMMITTED'}, status_code=503)


def create_app(sessions):
    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None, redirect_slashes=False, telemetry=NO_TELEMETRY)
    app.state.sessions = sessions
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=['127.0.0.1', 'localhost'])

    @app.exception_handler(Refused)
    def refused(request: Request, error: Refused):
        return JSONResponse(error.body, status_code=error.status)

    @app.exception_handler(RequestValidationError)
    def invalid(request: Request, error: RequestValidationError):
        # FastAPI's default response echoes the submitted input. Return only error types and known field names.
        problems = [{'type': item['type'],
                     'field': item['loc'][-1] if item['loc'][-1] in KNOWN_FIELDS else '<unlisted>'}
                    for item in error.errors()]
        # A body of another media type is refused with 415, as the Django candidate does; D7 only allows 422.
        status = 422 if media_type(request) == 'application/json' else 415
        return JSONResponse({'outcome': 'INVALID', 'errors': problems}, status_code=status)

    @app.get('/api/csrf')
    def csrf(request: Request, response: Response, sessions: Database):
        token = request.cookies.get(security.COOKIE)
        with sessions.begin() as db:
            if security.find_session(db, token) is None:
                token = security.start_session(db, None)
                set_session_cookie(response, token)
        return {'csrfToken': security.csrf_token(token)}

    @app.post('/api/session')
    def sign_in(credentials: Credentials, response: Response, sessions: Database,
                presented: Annotated[str, Depends(before_sign_in)]):
        with sessions.begin() as db:
            user = security.check_credentials(db, credentials.username, credentials.password)
            if user is None:
                raise Refused(403, {'outcome': 'DENIED'})
            token = security.start_session(db, user.id, replaced_token=presented)
        set_session_cookie(response, token)
        return {'outcome': 'SIGNED_IN'}

    @app.post('/api/orgs/{org_id}/membership/activation', status_code=201)
    def activation(org_id: str, principal: SignedIn, sessions: Database, body: NoInput = NoInput()):
        try:
            services.activate_membership(sessions, principal.user_id, org_id)
        except services.Denied as denial:
            return denied(denial)
        except services.NotCommitted:
            return not_committed()
        return {'outcome': 'COMMITTED'}

    @app.get('/api/orgs/{org_id}/documents/{document_id}/versions/{label}')
    def version_view(org_id: str, document_id: str, label: str, principal: SignedIn, sessions: Database):
        try:
            return services.present_version(sessions, principal.user_id, org_id, document_id, label)
        except services.Denied:
            return not_found()

    @app.post('/api/orgs/{org_id}/documents/{document_id}/versions/{label}/review', status_code=201)
    def review_confirmation(org_id: str, document_id: str, label: str, principal: SignedIn, sessions: Database,
                            intent: ReviewIntent):
        try:
            review = services.confirm_review(sessions, principal.user_id, org_id, document_id, label, intent)
        except services.Denied as denial:
            return not_found() if denial.reason in HIDDEN else denied(denial)
        except services.NotCommitted:
            return not_committed()
        return {'outcome': 'COMMITTED', 'review_id': review.id, 'revision': review.revision}

    return app
