"""Synthetic-only intake DTOs. Only the O12 continuation ID is disclosed."""

from uuid import UUID

from django.db import DatabaseError
from django.utils.decorators import method_decorator
from django.views.decorators.cache import never_cache
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response

from ....platform.audit.intents import IntentConflict, InvalidIntent, positive_revision
from ....platform.audit.services import Unavailable
from ....platform.authorization.denial import HIDDEN_RESOURCE, SAFE_OUTAGE
from ....platform.authorization.http import OwnerView, answer
from ....platform.identity.membership.services import Denied
from ..cases.services import UnresolvedIntent
from . import services
from .staging import CustodyUnavailable


@method_decorator(never_cache, name="dispatch")
class IntakeView(OwnerView):
    def declared(self, exc):
        if isinstance(exc, Denied):
            return answer(HIDDEN_RESOURCE, "Document intake unavailable.")
        if isinstance(exc, IntentConflict):
            return Response({"detail": "Intent conflict."}, status=409)
        if isinstance(exc, (Unavailable, DatabaseError, CustodyUnavailable, UnresolvedIntent)):
            return answer(SAFE_OUTAGE, "Document intake unavailable.")
        if isinstance(exc, InvalidIntent):
            return Response({"detail": "Invalid intake request."}, status=400)
        return super().declared(exc)

    def options_for(self, request):
        reconcile = request.headers.get("Idempotency-Reconcile")
        if request.query_params or reconcile not in (None, "true"):
            raise ValidationError("Invalid intake request.")
        return {"key": request.headers.get("Idempotency-Key"), "reconcile_only": reconcile == "true"}


class UploadView(IntakeView):
    def post(self, request, case_id):
        options = self.options_for(request)
        data = request.data
        if (type(data) is not dict or len(data) > 4 or set(data) - {"fixture_id", "family", "document_id", "expected_version"}
                or type(data.get("fixture_id")) is not str or len(data["fixture_id"]) > 8
                or type(data.get("family")) is not str or len(data["family"]) > 24):
            raise ValidationError("Invalid intake request.")
        doc, expected = data.get("document_id"), data.get("expected_version", 0)
        if doc is None:
            if type(expected) is not int or expected != 0:
                raise ValidationError("Invalid intake request.")
        else:
            if type(doc) is not str or len(doc) != 36 or not positive_revision(expected):
                raise ValidationError("Invalid intake request.")
            try:
                doc = UUID(doc)
            except ValueError:
                raise ValidationError("Invalid intake request.") from None
        upload_id, first = services.initiate(
            request._request, case_id=case_id, fixture_id=data["fixture_id"], family=data["family"],
            document_id=doc, expected=expected, **options,
        )
        return Response({"upload_intent_id": str(upload_id)}, status=201 if first else 200)


class CommitView(IntakeView):
    def post(self, request, upload_id):
        options = self.options_for(request)
        if request.data != {}:
            raise ValidationError("Invalid intake request.")
        services.commit(request._request, upload_id=upload_id, **options)
        return Response(status=204)
