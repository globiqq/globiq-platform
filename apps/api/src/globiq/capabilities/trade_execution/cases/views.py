"""Qualified synthetic O09–O11 routes over the existing DRF session boundary."""

from django.db import DatabaseError
from django.utils.decorators import method_decorator
from django.views.decorators.cache import never_cache
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response

from ....platform.audit.intents import IntentConflict
from ....platform.audit.services import Unavailable
from ....platform.authorization.denial import HIDDEN_RESOURCE, SAFE_OUTAGE
from ....platform.authorization.http import OwnerView, answer
from ....platform.identity.membership.services import Denied
from . import services


@method_decorator(never_cache, name="dispatch")
class CaseView(OwnerView):
    def declared(self, exc):
        if isinstance(exc, Denied):
            return answer(HIDDEN_RESOURCE, "Case unavailable.")
        if isinstance(exc, IntentConflict):
            return Response({"detail": "Intent conflict."}, status=409)
        if isinstance(exc, (Unavailable, DatabaseError, services.UnresolvedIntent)):
            return answer(SAFE_OUTAGE, "Case operation unavailable.")
        if isinstance(exc, services.BadCursor):
            return Response({"detail": "Invalid cursor."}, status=400)
        if isinstance(exc, ValueError):
            return Response({"detail": "Invalid case request."}, status=400)
        return super().declared(exc)


class CasesView(CaseView):
    def post(self, request):
        data = request.data
        reconcile = request.headers.get("Idempotency-Reconcile")
        if (request.query_params or type(data) is not dict or len(data) != 1 or "title" not in data
                or reconcile not in (None, "true")):
            raise ValidationError("Invalid case request.")
        result = services.create(
            request._request, request.headers.get("Idempotency-Key"), data["title"],
            reconcile_only=reconcile == "true",
        )
        if result.first_commit:
            return Response(result.projection, status=201)
        return Response(result.projection, status=200 if result.projection else 204)

    def get(self, request):
        query = request.query_params
        if set(query) - {"cursor", "limit"} or any(len(v) != 1 for _, v in query.lists()):
            raise ValidationError("Invalid case query.")
        limit = query.get("limit", "20")
        cursor = query.get("cursor")
        if (len(limit) > 2 or not limit.isascii() or not limit.isdecimal()
                or not 1 <= int(limit) <= 50 or (cursor is not None and not 1 <= len(cursor) <= 512)):
            raise ValidationError("Invalid case query.")
        return Response(services.list_cases(request._request, cursor=cursor, limit=int(limit)))


class CaseDetailView(CaseView):
    def get(self, request, case_id):
        if request.query_params:
            raise ValidationError("Invalid case query.")
        return Response(services.detail(request._request, case_id))
