# D1 Evidence Intake, Risk Triage, Protective Hold & Requalification

**Authority:** DEC-21/22/26/27/28/29/30 ACCEPTED. DEC-31 (deterministic guard + independent human triage) **RECOMMENDED**, not explicitly founder-accepted. These are **not** automatic legal/fraud judgments.

## 1. Trust taxonomy
1. **Reporter claim** — authenticated Contributor/Reviewer can file within accessible document scope. It is an assertion, not a confirmed fact.
2. **Captured evidence** — safe storage, source/rights, fingerprint, version, exact citation/lineage, uploader, claimed maker. A safe file is not an authentic source.
3. **Qualified identity/provenance** — assessor establishes which known in-scope people uploaded or materially prepared version; unknown original *external* employee is not alone a blocker; unknown material internal preparer is.
4. **Triage risk decision** — risk relevance/credibility/materiality/dependencies; can create temporary hold without establishing whether misconduct actually occurred.
5. **Final independent requalification** — distinguishes disproved, confirmed or unresolved concern; current reliance changes are version-scoped and audited.

## 2. Actor authority partition
| Action | Authorized actor candidate | Forbidden shortcuts |
|---|---|---|
| Report new maker evidence | Contributor/Reviewer with same-tenant resource and processing rights (**accepted**) | Viewer/Admin-only, forged org/role, arbitrary cross-case document |
| Validate file shape and store quarantined evidence | Trusted system under qualified operation rights (**recommended**) | OCR automatically promotes a claim |
| Material-risk human triage | Independent active Reviewer with qualified evidence read, not implicated in affected decision (**recommended**) | Reporter controls hold scope; implicated reviewer marks own conflict as immaterial |
| Deterministic guard on proven invariant | Trusted backend policy system (**recommended**) | General AI model makes maker identity claim and issues authority |
| Final evidence determination / hold resolution | Independent qualified Reviewer (**accepted** DEC-28) | Admin-only release, self-resolution, deleting old review |
| New field review/link | Authorized independent Reviewer (**accepted** DEC-21/22) | Direct revalidation of confirmed self-review |
| New compare/recheck | Contributor or Reviewer (**accepted** DEC-23) | Automatic rerun triggered by report/hold release |

Reviewer who submitted an amendment may assess only when independent of affected makers and any self-interested decision. Whether *submitter = assessor without personal conflict* needs controlled test and reviewer-disclosure context; recommend different assessor for contentious cases, no invented mandatory 3-human process.

## 3. Triage factors — qualitative, not made-up numerical risk scores
- **R1 Linkage:** exact version, ReviewEvent or Link ID tied to the claim; a general complaint cannot change an entire case without identified scope.
- **R2 Credibility:** system-observed and identity-bound upload/maker history is stronger than unsupported user text; conflicting records remain unknown until resolved.
- **R3 Materiality:** is independence of an existing qualified Review or Link affected? Distinguish upstream issuer claims from in-platform maker conflict.
- **R4 Dependency coverage:** actual decision lineage to compare/findings; if unknown, protect the smallest auditable unknown range rather than assuming independence.
- **R5 Protection already present:** existing hold, revoked auth, invalid link, old `STALE`, blocked rights may avoid duplicate operational hold, but still audit report and decision.

| Observation | Recommended initial handling |
|---|---|
| Authenticated unsupported allegation, no qualified material nexus | Record; evidence request/assessment; no blanket hold merely because submitted |
| Credible material claim linking reviewer to source version, unresolved | Independent human risk triage; if justified, narrowly scoped protective hold before final determination |
| Qualified authoritative system evidence of same-person maker/checker violation | Deterministic effect-time deny for consequent operations, record authoritative hold/incident as needed; independent review investigates/corrects mistaken identity |
| Unknown external supplier employee only, internal maker set qualified | No automatic self-review hold for that fact alone; source authenticity/rights may remain independently open |
| Qualified source rights revoked | Block affected processing/disclosure independently of provenance; propagate relevant reliance impacts |
| Same claimant repeats same report/bytes | Deduplicate same-intent effects, preserve separately attributable inputs if legally/policy required; do not silence new evidence |

## 4. Protective hold authorization protocol
Candidate command: `ActivateProtectiveHold(triage_assessment_ref, target_scope, expected_revision)`; target scope **server derived** from qualified facts, not selected from an arbitrary array in client input.

Preconditions: actor has qualified Triage authority or backend trusted deterministic guard; same tenant and exact resource lineage; source rights; reason/evidence reference; consistent prior hold revision; no self-triage; decision policy version available. Positive result writes `Hold(ACTIVE)` + minimal required audit + cause in authoritative consistency boundary. Fan-out to dependent current read projections may occur asynchronously with durable reconciliation. All consequential protected operations query authoritative eligibility or equivalent invalidatable dependency version before effect.

