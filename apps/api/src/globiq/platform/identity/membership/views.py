from django.conf import settings
from django.db import Error as DatabaseLayerError
from django.utils.decorators import method_decorator
from django.views.decorators.cache import never_cache
from rest_framework import serializers
from rest_framework.exceptions import NotAuthenticated, ValidationError
from rest_framework.response import Response

from ...authorization.denial import HIDDEN_RESOURCE, SAFE_OUTAGE
from ...authorization.http import OwnerView, answer
from ...authorization.trusted_context import NOT_AUTHENTICATED, Outcome, Phase, Reason, TrustedContext
from ..services import AuthenticationRequired
from ..views import SessionView, refusal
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


@method_decorator(never_cache, name="dispatch")
class MembershipView(OwnerView):
    def initial(self, request, *args, **kwargs):
        super().initial(request, *args, **kwargs)
        if request.query_params:
            raise ValidationError("Unexpected query parameters.")

    def declared(self, exc):
        if isinstance(exc, services.SessionEnded):
            # The same answer as a request that arrives without a session.
            return super().declared(NotAuthenticated())
        if isinstance(exc, services.Denied):
            return answer(HIDDEN_RESOURCE, "Operation unavailable.")
        if isinstance(exc, services.Conflict):
            return Response({"detail": "Current state does not allow this operation."}, status=409)
        if isinstance(exc, DatabaseLayerError):
            return answer(SAFE_OUTAGE, "Membership operation unavailable.")
        return super().declared(exc)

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


class ContextAccessDenied(Exception):
    """An explicit refusal before user resolution. No production policy raises this."""


class CurrentContextView(SessionView):
    """IC-EP03-CONTEXT v1.1.0. The answer describes a workspace and authorizes nothing."""

    http_method_names = ["get"]
    outage = "CONTEXT_UNAVAILABLE"

    def handle_exception(self, exc):
        if isinstance(exc, ContextAccessDenied):
            return refusal("CONTEXT_ACCESS_DENIED")
        return super().handle_exception(exc)

    def get(self, request):
        # A hint of the client selects nothing, so nothing of the request is read or refused.
        context = TrustedContext(request._request)
        result = context.resolve(Phase.INITIAL, requires_qualified_person=False)
        if result.reason in NOT_AUTHENTICATED:
            raise AuthenticationRequired
        if result.reason is Reason.AUTHORITY_UNAVAILABLE:
            return refusal("CONTEXT_UNAVAILABLE")
        if result.outcome is not Outcome.RESOLVED and result.reason is not Reason.NO_ACTIVE_MEMBERSHIP:
            return refusal("CONTEXT_INCONSISTENT")
        # The binding of the grant that was just verified, on the answers that may carry one.
        bound = {"X-Globiq-Session-Binding": context.binding}
        policy = settings.ORGANIZATION_CONTEXT_POLICY
        if policy is not None:
            decision = policy(context.user_id)
            if decision is False:
                return refusal("CONTEXT_ACCESS_DENIED", bound)
            if decision is not True:
                return refusal("CONTEXT_UNAVAILABLE")
        if result.reason is Reason.NO_ACTIVE_MEMBERSHIP:
            # Missing, suspended and removed look the same.
            return Response({"status": "NO_ACTIVE_MEMBERSHIP", "organization": None, "membership": None},
                            headers=bound)
        actor = result.actor
        return Response({
            "status": "ACTIVE",
            "organization": {"id": str(actor.organization_id), "name": context.organization_name},
            "membership": {
                "id": str(actor.membership_id), "status": "ACTIVE", "operationalRole": actor.operational_role,
                "adminGrant": actor.admin_grant, "revision": actor.membership_revision,
            },
        }, headers=bound)
