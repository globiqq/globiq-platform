from django.urls import path

from .views import AcceptView, InviteView, OrganizationsView, RoleView, StatusView

urlpatterns = [
    path("organizations/", OrganizationsView.as_view()),
    path("organizations/<uuid:org_id>/invitations/", InviteView.as_view()),
    path("invitations/accept/", AcceptView.as_view()),
    path("organizations/<uuid:org_id>/members/<uuid:member_id>/role/", RoleView.as_view()),
    path("organizations/<uuid:org_id>/members/<uuid:member_id>/status/", StatusView.as_view()),
]
