"""Settings for the isolated WP-M1-02 candidate. Disposable CI database only (ledger L-031).

Without an explicit CI test database the database backend is Django's dummy
backend, so nothing on this machine can be contacted by accident.
"""
import os
import re
import secrets

from django.core.exceptions import ImproperlyConfigured

TEST_DB_NAME = re.compile(r'globiq_test_wpm102_[a-z0-9_]{1,40}')

SECRET_KEY = secrets.token_urlsafe()          # per process; nothing is stored
DEBUG = False
ALLOWED_HOSTS = ['127.0.0.1', 'localhost']
ROOT_URLCONF = 'candidate.urls'
USE_TZ = True
STATIC_URL = '/static/'
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

INSTALLED_APPS = [
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'rest_framework',
    'reference',
]
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
]
REST_FRAMEWORK = {
    # Session identity only. No identity, role or tenant is read from a header or a body.
    'DEFAULT_AUTHENTICATION_CLASSES': ['rest_framework.authentication.SessionAuthentication'],
    'DEFAULT_PERMISSION_CLASSES': ['rest_framework.permissions.IsAuthenticated'],
    'DEFAULT_RENDERER_CLASSES': ['rest_framework.renderers.JSONRenderer'],
    'DEFAULT_PARSER_CLASSES': ['rest_framework.parsers.JSONParser'],
}
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    # Expected 4xx and injected-fault 503 responses would otherwise flood the test log.
    'loggers': {'django.request': {'level': 'CRITICAL'}, 'django.security': {'level': 'CRITICAL'},
                'django.server': {'level': 'CRITICAL'}},
}

_name = os.environ.get('WPM102_DB_NAME')
if _name and os.environ.get('GLOBIQ_ENV') == 'ci-synthetic':
    if not TEST_DB_NAME.fullmatch(_name):
        raise ImproperlyConfigured(f'refusing database name {_name!r}')
    _host = os.environ.get('WPM102_DB_HOST', '127.0.0.1')
    if _host not in ('127.0.0.1', 'localhost'):
        raise ImproperlyConfigured('only a loopback test database is allowed')
    DATABASES = {'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': _name,
        'HOST': _host,
        'PORT': os.environ.get('WPM102_DB_PORT', '5432'),
        'USER': os.environ.get('WPM102_DB_USER', 'postgres'),
        'OPTIONS': {'connect_timeout': 5},
    }}
else:
    DATABASES = {'default': {'ENGINE': 'django.db.backends.dummy'}}
