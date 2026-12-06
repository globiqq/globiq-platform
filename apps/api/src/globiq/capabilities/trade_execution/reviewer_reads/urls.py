from django.urls import path

from .views import ComparisonDetailView, ComparisonSummaryView, FindingView, LinkStateView, VersionMetadataView

urlpatterns = [
    path("comparison-runs/<uuid:run_id>/revisions/<int:revision>/detail", ComparisonDetailView.as_view()),
    path("comparison-runs/<uuid:run_id>/revisions/<int:revision>/lifecycle-summary", ComparisonSummaryView.as_view()),
    path("findings/<uuid:finding_id>/revisions/<int:revision>", FindingView.as_view()),
    path("trade-cases/<uuid:case_id>/documents/<uuid:document_id>/versions/<uuid:version_id>/metadata", VersionMetadataView.as_view()),
    path("trade-cases/<uuid:case_id>/version-scope-links", LinkStateView.as_view()),
]
