"""The routes of the product, and the two probes of a shared synthetic environment."""
from django.urls import path

from . import health
from .urls import urlpatterns as product

urlpatterns = [*product, path("health/live", health.live), path("health/ready", health.ready)]
