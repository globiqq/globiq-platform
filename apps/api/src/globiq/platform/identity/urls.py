from django.urls import path

from .views import CsrfView, CurrentSessionView, LoginView, LogoutView

urlpatterns = [
    path("csrf/", CsrfView.as_view()),
    path("login/", LoginView.as_view()),
    path("session/", CurrentSessionView.as_view()),
    path("logout/", LogoutView.as_view()),
]
