# Handoff, RACI and exception channels

**Role assignments are proposals** until team availability, permissions and named reviewers are confirmed.

| Responsibility | Accountable decision role | Responsible proposed role | Independent verification or seam |
|---|---|---|---|
| Overall Backend implementation order and protected approval | Founder / Backend Lead | Backend engineer with scoped coding agent | Aya QA + eligible independent human specialist |
| Domain state, SQL, API, rights and audit | Backend Lead | Backend engineering | Independent security/DB review for high-risk changes |
| AI/OCR data interface only | Backend Lead for stored authoritative state | Backend + Ragab AI/Data for evidence candidates | Ragab + QA contract validation; no AI auto approval |
| Marketplace read API | Backend Lead | Backend; Ragab/Data supplying synthetic release candidates | Rights/provenance reviewer + QA |
| FE consumer contract | Backend API owner | Backend + Mostafa for client handshake | Mostafa accepts DTO compatibility; FE coding out of scope |
| Actual Backend P0 evidence | QA authority | Aya / QA | Backend peer + security/DB reviewer when required |
| Backend CI, test DB, storage, restore rehearsal | Founder Backend Lead for acceptance | Samar / DevOps | Aya QA + competent Backend reviewer |
| Policy, real-data rights, rule publication, emergency admin | Actual qualified founder/business/rightsholder | Only following separate decision | Relevant independent human(s), never an AI agent |

## Change and escalation tiers
- **L0** routine bounded code within approved task, after accepted dependencies: implement and test under task owner.
- **L1** discovered source mismatch, interface or DB migration tradeoff: stop affected task; record proposed ADR/impact, Backend Lead/QA review.
- **L2** changing a D1 invariant/rights/hold/maker-checker rule, framework, provider egress, real-data license: stop protected effect, get qualified authority and update trace.
- **L3** actual suspected security exposure, secrets or cross-tenant disclosure: contain, rotate if necessary, escalate private incident path; no public PR with sensitive data.

## Independence rule
If the Founder wrote a sensitive PR, the Founder does not count as independent reviewer. A second technically capable eligible **human** is needed. When unavailable: `BLOCKED_REVIEWER`. Agent review or admin grant are not replacements.

## Handoff artifacts to request at each milestone
`WP dashboard + all source/test/ADR deltas + completed PR and CI evidence + negative-path results + unresolved decisions + environment and permissions record + next milestone readiness`. All current fields are planned, **not completed**.
