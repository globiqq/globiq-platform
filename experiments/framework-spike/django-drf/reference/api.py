"""DRF surface of the reference slice. Identity comes only from the Django session."""
from django.contrib.auth import authenticate, login
from django.middleware.csrf import get_token
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_protect
from rest_framework import serializers
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from . import services

# These two look the same to the caller, so a foreign or absent resource discloses nothing.
HIDDEN = ('NOT_FOUND', 'NO_ACTIVE_MEMBERSHIP')
NOT_COMMITTED = {'outcome': 'NOT_COMMITTED'}


class Strict(serializers.Serializer):
    """Unknown fields are refused, so a client cannot even appear to supply an actor, role or tenant."""

    def to_internal_value(self, data):
        if isinstance(data, dict):
            unknown = sorted(set(data) - set(self.fields))
            if unknown:
                raise serializers.ValidationError({name: ['unknown field'] for name in unknown})
        return super().to_internal_value(data)


class ReviewIntent(Strict):
    reviewed_field = serializers.CharField(max_length=64)
    resolution = serializers.CharField(max_length=128)
    evidence_ref = serializers.CharField(max_length=128)
    expected_review_revision = serializers.IntegerField(min_value=0)
    expected_maker_revision = serializers.IntegerField(min_value=0)


class Credentials(Strict):
    username = serializers.CharField(max_length=150)
    password = serializers.CharField(trim_whitespace=False, max_length=128)


def not_found():
    return Response({'outcome': 'NOT_FOUND'}, status=404)


def denied(denial):
    return Response({'outcome': 'DENIED', 'reason': denial.reason}, status=403)


class CsrfView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        return Response({'csrfToken': get_token(request._request)})


@method_decorator(csrf_protect, name='dispatch')    # DRF only enforces CSRF once authenticated
class LoginView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        credentials = Credentials(data=request.data)
        credentials.is_valid(raise_exception=True)
        user = authenticate(request._request, **credentials.validated_data)
        if user is None:
            return Response({'outcome': 'DENIED'}, status=403)
        login(request._request, user)
        return Response({'outcome': 'SIGNED_IN'})


class ActivationView(APIView):
    def post(self, request, org_id):
        Strict(data=request.data).is_valid(raise_exception=True)
        try:
            services.activate_membership(request.user, org_id)
        except services.Denied as denial:
            return denied(denial)
        except services.NotCommitted:
            return Response(NOT_COMMITTED, status=503)
        return Response({'outcome': 'COMMITTED'}, status=201)


class VersionView(APIView):
    def get(self, request, org_id, document_id, label):
        try:
            return Response(services.present_version(request.user, org_id, document_id, label))
        except services.Denied:
            return not_found()


class ReviewView(APIView):
    def post(self, request, org_id, document_id, label):
        intent = ReviewIntent(data=request.data)
        intent.is_valid(raise_exception=True)
        try:
            review = services.confirm_review(request.user, org_id, document_id, label, intent.validated_data)
        except services.Denied as denial:
            return not_found() if denial.reason in HIDDEN else denied(denial)
        except services.NotCommitted:
            return Response(NOT_COMMITTED, status=503)
        return Response({'outcome': 'COMMITTED', 'review_id': review.pk, 'revision': review.revision}, status=201)
