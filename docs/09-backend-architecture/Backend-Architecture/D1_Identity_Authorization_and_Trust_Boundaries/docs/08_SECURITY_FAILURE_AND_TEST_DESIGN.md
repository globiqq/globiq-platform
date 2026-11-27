# D1 Security, Abuse, Concurrency and Verification Design

**Status:** candidate test catalog; **zero tests represented as executed**. Aya owns execution evidence with actual integrated app/repository. SD07 lists 24 prior threat/test cases but those were specifications, not run results. Test IDs in this package are new D1-specific candidates, not a claim of closing SD07's 24 tests.

## 1. Threat model and countermeasures
| Asset / threat | Threat scenario | Required defense | Verification |
|---|---|---|---|
| Org isolation / BOLA | User changes `case_id`, `comparison_id`, `document_version_id` or `hold_id` to another org | Server-resolved object tenancy and action rights on every query/command | Rejected cross-tenant reads/writes, no existence clue |
| Privilege escalation | Client sends `role=reviewer`/`is_admin=true` | Trusted session identity + current membership/grants | Client forged claims do not expand rights |
| Self-review | Same human uses new membership/account to approve maker version | Stable person identity qualification, maker provenance and hold on uncertain mapping | Same-person deny, unknown hold |
| Link laundering | Reviewer who made PL confirms invoice↔PL scope | Compare maker sets of *both* exact versions | Deny even if Invoice review qualifies |
| AI confusion | `COMPLETED` or high confidence treated as human approval/compliance | Explicit human ReviewEvent and qualified link; separate processing/review states | No `VERIFIED` UI/API summary |
| Version laundering | Review v1 carried to v2; stale result marked current | Version-bound approvals, link requalification, dependency freshness | v2 cannot inherit, explicit recheck |
| Summary leakage | Viewer obtains diff/counters/supplier values via DTO/list/cache/notification | Server allowlist projection + derivative rights on every surface | Schema/no-forbidden-keys tests |
| Evidence exfiltration | Detail response contains unguarded source URL | Resource-specific evidence/download authorization, expiry/revocation-aware access | URL not reusable beyond rights |
| Report spamming | Reporter files many bad allegations to block all Reviews | Risk-qualified triage, bounded scope, dedup; preserve legitimate new safety reports | No auto org-wide hold on weak claim |
| Conflicted triage | Original reviewer rules own evidence immaterial | Independent Reviewer requirement, self-conflict guard | deny/hold self-assessment |
| Hold propagation delay | Worker delayed; cached comparison shown qualified | Authoritative hold/eligibility at effect and protected read, projection staleness | Fail-closed on stale security state |
| Recovery collusion | Same person two accounts approves plan | Human-person independence & current org authority proof | duplicate-person deny |
| Last-admin lockout | Ordinary admin removes last admin, or restores compromised grant | Last-admin invariant, separate containment/recovery | normal action blocked |
| Untrusted documents | Supplier PDF embeds agent instructions/macros | Sandbox safe parsing, no instruction execution, rights check before external processing | prompt injection/file fuzz tests |
| Data/rights drift | Source license revoked while async extraction queued | Recheck processing/recipient rights at actual effect | no transfer after revoke |
| Audit tampering | Unrecorded approval/hold, raw invoice in logs | atomic mandatory audit for authoritative effects, separate diagnostic logs, rights for audit readers | transactional failure tests and log scan |
| Duplicate/reordered effects | Retry sends duplicate approval/recheck/recovery | intent-scoped idempotency + current-state compare/reconcile | same-key replay vs new-intent |

## 2. Effect-time security matrix
| Event order | Expected system observable outcome |
|---|---|
| T1 open review page, T2 Reviewer suspended, T3 confirm review | T3 blocked; older HTML has no authority |
| T1 start link confirm, T2 new maker amendment qualifies, T3 commit | T3 fails revision/independence check or records held, no invalid qualified confirmation |
| T1 compare starts v1, T2 v2 uploaded, T3 result commits | Result tied to v1, freshness evaluated correctly; no v2 misattribution |
| T1 hold committed, T2 propagation worker offline, T3 read detail/current effect | T3 checks authoritative hold and cannot claim current qualified reliance |
| T1 recovery plan verified, T2 membership target changes, T3 approver executes | Deny/re-verify exact plan, no silent alteration |
| T1 consent/rights valid at enqueue, T2 revoked, T3 send to external AI | No external transfer at T3 |
| T1 hold resolution prepared, T2 new evidence arrives, T3 resolve | Stale assessment rejected; requalification required |
| T1 compare request times out, T2 commit succeeded, T3 retry same key | Returns reconciled same result, no duplicate run |
| T1 compare rechecked with new explicit intent, T2 same content | New run allowed when qualified; previous run history unchanged |

