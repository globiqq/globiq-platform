# 23 — External Engineering References (Checked 2026-11-25)
These public references provide technical guidance **independent of project source policy**, and are not evidence that Globiq implements any specific security or recovery control.

| Reference | Applied narrowly to |
|---|---|
| OWASP API Security Top 10 2023, https://api-security.owasp.org/editions/2023/en/0x11-t10/ | Object-level and property-level authorization test design |
| OWASP ASVS 5.0, https://asvs.owasp.org/ | Candidate verification vocabulary and security assessment traceability |
| NIST SP 800-61r3, https://csrc.nist.gov/pubs/sp/800/61/r3/final | Incident response lifecycle and human coordination |
| PostgreSQL PITR official documentation, https://www.postgresql.org/docs/current/continuous-archiving.html | Candidate WAL/PITR approach; external blobs/keys are not restored by DB backup |
| OpenTelemetry semantic conventions, https://opentelemetry.io/docs/concepts/semantic-conventions/ | Consistent, redacted traces/metrics/log naming; no chosen vendor |
| OpenTelemetry URL attributes, https://opentelemetry.io/docs/specs/semconv/url/ | Scrub sensitive query parameters and URL components |

Do not claim OWASP certification or that exact ASVS Level has been selected. Versions and scope should be reviewed at real release gate.
