from django.urls import path

from .membership.views import CurrentContextView
from .views import CsrfView, CurrentSessionView, LoginView, LogoutView

urlpatterns = [
    path("csrf/", CsrfView.as_view()),
    path("login/", LoginView.as_view()),
    path("session/", CurrentSessionView.as_view()),
    path("logout/", LogoutView.as_view()),
    path("context/", CurrentContextView.as_view()),
]
