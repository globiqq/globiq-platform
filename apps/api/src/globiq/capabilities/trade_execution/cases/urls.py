from django.urls import path

from .views import CaseDetailView, CasesView

urlpatterns = [
    path("trade-cases", CasesView.as_view()),
    path("trade-cases/<uuid:case_id>", CaseDetailView.as_view()),
]
