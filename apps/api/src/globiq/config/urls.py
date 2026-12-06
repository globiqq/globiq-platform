from django.urls import include, path

urlpatterns = [
    path("auth/", include("globiq.platform.identity.urls")),
    path("membership/", include("globiq.platform.identity.membership.urls")),
    path("api/v1/", include("globiq.capabilities.trade_execution.cases.urls")),
    path("api/v1/", include("globiq.capabilities.trade_execution.documents.urls")),
    path("api/v1/", include("globiq.capabilities.trade_execution.reviewer_reads.urls")),
]
