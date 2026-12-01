"""Product API defaults. Deployment and database binding are separate concerns."""
import os

from django.core.exceptions import ImproperlyConfigured

SECRET_KEY = os.environ.get("GLOBIQ_SECRET_KEY", "")
if not SECRET_KEY:
    raise ImproperlyConfigured("GLOBIQ_SECRET_KEY is required")

DEBUG = False
ALLOWED_HOSTS = [host for host in os.environ.get("GLOBIQ_ALLOWED_HOSTS", "").split(",") if host]
ROOT_URLCONF = "globiq.config.urls"
USE_TZ = True
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
DATABASES = {"default": {"ENGINE": "django.db.backends.dummy"}}
INSTALLED_APPS = [
    "django.contrib.auth", "django.contrib.contenttypes", "django.contrib.sessions",
    "rest_framework", "globiq.platform.identity",
]
AUTHENTICATION_BACKENDS = ["globiq.platform.identity.authentication.ReadOnlyPasswordBackend"]
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
]
# Django signs the cookie; the token digest and authoritative lifetime are
# stored in PostgreSQL. A valid signature never substitutes for the DB grant.
SESSION_ENGINE = "django.contrib.sessions.backends.signed_cookies"
SESSION_COOKIE_NAME = "__Host-globiq-session"
SESSION_COOKIE_SECURE = True
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Lax"
SESSION_COOKIE_AGE = 3600
SESSION_SAVE_EVERY_REQUEST = False
CSRF_COOKIE_NAME = "__Host-globiq-csrf"
CSRF_COOKIE_SECURE = True
CSRF_COOKIE_HTTPONLY = True
CSRF_COOKIE_SAMESITE = "Lax"
SECURE_SSL_REDIRECT = True
SECURE_CONTENT_TYPE_NOSNIFF = True
SYNTHETIC_ORG_BOOTSTRAP = os.environ.get("GLOBIQ_ENV") == "ci-synthetic"
CASE_AUTHORITY_KEY = os.environ.get("GLOBIQ_CASE_AUTHORITY_KEY", "")
CASE_MANIFEST_PATH = os.environ.get("GLOBIQ_CASE_MANIFEST_PATH", "")
DOCUMENT_AUTHORITY_KEY = os.environ.get("GLOBIQ_DOCUMENT_AUTHORITY_KEY", "")
DOCUMENT_READ_AUTHORITY_KEY = os.environ.get("GLOBIQ_DOCUMENT_READ_AUTHORITY_KEY", "")
PROVENANCE_AUTHORITY_KEY = os.environ.get("GLOBIQ_PROVENANCE_AUTHORITY_KEY", "")
EXTRACTION_AUTHORITY_KEY = os.environ.get("GLOBIQ_EXTRACTION_AUTHORITY_KEY", "")
DOCUMENT_FIXTURE_ROOT = os.environ.get("GLOBIQ_DOCUMENT_FIXTURE_ROOT", "")
PRIVATE_STORAGE_ROOT = os.environ.get("GLOBIQ_PRIVATE_STORAGE_ROOT", "")
EVIDENCE_AUTHORITY_KEY = os.environ.get("GLOBIQ_EVIDENCE_AUTHORITY_KEY", "")
EXTRACTION_WORKER_AUTHORITY_KEY = os.environ.get("GLOBIQ_EXTRACTION_WORKER_AUTHORITY_KEY", "")
EXTRACTION_WORKER_LEASE_SECONDS = 10
EXTRACTION_WORKER_BACKOFF_SECONDS = 1
EXTRACTION_WORKER_MAX_ATTEMPTS = 3

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": ["globiq.platform.identity.authentication.VerifiedSession"],
    "DEFAULT_PERMISSION_CLASSES": ["rest_framework.permissions.IsAuthenticated"],
    "DEFAULT_RENDERER_CLASSES": ["rest_framework.renderers.JSONRenderer"],
    "DEFAULT_PARSER_CLASSES": ["rest_framework.parsers.JSONParser"],
}
