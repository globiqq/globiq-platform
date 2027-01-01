"""The settings, probes and grants of the shared synthetic environments, without a database. Never product evidence."""
from importlib import import_module
import os
import sys
import unittest
from unittest import mock

from test_session_routes import REPO  # Also prepares Django.

from django.core.exceptions import ImproperlyConfigured  # noqa: E402
from django.db import OperationalError  # noqa: E402
from django.test import SimpleTestCase, override_settings  # noqa: E402

from globiq.config import health  # noqa: E402
from globiq.platform.identity.membership.errors import AuthorityUnavailable  # noqa: E402

sys.path.insert(0, str(REPO / "scripts/dev"))
import runtime_grants  # noqa: E402

VALID = {
    "GLOBIQ_ENV": "development-synthetic", "GLOBIQ_SECRET_KEY": "synthetic-secret-abcdefghijklmnopqrstuvwxyz-0123456789",
    "GLOBIQ_TENANT_PROOF_KEY": "synthetic-tenant-proof-key-0123456789", "GLOBIQ_ALLOWED_HOSTS": "dev.example.test",
    "GLOBIQ_TRUSTED_PROXIES": "10.0.0.0/24", "GLOBIQ_DB_HOST": "127.0.0.1", "GLOBIQ_DB_PORT": "5433",
    "GLOBIQ_DB_USER": "globiq_development_app", "GLOBIQ_DB_PASSWORD": "synthetic-database-value",
}


def load(module="shared_synthetic", **changes):
    """The settings module as a new process would read it. None removes a variable."""
    kept = {name: value for name, value in os.environ.items() if not name.startswith(("GLOBIQ_", "PG"))}
    values = {name: value for name, value in {**VALID, **changes}.items() if value is not None}
    names = [name for name in sys.modules if name in ("globiq.config.settings", f"globiq.config.{module}")]
    with mock.patch.dict(os.environ, {**kept, **values}, clear=True), mock.patch.dict(sys.modules):
        for name in names:
            del sys.modules[name]
        return import_module(f"globiq.config.{module}")


class SharedSettings(unittest.TestCase):
    def test_each_environment_has_its_own_database_and_login(self):
        for environment, name in (("development-synthetic", "globiq_development"), ("staging-synthetic", "globiq_staging")):
            found = load(GLOBIQ_ENV=environment, GLOBIQ_DB_NAME="other", DATABASE_URL="postgres://other/other")
            database = found.DATABASES["default"]
            self.assertEqual((database["NAME"], database["HOST"], database["OPTIONS"]["sslmode"]), (name, "127.0.0.1", "disable"))
            self.assertEqual((found.RUNTIME_LOGIN, found.OWNER_LOGIN), (f"{name}_app", f"{name}_owner"))
            self.assertIn("pool", database["OPTIONS"])

    def test_the_security_settings_of_the_product_stay(self):
        shared, base = load(), load("settings")
        for name in ("DEBUG", "MIDDLEWARE", "SECURE_SSL_REDIRECT", "SECURE_PROXY_SSL_HEADER", "SESSION_ENGINE",
                     "CSRF_FAILURE_VIEW", "REST_FRAMEWORK", "ORGANIZATION_CONTEXT_POLICY", "AUTHENTICATION_BACKENDS",
                     *(name for name in dir(base) if name.startswith(("SESSION_", "CSRF_")))):
            self.assertEqual(getattr(shared, name), getattr(base, name), name)
        self.assertIs(shared.DEBUG, False)
        self.assertIs(shared.SYNTHETIC_ORG_BOOTSTRAP, False)
        self.assertEqual(base.DATABASES, {"default": {"ENGINE": "django.db.backends.dummy"}})

    def test_a_missing_value_stops_the_process(self):
        for name in VALID:
            for value in (None, ""):
                with self.subTest(name=name, value=value), self.assertRaises(ImproperlyConfigured) as caught:
                    load(**{name: value})
                self.assertIn(name, str(caught.exception))

    def test_an_unsafe_value_stops_the_process_and_is_not_repeated(self):
        for name, *values in (
            ("GLOBIQ_ENV", "production", "staging", "ci-synthetic", "local-synthetic", "Development-synthetic"),
            ("GLOBIQ_SECRET_KEY", "short-secret-value", "a" * 64, VALID["GLOBIQ_SECRET_KEY"][:49]),
            ("GLOBIQ_TENANT_PROOF_KEY", "short-proof-value", "ab" * 32),
            ("GLOBIQ_ALLOWED_HOSTS", "*", ".example.test", "dev.example.test,*", "dev.example.test:8443", "a b"),
            ("GLOBIQ_TRUSTED_PROXIES", "0.0.0.0/0", "::/0", "10.0.0.0/24,0.0.0.0/1", "proxy.example.test"),
            ("GLOBIQ_DB_HOST", "a.example.test,b.example.test", "/var/run/postgresql", "127.0.0.1 "),
            ("GLOBIQ_DB_PORT", "0", "65536", "5432 ", "http", "٥٤٣٢"),
            ("GLOBIQ_CASE_AUTHORITY_KEY", "unapproved-authority"), ("GLOBIQ_PRIVATE_STORAGE_ROOT", "unapproved-storage"),
        ):
            for value in values:
                with self.subTest(name=name, value=value), self.assertRaises(ImproperlyConfigured) as caught:
                    load(**{name: value})
                self.assertIn(name, str(caught.exception))
                if name != "GLOBIQ_ENV":
                    self.assertNotIn(value, str(caught.exception).replace(name, ""))

    def test_the_two_keys_differ(self):
        with self.assertRaisesRegex(ImproperlyConfigured, "must differ"):
            load(GLOBIQ_TENANT_PROOF_KEY=VALID["GLOBIQ_SECRET_KEY"])

    def test_a_database_on_the_network_proves_its_name(self):
        with self.assertRaisesRegex(ImproperlyConfigured, "GLOBIQ_DB_SSLROOTCERT"):
            load(GLOBIQ_DB_HOST="db.example.test")
        options = load(GLOBIQ_DB_HOST="db.example.test", GLOBIQ_DB_SSLROOTCERT="system").DATABASES["default"]["OPTIONS"]
        self.assertEqual((options["sslmode"], options["sslrootcert"]), ("verify-full", "system"))

    def test_libpq_variables_cannot_redirect_the_connection(self):
        for name in ("PGHOSTADDR", "PGSERVICE", "PGSERVICEFILE", "PGOPTIONS"):
            with self.subTest(name=name), self.assertRaisesRegex(ImproperlyConfigured, name):
                load(**{name: "anything"})


