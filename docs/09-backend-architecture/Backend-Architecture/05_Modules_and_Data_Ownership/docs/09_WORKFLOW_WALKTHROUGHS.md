# 09 — Critical End-to-End Responsibility Walkthroughs

## W1 — Synthetic first Invoice ↔ Packing List Golden Path
1. FE calls backend to open case. **BE-M03** owns creation and checks **BE-M01/M02**; case creation never depends on sourcing catalog.
2. FE requests permitted document upload. **BE-M04** stores `DocumentVersion` exact version + hash/provenance/evidence ref. The uploaded bytes are not automatically authentic or shared with any AI provider.
3. **BE-M05** checks rights via BE-M02 and references source via BE-M04, then sends a bounded extraction proposal request to **Ragab/AI Data**. Candidate response has exact version/request/pipeline refs; `AMBIGUOUS`/`UNREADABLE`/`UNAVAILABLE` survive validation; no approval generated.
4. **BE-M06** owns human review, corrects field candidate in human review evidence without mutating the source, checks Maker–Checker identity/role/rights and records version-scoped ReviewEvent + audit.
5. **BE-M07** confirms exact invoice+packing versions and lot/line scope, with qualified reviews and link confirmer independent of makers of **both** versions.
6. Contributor/Reviewer explicitly requests comparison. **BE-M08** qualifies rule/versions/rights/hold and records immutable run/outcome or `NOT_RUN`/`INCONCLUSIVE`. Scope of MATCHED is narrow, not shipment compliance.
7. **BE-M09** records any Finding and independent disposition. Closure with reason cannot mutate run outcome.
8. **BE-M02** projects detailed result only to qualified Contributor/Reviewer and lifecycle-only to qualified Viewer. AdminGrant alone cannot read protected results.

### W1 negative branches
Cross tenant → denial without enumeration. Rights unknown → affected operation held. AI fails → manual review or failed attempt with explicitly unavailable evidence; no mock disguised as real OCR. Missing unit/lot/rule or unqualified reviewer/link → no false MATCHED.

## W2 — Invoice v2, re-review and explicit re-check
- BE-M04 mints new immutable v2, preserves v1. It **does not** copy review approvals or link confirmations.
- BE-M08 determines prior dependent result is `STALE` from exact inputs/version revisions. BE-M10 separately guards `HELD` reliance where appropriate; status axes do not collapse.
- BE-M06 and BE-M07 require qualified new review/link; BE-M08 accepts a **new explicit re-check request** with new run identity and history. No event triggers automatic compare.

## W3 — Late provenance discovery
- Authorized Contributor/Reviewer submits maker evidence to BE-M04. Intake records a claim, not qualified truth.
- BE-M06 independently evaluates evidence; BE-M10 handles risk-qualified triage and authoritative protective hold, linked to affected review/link/comparison dependencies.
- Deterministic verified violations may be guarded immediately by system policy. Otherwise independent human triage qualifies risk (D1.31 is a *recommendation*).
- Existing ReviewEvent/Link/Run remain historical. BE-M10 prevents current reliance; derived read projections can reconcile later. Independent Reviewer leads requalification, no self-approval, no automatic re-check.

## W4 — Catalog browse without Trade Case
- Ragab AI/Data prepares traceable, permitted country→product→country evidence and a fictional supplier/product release candidate. Upstream source records are not Backend-owned trade data.
- BE-M11 validates provenance, source rights, fabricated-field labels and release consistency through BE-M02, then publishes a read-only synthetic catalog release snapshot.
- Mostafa frontend displays `Demo/Synthetic` list/detail; no Search API, no real offers, no verified firm claim. Trade document workflow remains independently usable.

## W5 — Membership suspend during queued work
- BE-M01 records membership change and audit. A queued request created earlier does **not** carry permanent authorization.
- The affected command/service must revalidate effective membership, resource rights, purpose and holds at protected effect. Deny without leaking other tenant resource names.

## W6 — Support/admin recovery
- BE-M01 stores restricted recovery case and immutable approved plan; two actual qualified humans independently verify/approve. `AdminGrant` alone does not confer review rights.
- If no two qualified humans exist, do not simulate them via different accounts of one person or invent universal support authority. Recovery remains blocked or manual escalation pending approved authority. No auto-grant operational role to a new recovery representative.
