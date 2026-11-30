from django.urls import include, path

urlpatterns = [path("auth/", include("globiq.platform.identity.urls"))]
