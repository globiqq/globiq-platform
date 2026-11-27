# 18 — Risks, Open Gates, Assumptions and Triggered Decisions

## Non-negotiable authority gates
| Gate | Status | Trigger | Competent approver |
|---|---|---|---|
| BG-01 real files/provider egress/retention/region | BLOCKED | Before first customer file or external processing | Founder + customer/source rights holder + security/legal where applicable |
| BG-02 reviewer org-wide access to customer data | OPEN; synthetic-only policy applies | Real customer confidentiality design | Founder + affected customers/competent reviewer |
| BG-03 finding closure reason/actor | BLOCKED mutation | Before activation of Finding disposition | Founder + competent trade subject matter owner |
| BG-04 comparison rule author/publisher | BLOCKED commercial use | Before publishing qualified rule | Founder + competent trade subject matter owner |
| BG-05 dual-human emergency recovery actors | BLOCKED execution | Before real recovery plan | Founder + organization authority + two qualified humans |
| BG-06 demo catalog source/right holder | BLOCKED public release unless qualified | Before published synthetic release | Dataset/right holder + Founder |
| TG-01 Django vs FastAPI, DB/RLS details | PROPOSED | SP-01/02/06 executable comparison | Backend/QA |
| TG-02 OCR job broker/provider | PROPOSED | SP-04/05 tests/cost/rights | Backend + Ragab + Samar |
| TG-03 SLO/RTO/RPO/budget/region | TBD | Actual measurement + business tolerance | Founder + Samar; rights holder if data locality relevant |

## Stage8 specific unresolved questions
- Severity policy and on-call schedule (can write candidate runbooks; cannot promise 24×7 staff).
- Legal/contractual retention of originals/backups/audit, data-subject response and third-party log processor access (rights approval pending).
- Password/session/MFA/OIDC vendor; encryption/key-management vendor and key lifecycle; provider-resident region.
- Log PII retention and on-call incident disclosure protocols; trade-case dispute escalation domain owner.

## Safe provisional engineering posture
No permissive defaults for unknowns. Use fully synthetic authorized fixtures, no real provider egress, no production SLA claims, no emergency admin bypass and no approved commercial result/closure claims. High/unknown residual risk keeps affected protected effect held.
