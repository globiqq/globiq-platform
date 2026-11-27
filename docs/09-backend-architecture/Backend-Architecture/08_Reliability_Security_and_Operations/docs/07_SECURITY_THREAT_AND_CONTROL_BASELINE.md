# 07 — Threat Model, Prevent/Detect/Recover Controls

## Threat actors/assets/trust crossings
- Browser, invited member, compromised Admin session, malicious uploader, spoofed worker/callback, untrusted AI provider, compromised CI secret, wrong-tenant read joins, backup/incident responders.
- Protected assets: original invoices, packing lists and evidence, tenant identity, supplier facts, maker/reviewer identity, review/link/comparison decisions, holds, audit, private token/secret, synthetic catalog claim provenance.
- Crossing: browser→API, Org A→Org B, upload→OCR model, app→blob store, backend→job/AI provider, worker→result commit, privileged operator→restore/backups, system→logs/metrics/alerts.

## Control matrix (candidates; effectiveness untested)
| Threat ID | Failure/attack | Prevention | Detection | Containment and recovery |
|---|---|---|---|---|
| TH-01 | IDOR / cross-tenant read and join | Server-side object+tenant+purpose checks, tenant-qualified FK; optional tested RLS | Cross-tenant negative suite, anomalous denial patterns (redacted) | Revoke sessions, block affected route, incident review |
| TH-02 | Property-level leak in Viewer summary | Explicit allowlist projection, never serialize detail then hide | Schema-based negative responses and snapshot diff | Fix projection; assess past disclosure |
| TH-03 | Maker self-approval under alternate membership | Stable person identity binding, role+provenance revision check at effect | Self-approval denial audit and QA adversarial cases | Hold affected reliance, independent requalification |
| TH-04 | Late hold not propagated before compare | Authoritative hold guard at effect, only async materialized projections | Held-dependency vs current-view mismatch signal | Stop consequential effect, rebuild dependent views |
| TH-05 | Signed download URL still valid after revocation | Prefer backend-mediated confidential reads or proven short-lived revocation-compatible delivery; no public object ACL | Synthetic revoke-download probe | Invalidate eligible signed paths, rotate exposed credentials, assess exposure |
| TH-06 | Prompt injection in document | Treat PDF/OCR text as untrusted data; AI no privileged direct tool rights | Adversarial OCR fixture and denied tool calls | Quarantine artifact/model attempt, inspect scope |
| TH-07 | Data egress/provider rights violation | Rights check per read/store/derive/model/share; provider allowlist and deny until authorized | Egress allowlist logs without content, permission assertions | Disable provider integration, rights incident response |
| TH-08 | Worker forged completion / wrong version | Worker identity, scoped job token, attempt+version+digest+policy match | Invalid result counter and audit | Reject/quarantine, rotate worker secret |
| TH-09 | Audit tamper/missing protected transition | Transactionally coupled mandatory audit, restricted write access, integrity checks | Missing reference/sequence/checkpoint | Block affected mutations, recover and reconcile |
| TH-10 | Secret/token in logs or CI | Secrets manager/CI scoped credentials, log-redaction, commit scanning | Secret scan/telemetry audit | Revoke and rotate, expire tokens, investigate access |
| TH-11 | Upload malware/zip bomb/oversize | Type/size/scan/quarantine/CPU page caps, safe PDF parsing | Upload failure categorization and resource saturation | Isolate worker and clean staged blobs safely |
| TH-12 | API replay/force role change | Idempotency key binding, CSRF controls for cookies, transaction guard, reauth for sensitive role changes | Duplicates/rejected key reuse, actor audit | Revoke compromised principal, restore qualified state |
| TH-13 | Noisy tenant/abuse cost storm | Per-tenant and global budgets, bounded worker concurrency, quotas, backpressure | Queue age, retry amplification, provider spend | Throttle expensive work; unaffected tenants served |
| TH-14 | Backup stolen or inconsistent restore | Encrypted private backup, minimal access, restore digest+tenant check | Restore drill evidence, access audit | Isolate restore, rotate keys, legal/rights incident assessment |
| TH-15 | Supplier/demo provenance misrepresented | Release version, source lineage, explicit fictional labels, no synthetic→real claims | Catalog release qualification checks | Roll back release; preserve historic pointer/audit |
| TH-16 | Unauthorized emergency admin bypass | Dual qualified humans, exact immutable recovery plan, no all-powerful superuser | Recovery attempt and approval audit | Block live execution until named qualified operators |

## Control implementation principles
- Defense in depth, **deny on unknown** where consequential rights/authorization are required; unrelated permitted actions continue.
- Security log isn't a substitute for enforcement; alerts do not enforce a hold.
- Every new integration and field projection adds testable object/property authorization points.
- No automatic escalation to Admin privilege during errors; no AI summary as evidence of permission.
- No actual pentest, certification, controls or vulnerability scan execution claimed by this document.

## External references are guidance, not Globiq evidence
OWASP API Security Top 10 2023: https://api-security.owasp.org/editions/2023/en/0x11-t10/ ; OWASP ASVS 5.0: https://asvs.owasp.org/ ; NIST SP 800-61r3: https://csrc.nist.gov/pubs/sp/800/61/r3/final .