A successful submission does not itself change qualified maker set, current ReviewEvent, link or comparison result. A successful protective hold blocks **reliance** on named decisions and descendants; it does not delete historical review, links, outcomes, findings or change unrelated Trade Cases.

**Important transaction limit:** no claim of a distributed transaction across all documents, workers and notifications. If the authoritative hold write fails, system must NOT claim protection active; guard must refuse unsafe new consequential effects whenever current qualification cannot be established. Distinguish failed write, unknown commit and successful write with projection delay.

## 5. Requalification protocol
1. Reviewer authorized and independent of relevant maker set, historical decision owner and any actual self-interest; active membership and evidence rights at effect.
2. Load exact evidence assessment version and current holds; inspect all material new amendments since assessment began.
3. Outcome `DISPROVED`: explain source mistake, preserve history, requalify exact current reliance if all other gates hold; no blanket erase or auto comparison.
4. Outcome `CONFIRMED`: conflicted old ReviewEvent cannot become independent. Append fresh ReviewEvent from independent Reviewer; if prior Link relied on old event or was confirmed by conflicted person, confirm a new qualified exact scope link. Preserve old link and result as history.
5. Outcome `UNRESOLVED`: hold remains for affected scope. If no other independent reviewer exists, do not fabricate qualified approval; recruit an authorized independent reviewer via existing invitation flow subject to privacy rights.
6. Multiple holds: release only hold IDs addressed by the requalification, after checking absence of other active blocks; no arbitrary `all_holds=false`.
7. Explicit Re-check requires an authorized user action even when evidence is resolved, old results remain immutable.

## 6. Dependency propagation algorithm — conceptual
```text
AssessImpact(evidence_amendment, version):
  locate affected qualified maker attribution for the exact version
  identify ReviewEvents whose reviewer independence may change
  identify Links whose confirmer maker independence changes,
    OR depend upon any impacted review decision
  identify ComparisonRuns with exact impacted versions / reviews / links
  identify dependent Findings or projections for current-reliance annotation
  set authoritative scoped hold before asynchronous fan-out when material risk qualifies
  preserve all historical outcomes, revisions and actor attributions
  if dependency completeness unknown: hold affected unknown range; never assert safe
```
Lineage should use stable references between decisions; shared Trade Case alone is insufficient evidence that two decisions depend on each other. Manual requalification must record why impact did or did not propagate.

## 7. Evidence intake security controls
- Authenticate uploader, check `submit_provenance_amendment` on exact tenant/document-version, **store rights and processing purpose**; no client `role` or `org_id` authority.
- File type/magic validation; bounded size; malware scan and safe quarantined access when deployed; no execution of embedded content, scripts, macros or model instructions. No provider upload absent distinct processing rights.
- Evidence source, fingerprint, captured_at, attribution, version, original vs transformed references and report reason; prevent undetected silent replacement.
- Distinguish claimed persons from identity-assessed persons. Duplicate emails, names or accounts are not guaranteed the same person; unresolved identity conflict holds dependent independence where material.
- New evidence must append an amendment linked to previous assessments, not silently mutate old maker records. The **qualification decision** may supersede a prior assertion while keeping immutable reasoning history.
- Audit access itself is privileged and purpose-limited; avoid raw source files or full OCR prompts in general logs. Retention and deletion requirements need competent rights/legal review; no invented durations.
- Rate-limit abusive submission channels with fairness for critical new evidence; do not convert anti-abuse classifier into authority to discard safety reports without trace.

## 8. Triage/state concurrency
- `Hold` activation must be serialized/version-checked against the decision's current qualification; use runtime data mechanism after repo inspection.
- `ResolveHold` must bind the **exact evidence_revision + hold_revision**; if another significant amendment arrives, reject stale resolution and reassess.
- A document approval or Link confirmation in progress cannot commit based on a qualification that has since become held.
- A Compare running before hold may retain a historical run record but cannot be published as currently qualified after the hold became effective.
- Old UI/cache claims have no authority. For sensitive reads, avoid a summary that wrongly implies completed/current qualification while dependency is held; do not reveal protected hold cause to Viewer.
- Unknown current authorization service or datastore availability => affected action `HOLD/UNAVAILABLE`, not allow from arbitrary cache.

## 9. Policy & operational boundary
No autonomous agentic workflow, external alerts to suppliers, automatic sharing, unconditional document certification or universal fraud findings. Triage controls integrity of internal review and derived comparisons only. External customer communication and remediation are separate future product policies and require rights checks.