@override_settings(ROOT_URLCONF="globiq.config.shared_urls", ALLOWED_HOSTS=["testserver"], RUNTIME_LOGIN="globiq_development_app",
                   SECURE_REDIRECT_EXEMPT=[r"^health/(live|ready)$"])
class Probes(SimpleTestCase):
    def test_the_shared_environment_adds_two_probes_only(self):
        from globiq.config import shared_urls, urls
        self.assertEqual(shared_urls.urlpatterns[:-2], urls.urlpatterns)
        self.assertEqual([str(item.pattern) for item in shared_urls.urlpatterns[-2:]], ["health/live", "health/ready"])
        with override_settings(ROOT_URLCONF="globiq.config.urls"):
            self.assertEqual(self.client.get("/health/live", secure=True).status_code, 404)

    def test_the_answers_say_nothing_about_the_cause(self):
        self.assertEqual(self.client.get("/health/live").json(), {"status": "ok"})
        for cause in (OperationalError("host db.example.test"), AuthorityUnavailable("key"), None):
            problem = mock.Mock(side_effect=cause) if cause else mock.Mock(return_value="no grants")
            with self.subTest(cause=cause), mock.patch.object(health, "_problem", problem), \
                    self.assertLogs("globiq.config.health", "ERROR") as logs:
                answer = self.client.get("/health/ready")
            self.assertEqual((answer.status_code, answer.json()), (503, {"status": "unavailable"}))
            self.assertNotIn("db.example.test", "".join(logs.output))
            self.assertIn("no-store", answer["Cache-Control"])
        with mock.patch.object(health, "_problem", return_value=None):
            self.assertEqual(self.client.get("/health/ready").json(), {"status": "ok"})

    def test_only_the_probes_work_without_https(self):
        for path in ("/health/live/", "/health/other", "/auth/session/"):
            self.assertEqual(self.client.get(path).status_code, 301, path)


class SeedDirectory(unittest.TestCase):
    def test_an_unrelated_directory_is_refused_before_permissions_or_data_change(self):
        import shared_environment

        with mock.patch.object(shared_environment.local, "private_state") as permissions, \
                mock.patch.object(shared_environment.local, "seed") as seed:
            with self.assertRaisesRegex(SystemExit, "dedicated private directory"):
                shared_environment.seed(REPO.parent)
            permissions.assert_not_called()
            seed.assert_not_called()


class RuntimeGrants(unittest.TestCase):
    def test_the_application_role_can_never_delete_or_grant(self):
        text = runtime_grants.runtime("role_name").upper()
        for word in ("DELETE", "TRUNCATE", "WITH GRANT OPTION", " ALL ", "CREATE", "ALTER", "TENANTPROOFKEY", "DJANGO_"):
            self.assertNotIn(word, text)
        self.assertIn(runtime_grants.protected("role_name"), runtime_grants.runtime("role_name"))


if __name__ == "__main__":
    unittest.main()
