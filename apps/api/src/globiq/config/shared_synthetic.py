"""Settings of the shared synthetic environments, Development and Staging. Never for real data or production.

Every value comes from the environment. A missing or unsafe one stops the process, and the message names the variable,
never its value. The database name and the application's login follow from GLOBIQ_ENV, so one environment cannot be
pointed at the database of the other. The guide is docs/07-operations/vs-001-devops-handoff.md.
"""
from ipaddress import ip_address
import os
import re

from django.core.exceptions import ImproperlyConfigured

from .database import pooled
from .settings import *  # noqa: F403

ENVIRONMENTS = {"development-synthetic": "globiq_development", "staging-synthetic": "globiq_staging"}
HOST_NAME = re.compile(r"[A-Za-z0-9]([A-Za-z0-9.-]*[A-Za-z0-9])?")


def _required(name):
    value = os.environ.get(name, "")
    if not value or value != value.strip():
        raise ImproperlyConfigured(f"{name} is required, without outer spaces")
    return value


def _need(condition, message):
    if not condition:
        raise ImproperlyConfigured(message)


_need(os.environ.get("GLOBIQ_ENV") in ENVIRONMENTS, f"GLOBIQ_ENV must be one of {', '.join(ENVIRONMENTS)}")
DATABASE_NAME = ENVIRONMENTS[os.environ["GLOBIQ_ENV"]]
RUNTIME_LOGIN, OWNER_LOGIN = f"{DATABASE_NAME}_app", f"{DATABASE_NAME}_owner"

_need(len(SECRET_KEY) >= 50 and len(set(SECRET_KEY)) >= 16, "GLOBIQ_SECRET_KEY must be random, 50 characters or more")  # noqa: F405
_need(len(TENANT_PROOF_KEY.encode()) >= 32 and len(set(TENANT_PROOF_KEY)) >= 16,  # noqa: F405
      "GLOBIQ_TENANT_PROOF_KEY must be random, 32 bytes or more")
_need(SECRET_KEY != TENANT_PROOF_KEY, "GLOBIQ_SECRET_KEY and GLOBIQ_TENANT_PROOF_KEY must differ")  # noqa: F405
_need(ALLOWED_HOSTS and all(HOST_NAME.fullmatch(host) for host in ALLOWED_HOSTS),  # noqa: F405
      "GLOBIQ_ALLOWED_HOSTS must list exact host names, without a wildcard or a port")
_need(TRUSTED_PROXIES and all(net.prefixlen >= (8 if net.version == 4 else 32) for net in TRUSTED_PROXIES),  # noqa: F405
      "GLOBIQ_TRUSTED_PROXIES must list the networks of our own proxies only")
# libpq would let these redirect or change a connection that is fully described below.
_need(not {"PGHOSTADDR", "PGSERVICE", "PGSERVICEFILE", "PGOPTIONS"} & set(os.environ),
      "PGHOSTADDR, PGSERVICE, PGSERVICEFILE and PGOPTIONS must not be set")
# The trade routes stay closed: their owners have approved no authority for a shared environment.
for _name in ("CASE_AUTHORITY_KEY", "CASE_MANIFEST_PATH", "DOCUMENT_AUTHORITY_KEY", "DOCUMENT_READ_AUTHORITY_KEY",
              "PROVENANCE_AUTHORITY_KEY", "EXTRACTION_AUTHORITY_KEY", "EVIDENCE_AUTHORITY_KEY",
              "EXTRACTION_WORKER_AUTHORITY_KEY", "DOCUMENT_FIXTURE_ROOT", "PRIVATE_STORAGE_ROOT"):
    _need(not globals()[_name], f"GLOBIQ_{_name} must not be set in a shared environment")


def _database():
    host, port = _required("GLOBIQ_DB_HOST"), _required("GLOBIQ_DB_PORT")
    try:
        loopback = ip_address(host).is_loopback
    except ValueError:
        loopback = host == "localhost"
        _need(HOST_NAME.fullmatch(host), "GLOBIQ_DB_HOST must be one host name or address")
    _need(re.fullmatch(r"[0-9]{1,5}", port) and 1 <= int(port) <= 65535, "GLOBIQ_DB_PORT must be a port number")
    # Over a network the server must prove its name. GLOBIQ_DB_SSLROOTCERT is a file, or `system`.
    options = {"sslmode": "disable"} if loopback else {
        "sslmode": "verify-full", "sslrootcert": _required("GLOBIQ_DB_SSLROOTCERT")}
    return pooled({
        "ENGINE": "django.db.backends.postgresql", "HOST": host, "PORT": port, "NAME": DATABASE_NAME,
        "USER": _required("GLOBIQ_DB_USER"), "PASSWORD": _required("GLOBIQ_DB_PASSWORD"), "OPTIONS": options,
    })


DATABASES = {"default": _database()}
# Off in the application. Only the seed process turns it on, for its two fictional companies. It would also open the
# internal synthetic operations.
SYNTHETIC_ORG_BOOTSTRAP = False
ROOT_URLCONF = "globiq.config.shared_urls"
SECURE_REDIRECT_EXEMPT = [r"^health/(live|ready)$"]  # A probe talks to the process directly, over plain HTTP.
# Without this Django would send the cause of a 500 to nobody.
LOGGING = {
    "version": 1, "disable_existing_loggers": False,
    "formatters": {"line": {"format": "%(asctime)s %(levelname)s %(name)s %(message)s"}},
    "handlers": {"stderr": {"class": "logging.StreamHandler", "formatter": "line"}},
    "root": {"handlers": ["stderr"], "level": "WARNING"},
    "loggers": {"django": {"handlers": ["stderr"], "level": "WARNING", "propagate": False}},
}
