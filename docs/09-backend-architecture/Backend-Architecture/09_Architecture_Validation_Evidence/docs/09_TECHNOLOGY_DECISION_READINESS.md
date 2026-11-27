# Candidate technology choices — evidence-based verdict

| Choice | Previous recommendation | Stage9 update | Decision state |
|---|---|---|---|
| Core topology | Domain-modular monolith with optional AI worker | Still strongest design hypothesis for small team and coupled trust rules; no product runtime | RECOMMENDED / UNVALIDATED |
| Framework | Django/DRF lead, FastAPI challenger | FastAPI smoke reference works; **not** comparative evidence, Django absent | OPEN — require fair spike |
| Domain DB | PostgreSQL candidate | SQLite experiments do not prove PostgreSQL/RLS/pooled tenants | RECOMMENDED / UNVALIDATED |
| Bytes | Private object storage | In-memory byte reference proved only oracle feasibility | RECOMMENDED / UNVALIDATED |
| Jobs | Durable intent/outbox; broker conditional | Local SQLite job persistence/replay demonstrated; true crash/broker behavior absent | RECOMMENDED / UNVALIDATED |
| API | HTTPS/JSON external; in-process core ports | Stage6 schemas shape-check; auth and live routes unproven | RECOMMENDED / UNVALIDATED |
| Rule engine | Versioned deterministic comparison rules | Logic not implemented on a real Domain Service; no qualified rules published | RECOMMENDED / POLICY GATED |
| Security | Object/tenant/rights + independent human review | Reference guards demonstrated; no security attestation | P0 EXECUTION GATE |
| Search | Browse-only synthetic marketplace | Out-of-scope Search remains excluded from MVP | EXISTING FOUNDER MVP DIRECTION |
| Production cloud | Simplest deployment, avoid premature broker/K8s | No cloud/cost/region selection justified | OPEN |

**Technical decision discipline:** testing only FastAPI cannot justify declaring it superior to Django. Django transaction.atomic/on_commit and FastAPI TestClient are documented capabilities, NOT Globiq acceptance evidence. PostgreSQL RLS owner/BYPASSRLS roles may bypass policies; production pooled RLS needs explicit negative tests.
