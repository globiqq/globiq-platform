from django.urls import path

from reference import api

VERSION = 'api/orgs/<str:org_id>/documents/<str:document_id>/versions/<str:label>'

urlpatterns = [
    path('api/csrf', api.CsrfView.as_view()),
    path('api/session', api.LoginView.as_view()),
    path('api/orgs/<str:org_id>/membership/activation', api.ActivationView.as_view()),
    path(VERSION, api.VersionView.as_view()),
    path(VERSION + '/review', api.ReviewView.as_view()),
]
