# Responsibility, decision rights & human review

**RACI rule:** one accountable human for each Backend task. Assignments below are *role proposals*, not evidence that individuals have access, capacity or signed responsibilities.

| Area | Accountable (A) | Responsible (R) | Consulted / independent review (C) | Informed (I) |
|---|---|---|---|---|
| Backend work packet acceptance | Founder/Backend Lead | Assigned Backend engineer + scoped coding agent | Aya QA + independent technical reviewer | FE/AI at seam changes |
| D1 authorization, tenancy, holds | Founder / authorized domain owner | Backend engineer; agent drafts/tests | Aya QA + independent security/domain reviewer | AI/FE as affected |
| Framework and ADR choice | Founder / architecture decision authority | Backend spike engineer | Aya QA + DevOps and peer reviewer | Full team |
| PostgreSQL, DB migrations and rollback | Founder/Backend Lead | Backend engineer + Samar staging infra | Aya QA + independent DB-capable reviewer | FE/AI |
| AI candidate/worker interface | Founder/Backend Lead (authoritative state) | Backend engineer; Ragab contract/fixture supplier | Ragab + Aya QA | Mostafa |
| Synthetic catalog qualifying API | Founder/Backend Lead | Backend engineer; AI/Data supplies candidate dataset | Ragab provenance + Aya QA | FE |
| FE contract delivery | Backend API owner (server-side obligations) | Backend engineer; Mostafa client integration | Mostafa + Aya QA | Founder |
| Backend P0 tests & evidence | Aya / QA for verification integrity | QA engineer; agent drafts tests | Backend peer; security specialist if relevant | Founder |
| CI, test DB and recovery rehearsal | Founder/Backend Lead for release | Samar / DevOps | Aya QA + Backend | Team |
| Real customer rights, live provider egress, commercial rules/closure | **Actual authorized founder/business/rightsholder** | Only upon separate permission | Legal/domain/QA/DevOps where relevant | Team |

## Independent review conflicts
1. AI 'review agent' cannot count as an independent human approver or maker-checker actor.
2. If founder wrote PR, another **eligible human** must review protected policy/migrations; QA testing alone does not constitute a second domain approval if expertise/authorization insufficient.
3. If owner is unavailable, record `BLOCKED_REVIEWER`, no auto-accept and no bypass by administrative grant.
4. Human review must confirm sources, current scope, actual tests, DB migration risk and backward compatibility.
5. `CODEOWNERS` is routing only until real GitHub review/branch enforcement verified; if protection unavailable, human-controlled merge is mandatory and documented; no automatic merges.
