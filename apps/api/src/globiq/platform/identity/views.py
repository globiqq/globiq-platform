import json
import logging

from django.core.exceptions import SuspiciousOperation
from django.db import Error as DatabaseLayerError
from django.http import JsonResponse
from django.http.request import RawPostDataException, UnreadablePostError
from django.middleware.csrf import get_token
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_protect
from rest_framework.exceptions import MethodNotAllowed
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from . import services
from .addresses import email_key
from .attempts import RateLimited, client_source
from .middleware import CSRF_COOKIE, SESSION_COOKIE, permit_cookies

logger = logging.getLogger(__name__)
EXPECTED_BINDING = "HTTP_X_GLOBIQ_EXPECTED_SESSION_BINDING"
# IC-EP01-SESSION v3.1.0 and IC-EP03-CONTEXT v1.1.0. The status, code and message of every refusal under /auth/.
REFUSALS = {
    "INVALID_REQUEST": (400, "The request is not valid."),
    "AUTHENTICATION_FAILED": (401, "Email or password is not correct."),
    "AUTHENTICATION_REQUIRED": (401, "A valid authenticated session is required."),
    "CSRF_REJECTED": (403, "The request could not be verified. Refresh the page and try again."),
    "SESSION_BINDING_MISMATCH": (412, "The session has changed. Please try again."),
    "RATE_LIMITED": (429, "Too many attempts. Try again later."),
    "INTERNAL_ERROR": (500, "An unexpected error occurred."),
    "IDENTITY_UNAVAILABLE": (503, "The identity service is temporarily unavailable."),
    "CONTEXT_ACCESS_DENIED": (403, "Access to the requested context is denied."),
    "CONTEXT_UNAVAILABLE": (503, "Organization context is temporarily unavailable."),
    "CONTEXT_INCONSISTENT": (503, "The current workspace context cannot be safely resolved."),
}


class InvalidRequest(Exception):
    pass


def refusal(code, headers=None):
    status, message = REFUSALS[code]
    return JsonResponse({"error": {"code": code, "message": message}}, status=status, headers=headers)


def csrf_failure(request, reason=""):
    return refusal("CSRF_REJECTED")


class SessionView(APIView):
    """The base of the five /auth/ routes: the answers of their contracts, and no others."""

    permission_classes = [AllowAny]
    authentication_classes = []
    outage = "IDENTITY_UNAVAILABLE"

    def perform_authentication(self, request):
        # Each route decides about the session itself, in the order of its contract.
        pass

    def perform_content_negotiation(self, request, force=False):
        return super().perform_content_negotiation(request, force=True)

    def handle_exception(self, exc):
        if isinstance(exc, MethodNotAllowed):
            return super().handle_exception(exc)
        if isinstance(exc, (InvalidRequest, SuspiciousOperation, RawPostDataException, UnreadablePostError)):
            return refusal("INVALID_REQUEST")
        if isinstance(exc, services.AuthenticationFailed):
            return refusal("AUTHENTICATION_FAILED", {"WWW-Authenticate": "Session"})
        if isinstance(exc, services.AuthenticationRequired):
            return refusal("AUTHENTICATION_REQUIRED", {"WWW-Authenticate": "Session"})
        if isinstance(exc, services.BindingMismatch):
            return refusal("SESSION_BINDING_MISMATCH")
        if isinstance(exc, RateLimited):
            return refusal("RATE_LIMITED", {"Retry-After": str(exc.retry_after)})
        if isinstance(exc, DatabaseLayerError):
            return refusal(self.outage)
        # The type only: a message could carry an address or a credential.
        logger.error("Unexpected failure of a session route: %s", type(exc).__name__)
        return refusal("INTERNAL_ERROR")


def _object(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("Repeated member")
    return result


def credentials(request):
    """Exactly one valid email and one password, or InvalidRequest. Nothing is trimmed."""
    if request.META.get("QUERY_STRING") or request.content_type != "application/json":
        raise InvalidRequest
    try:
        body = json.loads(request.body.decode("utf-8"), object_pairs_hook=_object)
        if type(body) is not dict or set(body) != {"email", "password"}:
            raise InvalidRequest
        key, password = email_key(body["email"]), body["password"]
        if key is None or type(password) is not str or not 1 <= len(password) <= 128:
            raise InvalidRequest
        password.encode("utf-8")  # A lone surrogate is not text.
    except (ValueError, RecursionError):
        raise InvalidRequest from None
    return key, password


def expected_binding(request):
    """The one canonical value of a request that carries nothing else."""
    value = request.META.get(EXPECTED_BINDING, "")
    if (
        request.META.get("QUERY_STRING") or "HTTP_TRANSFER_ENCODING" in request.META or request.body
        or services.BINDING.fullmatch(value) is None
    ):
        raise InvalidRequest
    return value


class CsrfView(SessionView):
    http_method_names = ["get"]

    def get(self, request):
        token = get_token(request._request)
        permit_cookies(request._request, CSRF_COOKIE)
        return Response({"csrfToken": token})


@method_decorator(csrf_protect, name="dispatch")
class LoginView(SessionView):
    http_method_names = ["post"]

    def post(self, request):
        key, password = credentials(request._request)
        services.sign_in(request._request, key, password, client_source(request._request))
        # Only here, after the commit: no refusal ever writes a cookie.
        permit_cookies(request._request, SESSION_COOKIE, CSRF_COOKIE)
        return Response(status=204)


class CurrentSessionView(SessionView):
    http_method_names = ["get"]

    def get(self, request):
        user_id, binding = services.current_session(request._request)
        return Response({"userId": user_id}, headers={"X-Globiq-Session-Binding": binding})


@method_decorator(csrf_protect, name="dispatch")
class LogoutView(SessionView):
    http_method_names = ["post"]

    def post(self, request):
        services.sign_out(request._request, expected_binding(request._request))
        return Response(status=204)
