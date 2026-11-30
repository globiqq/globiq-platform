from django.urls import path

from .views import CommitView, UploadView

urlpatterns = [
    path("trade-cases/<uuid:case_id>/document-uploads", UploadView.as_view()),
    path("document-uploads/<uuid:upload_id>/commit", CommitView.as_view()),
]
