from rest_framework.authentication import SessionAuthentication

from .services import resolve


class VerifiedSession(SessionAuthentication):
    def authenticate(self, request):
        result = resolve(request._request)
        if result is not None:
            self.enforce_csrf(request)
        return result

    def authenticate_header(self, request):
        return "Session"
