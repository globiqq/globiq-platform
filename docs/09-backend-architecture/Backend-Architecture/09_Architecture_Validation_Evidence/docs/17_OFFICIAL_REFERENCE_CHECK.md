# External documentation consulted — reference, not validation result

- FastAPI testing via TestClient: https://fastapi.tiangolo.com/tutorial/testing/ . Supports the narrow in-process smoke implementation; does not compare framework maturity or actual Globiq behavior.
- Django transactions and on_commit: https://docs.djangoproject.com/en/5.2/topics/db/transactions/ . Existing documented capabilities; not run in this environment.
- PostgreSQL RLS behaviors: https://www.postgresql.org/docs/current/ddl-rowsecurity.html . Important test vectors include table owners, superusers, BYPASSRLS and pooled app identity.

These official sources support technical background, not production readiness or a measured framework winner.
