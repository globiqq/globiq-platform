# 13 — Privacy, AuthZ, Field Disclosure & Boundary Threats

## Principal threats
- BOLA/IDOR: guessing `trade_case_id`, `document_version_id`, `evidence_id`, `comparison_id` across tenants.
- BFLA: Contributor tries Reviewer approval, Viewer tries result detail, admin-only exercises document rights.
- Confidentiality inference via list counts, pagination, notifications, cache keys, errors or summary status.
- AI prompt injection or malicious PDF requests authority. AI text remains untrusted data, no instructions.
- Stale authorization/rights reused by queued jobs or pre-signed URLs.
- Cross-owner raw table write or duplicate business authority.
- Catalog misleading as real supplier or unlicensed derivative.
- Recovery authority bypass via duplicate person accounts or unverified organization representative.

## Countermeasures candidate
| Boundary | Enforcement |
|---|---|
| Entry | Trusted authentication; explicit allowlists; file size/type/virus scan policy; rate limiting without hiding serious evidence |
| Resource | Tenant and object/resource relationship at every protected dereference; don't reveal hidden existence |
| Action | Separate `submit`, `approve`, `link`, `compare`, `read_detail`, `read_summary`, `read_evidence`, `export`, `triage`, `resolve` |
| Rights | Purpose/recipient/derivative/source checks; UNKNOWN, revoked, expired ⇒ no affected disclosure or processing |
| AI | Content handle scoped, time-bound, request-bound; output is proposal; evidence source ref must match version |
| Human review | Maker–Checker stable-person independence, exact version, provenance revisions, current holds |
| Async | Effect-time revalidation for newly applied holds, role changes and rights revocations |
| Output | Viewer allowlist DTO; never `details` hidden by CSS; no raw supplier data in logs |
| Audit | Minimal refs to decision+actor+scope+policy revision; immutable evidence pointers not copies of raw PDFs |
| Cache | Partition per tenant/purpose/projection+policy revision or avoid shared sensitive cache, re-evaluate revocation |

## Viewer Minimal Lifecycle example
Allowed **when** case existence and both derived states qualified:
```json
{"representation":"LIFECYCLE_SUMMARY","comparison":{"execution_state":"COMPLETED","freshness":"STALE"}}
```
Forbidden in same representation: outcome, difference/count, party names, invoice/packing values, evidence refs, raw pages, link or document version identifiers, confidence claims, supplier verification claims. Do not expose a qualified-looking success on hold; neutral restricted/unavailable state must be defined with FE/rights owner without leaking why.

## Data sensitivity gates
Current Synthetic MVP may use explicitly authored fixtures and permitted noncustomer samples only. Real docs require actual source holder use/retention/provider/transformation/disclosure rights and confidentiality review. External OCR/LLM data egress blocked unless approved; audit/trace redaction mandatory.
