"""IC-EP04-071 refusals precede qualified owner errors."""
import logging

from django.core.exceptions import PermissionDenied, SuspiciousOperation
from django.http import Http404
from rest_framework.exceptions import APIException, NotAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from ..audit import refusals
from ..identity.membership.errors import AuthorityUnavailable, Denied, SessionEnded
from . import denial

logger = logging.getLogger(__name__)


# The first match decides. Another failure is no refused try and leaves no signal.
REFUSED = (
    ((SessionEnded, NotAuthenticated), refusals.Category.AUTHENTICATION),
    ((Denied,), refusals.Category.AUTHORIZATION),
    ((AuthorityUnavailable,), refusals.Category.POLICY_UNAVAILABLE),
)


def answer(reply, detail):
    return Response({"detail": detail}, status=reply.status)


class OwnerView(APIView):
    """A route declares its own errors first. Anything that it did not declare is the sanitized 500."""

    def handle_exception(self, exc):
        """The answer first. Then the signal, which cannot change it: every transaction has ended here."""
        if isinstance(exc, (SessionEnded, NotAuthenticated)):
            response = Response(denial.SESSION_REQUIRED.body, status=401, headers={"WWW-Authenticate": "Session"})
        elif isinstance(exc, (Denied, Http404)):
            response = Response(denial.HIDDEN_RESOURCE.body, status=404)
        elif isinstance(exc, AuthorityUnavailable):
            response = Response(denial.SAFE_OUTAGE.body, status=503)
        else:
            response = self.declared(exc)
        for kinds, category in REFUSED:
            if isinstance(exc, kinds):
                refusals.signal(self.request._request, category)
                break
        return response

    def declared(self, exc):
        if isinstance(exc, (APIException, Http404, PermissionDenied, SuspiciousOperation)):
            return super().handle_exception(exc)  # The framework's own answer.
        # The type only: a message could carry protected content.
        logger.error("Undeclared failure of a protected route: %s", type(exc).__name__)
        return Response(denial.UNCLASSIFIED_FAILURE.body, status=500)
