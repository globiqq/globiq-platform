"""Settings of scripts/dev/identity_server.py: one throwaway loopback database, synthetic accounts only.

Never for a deployment. The host and the database name are fixed, so this module cannot be
pointed at another server or at an existing database.
"""
import os

from django.core.exceptions import ImproperlyConfigured

from .database import pooled
from .settings import *  # noqa: F403

if os.environ.get("GLOBIQ_ENV") != "local-synthetic":
    raise ImproperlyConfigured("Local synthetic settings need GLOBIQ_ENV=local-synthetic")

DATABASES = {"default": pooled({
    "ENGINE": "django.db.backends.postgresql", "HOST": "127.0.0.1", "NAME": "globiq_local_identity",
    "USER": "globiq_local", "PORT": os.environ["GLOBIQ_LOCAL_DB_PORT"],
    "PASSWORD": os.environ["GLOBIQ_LOCAL_DB_PASSWORD"],
})}
SYNTHETIC_ORG_BOOTSTRAP = True  # The seed creates its two fictional companies through the product.
# Shorter only, to watch a session expire. The service never grants more than an hour.
SESSION_COOKIE_AGE = min(SESSION_COOKIE_AGE, int(os.environ.get("GLOBIQ_LOCAL_SESSION_SECONDS", "3600")))  # noqa: F405
