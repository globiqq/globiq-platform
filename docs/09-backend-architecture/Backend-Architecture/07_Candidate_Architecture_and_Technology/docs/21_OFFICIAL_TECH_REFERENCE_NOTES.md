# 21 — Official Technical Reference Notes (not Globiq policy approvals)

These sources were checked for technology-capability context on 2026-11-25. Published documentation and vendor recommendations do not substitute for real measurements or approval by Globiq's accountable decision-maker.

| Topic | Official reference | What it supports and what it does NOT prove |
|---|---|---|
| Django database transaction semantics | https://docs.djangoproject.com/en/5.2/topics/db/transactions/ | `atomic()` and `on_commit`; `on_commit` is not a persistent transactional outbox |
| Django migrations | https://docs.djangoproject.com/en/5.2/topics/migrations/ | Migrations management; not a substitute for schema review |
| DRF object permissions | https://www.django-rest-framework.org/api-guide/permissions/ | Object permission hooks exist; Globiq maker/rights/hold still custom |
| FastAPI SQL integration | https://fastapi.tiangolo.com/tutorial/sql-databases/ | SQLModel/SQLAlchemy integrations; no built-in Globiq domain authority |
| FastAPI background tasks | https://fastapi.tiangolo.com/tutorial/background-tasks/ | Heavy distributed work may need a separate queue/process; this is not a durable outbox guarantee |
| PostgreSQL Row Level Security | https://www.postgresql.org/docs/current/ddl-rowsecurity.html | Per-row policies with role/owner/bypass caveats; no automatic field/derived-right protection |
| Celery retry/delivery semantics | https://docs.celeryq.dev/en/stable/userguide/tasks.html | Idempotency, retry/ack principles; not exactly-once business effect |
| AWS presigned URL behavior | https://docs.aws.amazon.com/AmazonS3/latest/userguide/using-presigned-url.html | Time-limited delegated access; revocation and leakage still require explicit design |
| OWASP API1 | https://api-security.owasp.org/editions/2023/en/0xa1-broken-object-level-authorization/ | Object-level authorization threat models |
| OWASP API3 | https://api-security.owasp.org/editions/2023/en/0xa3-broken-object-property-level-authorization/ | Field/property disclosure threat models |
| AWS queue fail-fast guidance | https://docs.aws.amazon.com/wellarchitected/latest/framework/rel05-bp04.html | Backlog and failure-pressure design; does not imply Globiq should use SQS/AWS |

**Technology versions:** do not pin latest versions or assume compatibility from these background references. Select supported/reviewed versions only during the implementation spike.
