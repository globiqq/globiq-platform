# 04 — Backend Application Framework Alternatives

**Context:** Current `main` is a directory/documentation scaffold, with no runnable backend; team language competence was not verified by an executable spike. Therefore framework is **SHORTLIST / PROPOSED, not an accepted stack**.

| Candidate | Strengths in Globiq | Trade-offs / critical checks | Stage7 result |
|---|---|---|---|
| **Python Django + Django REST Framework** | Built-in mature identity/session primitives, migrations and transaction management; strong relational admin/developer tooling; same language family as OCR/AI can lower integration friction | Built-in Django/DRF permissions DO NOT encode Globiq's maker-checker, rights/holds, field-level disclosure. Need explicit domain services and object tests; async worker still separate | **LEADING PROVISIONAL CANDIDATE** |
| **Python FastAPI + SQLAlchemy/Alembic + selected auth stack** | Explicit typed OpenAPI-first endpoints; flexible dependency injection, Python compatibility and lightweight services | More decisions to assemble for auth, migrations, admin, policy, audit and task durability; FastAPI BackgroundTasks alone not a durable heavy OCR queue | **CHALLENGER for timed spike** |
| **TypeScript NestJS + TypeORM/Prisma** | Familiar to JS-oriented fullstack teams, structured DI and modular patterns | Python AI boundary requires separate runtime/contract; team comfort unknown; security and historical invariants still custom | **BENCHMARK if team capability evidence favors TS** |
| **.NET ASP.NET Core** | Strong typing, mature tooling and authorization ecosystem | More dual-stack cost if Python model team; team experience unknown | Deferred unless proven skill/deployment benefit |

## Conditional preferred path
Run a 2-framework spike: implement `ConfirmFieldReview` + `GetComparisonLifecycleSummary` + `CommitDocumentVersion` against synthetic fixtures with tenant/resource/hold/rights and race tests in **Django/DRF** and **FastAPI**; compare error rates, code review effort, testability, migration ergonomics, authz bypass surface, measured p95 on representative local load. No arbitrary target values preselected.

## Decision rule
Promote the winning stack to accepted only after actual backend owner, FE/AI/QA/DevOps reviews, executed P0 gate tests, deployment capability and package/license/security review. Framework features do not prove authorization. Never confuse an HTTP auth decorator with object/action/purpose/version/derived-field authorization.

## Official technical references
- Django architecture / transactions / migrations: https://docs.djangoproject.com/en/5.2/topics/db/transactions/ , https://docs.djangoproject.com/en/5.2/topics/migrations/
- DRF object permissions: https://www.django-rest-framework.org/api-guide/permissions/
- FastAPI SQL databases and background tasks caveat: https://fastapi.tiangolo.com/tutorial/sql-databases/ , https://fastapi.tiangolo.com/tutorial/background-tasks/