## 3. Evidence qualification tests
Use synthetic evidence with independently known oracle and distinguish:
- **Observed** maker session event from source system vs **declared** preparer vs **inferred** AI maker name.
- Exact version fingerprint; old revision is not evidence for new version without applicability.
- Cross-org evidence reference or unavailable source file must not escape in errors.
- Unknown original employee at foreign supplier is not **by itself** a maker conflict; unknown internal preparer is.
- A person may be uploaded_by and reviewer under different account; same stable human must deny.
- Unknown same-person linkage must not be counted as proven independent; no accusation claimed unless evidence qualifies.
- Corrections to AI FieldCandidate by independent Reviewer do not change source-version maker; modifications of source content create new version/maker.
- Conflicted reviewer can submit explanatory evidence under ordinary rules but cannot qualify self, lift hold or hide old report.

## 4. State and response oracles
- `processing=COMPLETED` **not** `review=APPROVED`.
- `comparison_outcome=MATCHED` refers to scoped qualified rule result, **not** whole shipment verified/compliant.
- `finding_disposition=CLOSED_WITH_REASON` **not** rewrite outcome.
- `freshness=STALE` distinct from `current_reliance=HELD`; both can coexist.
- Viewer can see only qualified minimal execution/freshness; no outcome/count/values/IDs/evidence; if protected state is withheld, never invent success.
- Same PO/Case alone does not confirm version+scope link.
- `source_rights=UNKNOWN` never lets a derivative read/export proceed; safe private investigation may still be possible.

## 5. Reliability contracts (candidate)
**Authorization/DB outage:** affected protected effect fails closed or enters `HOLD/UNAVAILABLE` without granting access from unverifiable cache; unrelated browseable synthetic catalog may still operate if independent and safe.

**In-flight file intake failure:** quarantined/unqualified files not passed to OCR provider; orphan metadata reconciled based on actual store semantics, no false `COMPLETED`.

**Extraction timeout:** status `UNKNOWN/FAILED` with retry/reconcile only per actual provider semantics; no fabricated evidence source.

**Idempotency:** same principal+action+resource+intent+key, replay result after uncertain commit; new genuine re-check uses new key. Revoke/hold checks still re-evaluated on return of protected result.

**Audit:** authoritative state and minimum required audit facts consistent; diagnostic logs are not audit trail. Audit operational reading/access needs separate policy, sensitive metadata minimized.

**Monitoring:** metrics for denied cross-org attempts, held qualification, hold propagation lag, repeated conflict submissions, duplicate prevented, authorization unknown, incident resolution. Do not log raw invoice or full prompt to global telemetry.

**Bounded risk:** numbers for request rate/latency/retention/SLO are TBD; do not invent targets. After source and repo inventory, define measurable quality scenarios.

## 6. Test execution protocol for QA
For every test: source decision reference, fixture identity, actor/role/org/state, command/query, expected authorization, actual status/payload, DB/audit event check, evidence of execution (run ID/commit/build), owner, severity, result (PASS/FAIL/BLOCKED/NOT_RUN), date, issue. Static documentation checks never convert `NOT_RUN` to `PASS`.

### P0 high-risk smoke matrix
1. Same-org Contributor synthetic upload; other-org `id` replay denied.
2. Reviewer field approval with independent maker vs same maker; admin-only/Viewer denial.
3. Exact-version and lot link; confirmer maker of either input fails.
4. Compare from Contributor and Reviewer; Viewer denied; unqualified rule/lot gives no false MATCHED.
5. v2 append causes dependent stale, v2 no inherited review, no auto recheck.
6. Maker amendment submitted without maker set mutation; false report no blanket hold.
7. Credible material risk yields independently scoped hold; deterministic proven self-conflict blocks.
8. Held result preserves historic outcome and does not appear qualified; viewer cannot read outcome or counts.
9. Independent resolution with new evidence; conflicted assessor/self-release denied.
10. Last-admin and recovery two-human independent plan; no self-role change.
11. Rights revoked while async job pending: protected effect denied.
12. Audit commit failures, duplicate commands, timeout unknown and worker delay are reconciled safely.

## 7. Explicit exclusions
No real malware scan execution, penetration test, red-team result, credential provider integration, current risk score, quantitative load test or production incident response certification is established in this design pack. Use Aya/Samar actual evidence before claiming any of those.
