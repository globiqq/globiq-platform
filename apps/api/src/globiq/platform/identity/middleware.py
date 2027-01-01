"""The outer boundary of every answer: who may write a session cookie, and what may be cached."""
from django.conf import settings
from django.http import QueryDict
from django.utils.cache import patch_vary_headers

from .attempts import from_trusted_proxy

SESSION_COOKIE = settings.SESSION_COOKIE_NAME
CSRF_COOKIE = settings.CSRF_COOKIE_NAME
CONTEXT_ROUTE = "/auth/context/"
SESSION_ROUTES = {"/auth/csrf/", "/auth/login/", "/auth/session/", "/auth/logout/", CONTEXT_ROUTE}
_PERMITTED = "_globiq_permitted_cookies"
# Directives that would let something keep a copy, and the one that is written again.
STORING = {"public", "max-age", "s-maxage", "immutable", "stale-while-revalidate", "stale-if-error", "no-store"}


def permit_cookies(request, *names):
    setattr(request, _PERMITTED, names)


def private(response):
    """No copy of any answer. The API has no public route, so this covers successes, refusals,
    redirects and the errors that Django makes before a route runs."""
    kept = [item.strip() for item in response.headers.get("Cache-Control", "").split(",") if item.strip()]
    kept = [item for item in kept if item.split("=")[0].strip().lower() not in STORING]
    response.headers["Cache-Control"] = ", ".join([*kept, "no-store"])
    patch_vary_headers(response, ("Cookie",))
    return response


class SessionBoundary:
    """Django writes cookies as a side effect: an unreadable session is deleted, a malformed
    CSRF cookie is replaced, a sign-in whose commit failed has already changed both. Only a
    route that names a cookie sends it.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        trusted = from_trusted_proxy(request)
        for name in tuple(request.META):
            if name == "HTTP_FORWARDED" or name.startswith("HTTP_X_FORWARDED_"):
                if trusted and name == "HTTP_X_FORWARDED_FOR":
                    continue
                if trusted and name == "HTTP_X_FORWARDED_PROTO" and request.META[name] in ("http", "https"):
                    continue
                request.META.pop(name)
        if request.method == "POST" and request.path_info in ("/auth/login/", "/auth/logout/"):
            # Django normally tries a form token before the required header.
            # These two views use only the raw body. Never parse a form ahead of CSRF.
            request.POST = QueryDict()
        response = self.get_response(request)
        permitted = getattr(request, _PERMITTED, ())
        for name in (SESSION_COOKIE, CSRF_COOKIE):
            if name not in permitted:
                response.cookies.pop(name, None)
        if request.path_info in SESSION_ROUTES:
            response = self._session_answer(response, request.path_info)
        return private(response)

    @staticmethod
    def _session_answer(response, route):
        """An error that Django made outside a route still gets the answer of the contract."""
        # The context contract declares no 400.
        invalid = "INTERNAL_ERROR" if route == CONTEXT_ROUTE else "INVALID_REQUEST"
        code = {400: invalid, 500: "INTERNAL_ERROR"}.get(response.status_code)
        if code is None or response.headers.get("Content-Type") == "application/json":
            return response
        from .views import refusal  # The views import the cookie names from here.
        return refusal(code)
