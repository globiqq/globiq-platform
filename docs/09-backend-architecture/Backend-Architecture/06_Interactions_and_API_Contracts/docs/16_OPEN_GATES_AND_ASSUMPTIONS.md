# 16 — Open Gates, Risk & Unknown Register

| Gate | Severity | Issue | Safe current posture | Who resolves | Stage/trigger |
|---|---|---|---|---|---|
| S6-G01 | BLOCKS REAL-DATA | Document/customer data read/use/retention/provider/disclosure rights missing | Synthetic/permitted only; no external provider egress on unknown rights | Actual rights/competent authority, Founder | Real-pilot onboarding |
| S6-G02 | BLOCKS REAL-PILOT | Org-wide Reviewer access D1.10 may violate specific customer-case confidentiality | Accepted for synthetic org MVP; reassess before real customer use | Founder + customer rights owners | Real pilot |
| S6-G03 | BLOCKS RECOVERY | Names, identity assurance and org authority of independent Recovery verifier/approver not qualified | No operational emergency recovery execution | Founder + competent organization authority | Real admin recovery |
| S6-G04 | BLOCKS RULE PUBLISH | Who authors/qualifies ComparisonRuleVersion? | Demo-only qualified rules or NOT_RUN; no blanket compliance claim | Founder + competent trade subject-matter owner | Compare rule enablement |
| S6-G05 | BLOCKS FINDING CLOSURE | Who can close Findings and what constitutes authorized disposition? | No executable closure mutation; proposals only | Founder + competent trade authority | Finding API activation |
| S6-G06 | BLOCKS FILE EXPORT | Original document download/export/external sharing rights | Default deny, controlled internal views for qualified role only | Rights owners + Founder | File download/export exposure |
| S6-G07 | BLOCKS CATALOG PUBLISH | Source dataset license/derivative/publication rights, and real- vs synthetic-origin controls | Publish manual fixture only where clearly labeled and approved; no real derived claims | Ragab + rights owner + Backend | Catalog release |
| S6-G08 | BUILD CONTRACT REVIEW | FE representation of `HELD/UNKNOWN` without leakage | Neutral restricted state, no outcome or counts in Viewer | Mostafa+Founder+Aya | FE contract freeze |
| S6-G09 | BUILD CONTRACT REVIEW | Exact per-family/subtype field profiles for 15 families | Only qualified Invoice/PL vertical slice; others `NOT_YET_QUALIFIED` | Ragab+Founder+subject matter | Family activation |
| S6-G10 | TECH DESIGN | HTTP route/status mapping, auth protocol, DB/persistence, queue, API transport | Technology-neutral operation contracts | Founder+Samar+team | Stage7/11 |
| S6-G11 | TECH DESIGN | Numerical timeout/retries/latency/volume/token-cost budgets not measured | `TBD`; failure cases documented, no fabricated SLAs | Backend+AI+Samar+Aya | Pilot workload evidence |
| S6-G12 | BUILD CONTRACT REVIEW | Exact role who can create case, see candidate fields, propose correction | Per-resource deny until policy confirmed, no privilege broadening | Founder+Backend | Contract freeze |
| S6-G13 | BUILD SECURITY | Evidence processing/rendering and signed URL revocation implementation | No unguarded source URLs in DTO, backend-scoped access only | Backend+Samar+QA | Stage8/11 |
| S6-G14 | BUILD CONTRACT REVIEW | Triage action executor: deterministic guard + human triage DEC-31 only recommended | Use trusted guard for provable violations but require owner review before formal freeze | Founder+Backend+Aya | Hold workflow build |

## Three urgent founder decisions (defer until their gate)
1. **Real data/privacy**: customer-specific access scope, actual OCR/LLM/retention/sharing rights.
2. **Human authority**: which qualified role may close Findings and publish trade comparison rules; can remain disabled on synthetic preview.
3. **Emergency recovery**: two independent actual people and verifiable organization authority. Do not invent their identities.

These do not block further design Stage7 for a synthetic vertical slice. Do not imply they are approved by silence.
