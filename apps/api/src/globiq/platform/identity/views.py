from django.db import DatabaseError
from django.middleware.csrf import get_token
from django.utils.decorators import method_decorator
from django.views.decorators.cache import never_cache
from django.views.decorators.csrf import csrf_protect
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.serializers import CharField, Serializer
from rest_framework.views import APIView

from . import services


class Credentials(Serializer):
    username = CharField(max_length=150, trim_whitespace=False)
    password = CharField(
        max_length=128, trim_whitespace=False, write_only=True,
    )

    def to_internal_value(self, data):
        if not isinstance(data, dict) or set(data) - self.fields.keys():
            raise ValidationError({"non_field_errors": ["Expected username and password only."]})
        return super().to_internal_value(data)


@method_decorator(never_cache, name="dispatch")
class IdentityView(APIView):
    def initial(self, request, *args, **kwargs):
        super().initial(request, *args, **kwargs)
        if request.query_params:
            raise ValidationError("Unexpected query parameters.")

    def handle_exception(self, exc):
        if isinstance(exc, services.IdentityDenied):
            return Response({"detail": "Authentication failed."}, status=401,
                            headers={"WWW-Authenticate": "Session"})
        if isinstance(exc, DatabaseError):
            # Returning 503 also prevents Django SessionMiddleware from sending
            # a changed cookie when the transaction did not commit.
            return Response({"detail": "Identity unavailable."}, status=503)
        return super().handle_exception(exc)


class CsrfView(IdentityView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        return Response({"csrfToken": get_token(request._request)})


@method_decorator(csrf_protect, name="dispatch")
class LoginView(IdentityView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def perform_authentication(self, request):
        # Preserve AuthenticationMiddleware's user for session rotation and
        # account-switch checks. Login itself has explicit CSRF protection.
        pass

    def post(self, request):
        credentials = Credentials(data=request.data)
        credentials.is_valid(raise_exception=True)
        services.issue(request._request, **credentials.validated_data)
        return Response(status=204)


class CurrentSessionView(IdentityView):
    def get(self, request):
        return Response({"userId": request.auth.user_id})


class LogoutView(IdentityView):
    def post(self, request):
        if request.data:
            raise ValidationError("Unexpected request body.")
        services.end(request._request, request.auth)
        return Response(status=204)
