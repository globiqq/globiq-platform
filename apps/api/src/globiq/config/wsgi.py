"""The application of a shared synthetic environment, for a WSGI server: globiq.config.wsgi:application

It does not start with a privileged database login, or when the database cannot say which login it is.
"""
import os

# Always these settings. Any other module would run without their checks.
os.environ["DJANGO_SETTINGS_MODULE"] = "globiq.config.shared_synthetic"

from django.core.exceptions import ImproperlyConfigured  # noqa: E402
from django.core.wsgi import get_wsgi_application  # noqa: E402

application = get_wsgi_application()

from django.db import connection  # noqa: E402

from .health import login_is_restricted  # noqa: E402

try:
    if not login_is_restricted():
        raise ImproperlyConfigured("The application must run as its restricted database role on PostgreSQL 17")
finally:
    connection.close()
    connection.close_pool()  # A server that forks after loading must not share connections.
