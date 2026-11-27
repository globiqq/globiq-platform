# SP-01..SP-09 — what was actually proved

| Spike | Stage9 status | What we did | What remains blocked |
|---|---|---|---|
| **SP-01** Framework | PARTIAL | FastAPI `TestClient` reference API: allowed minimal Viewer projection, blocked guessed tenant, rejected Maker Review | No Django/DRF equivalent or real DB integration; cannot choose winner |
| **SP-02** Persistence/RLS | PARTIAL | SQLite reference transactions, rollback, person-based maker check, concurrent same-key replay | PostgreSQL FK/RLS, pooled connection tenant contamination, migrations, query plan |
| **SP-03** Private Blob | PARTIAL | In-memory binary proxy: revoked-right, wrong-tenant and digest mismatch rejected | Real object store, signed URL expiry/revocation, malware scanning and retention |
| **SP-04** Durable Jobs | PARTIAL | SQLite job survived recreating connection; duplicate candidate suppressed; wrong digest rejected | Real worker crash, lease expiry, outbox publication failure, broker comparison |
| **SP-05** AI Contract | PARTIAL | Stage6 JSON Schemas compile; all 13 example payloads validate; approval field injection rejected | OCR quality/source evidence on fixed permitted dataset, provider timeouts and revisions |
| **SP-06** Revocation/Policy | PARTIAL | Reference Maker–Checker, current right/Hold, tenant and Viewer guards | Actual production service sessions, external object/DB and independent QA |
| **SP-07** Performance | BLOCKED | No latency or capacity claim made | Representative load, p95/p99 throughput and saturation measurement |
| **SP-08** Restore | PARTIAL | Local SQLite-only audit/version/link/compare snapshot reloaded | Restore real PostgreSQL+PDF objects+Holds+Audit+jobs coherently |
| **SP-09** Cost | BLOCKED | No fabricated prices or reviewer minutes | Metered provider costs and qualified-case operating data |

**No SP-01..09 is PASS at its original Stage7 exit criterion.** `PARTIAL` records genuine limited lower-tier evidence, NOT an approved final technology choice.

Data is mirrored in `registers/SP01_SP09_VERDICTS.csv`.
