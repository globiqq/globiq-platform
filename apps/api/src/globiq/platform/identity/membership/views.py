from django.db import DatabaseError
from rest_framework import serializers
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response

from ..views import IdentityView
from . import services
from .models import MembershipStatus, Role


class Strict(serializers.Serializer):
    def to_internal_value(self, data):
        if not isinstance(data, dict) or set(data) - self.fields.keys():
            raise ValidationError({"non_field_errors": ["Unexpected request fields."]})
        return super().to_internal_value(data)


class OrganizationInput(Strict):
    name = serializers.CharField(max_length=100)
    slug = serializers.RegexField(r"^[a-z0-9]+(?:-[a-z0-9]+)*\Z", max_length=63)


class InviteInput(Strict):
    recipient_id = serializers.IntegerField(min_value=1, max_value=2147483647)
    role = serializers.ChoiceField(choices=Role.values)


class AcceptInput(Strict):
    invitation_token = serializers.RegexField(r"^[A-Za-z0-9_-]{43}\Z", trim_whitespace=False, write_only=True)


class RoleInput(Strict):
    revision = serializers.IntegerField(min_value=1, max_value=2147483647)
    role = serializers.ChoiceField(choices=Role.values)


class StatusInput(Strict):
    revision = serializers.IntegerField(min_value=1, max_value=2147483647)
    status = serializers.ChoiceField(choices=[MembershipStatus.SUSPENDED, MembershipStatus.REMOVED])


class MembershipView(IdentityView):
    def handle_exception(self, exc):
        if isinstance(exc, services.Denied):
            return Response({"detail": "Operation unavailable."}, status=404)
        if isinstance(exc, services.Conflict):
            return Response({"detail": "Current state does not allow this operation."}, status=409)
        if isinstance(exc, DatabaseError):
            return Response({"detail": "Membership operation unavailable."}, status=503)
        return super().handle_exception(exc)

    def validated(self, request, serializer):
        data = serializer(data=request.data)
        data.is_valid(raise_exception=True)
        return data.validated_data


def member_response(member):
    return {"membershipId": str(member.pk), "organizationId": str(member.organization_id),
            **services.state(member)}


class OrganizationsView(MembershipView):
    def post(self, request):
        org, created = services.create_organization(
            request._request, request.auth.user_id, **self.validated(request, OrganizationInput),
        )
        return Response({"organizationId": str(org.pk)}, status=201 if created else 200)


class InviteView(MembershipView):
    def post(self, request, org_id):
        invitation, raw = services.invite(
            request._request, request.auth.user_id, org_id, **self.validated(request, InviteInput),
        )
        return Response({"invitationId": str(invitation.pk), "invitationToken": raw}, status=201)


class AcceptView(MembershipView):
    def post(self, request):
        member = services.accept(
            request._request, request.auth.user_id, **self.validated(request, AcceptInput),
        )
        return Response(member_response(member), status=201)


class RoleView(MembershipView):
    def post(self, request, org_id, member_id):
        member = services.change_member(request._request, request.auth.user_id, org_id, member_id,
                                        **self.validated(request, RoleInput))
        return Response(member_response(member))


class StatusView(MembershipView):
    def post(self, request, org_id, member_id):
        member = services.change_member(request._request, request.auth.user_id, org_id, member_id,
                                        **self.validated(request, StatusInput))
        return Response(member_response(member))
