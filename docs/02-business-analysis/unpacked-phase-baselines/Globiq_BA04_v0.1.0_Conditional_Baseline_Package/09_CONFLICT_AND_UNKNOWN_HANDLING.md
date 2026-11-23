# BA-04.9 — Conflict & Unknown Decision Handling

## 1. Conservative decision semantics

An unresolved fact is **not false**, and an unverified entitlement is **not permitted**. The same term `Unknown` needs *decision-specific meaning*, not a universal deny label. No risk score, latest-upload precedence, technical-admin override or hidden default is authorized. Separate true prohibition from unknown evidence. A rule valid in one country/commodity/contract stage may not apply to another; applicability must be established.

| Known decision state | Consequence |
| --- | --- |
| Evidence insufficient | No definitive proof of target claim; ask for missing source/qualified review |
| Source authentic but out of scope | Do not use as proof for this lot/time/obligation |
| Entitlement unverified | Do not disclose or act consequentially until competence shown |
| Affirmatively prohibited | Do not override via local preference or admin access |
| Actual parties dispute fact/effect | Preserve attributable independent claims; escalate competent interpretation |
| Policy source/version conflicted | Do not guess priority across laws/contracts; seek qualified owner |
| Administrative closure allowed by applicable policy | Keep unresolved business outcome and residual responsibility visible |


## 2. Conflict register

| Conflict | Scenario | Candidate handling | Owner / blocked decision |
| --- | --- | --- | --- |
| CF-01 | Two competing commercial amendment revisions | Compare versions, authority, effectivity and scope; do not choose latest automatically | Commercial/Contract owner; BA04-OD-01;BA04-OD-08 |
| CF-02 | Weak evidence; credible important potential consequence | Keep impact potential and evidence uncertainty distinct; qualified case when policy supports | Materiality/Case policy owner; BA04-OD-02;BA04-OD-03 |
| CF-03 | Comparable mismatch but no materiality rule | Do not invent threshold; request competent policy review | Materiality policy owner; BA04-OD-03 |
| CF-04 | Action eligible but disclosure unproven/denied | Hold disclosure only; permit lawful internal work if independent | Disclosure rights owner; BA04-OD-06 |
| CF-05 | Internal standing grant collides with possible external restriction | Check actual source and competent jurisdiction/contract applicability | Legal/rights/policy owner; BA04-OD-06;BA04-OD-07 |
| CF-06 | Supplier claims importer accepted change, importer disputes | Record separate claim, proof, authority and case disposition | Commercial authority; BA04-OD-08 |
| CF-07 | Competent external decision purported to bind a party | Validate source, competence, scope, effect without platform arbitration | External/legal competent authority; BA04-OD-08 |
| CF-08 | No-response after purported deadline | Check delivery, timer source, applicable silence rule; do not assume acceptance | Contract/process authority; BA04-OD-09 |
| CF-09 | Case administratively closed while business issue unresolved | Retain both axes, closure basis, residual owner and truthful metrics | Case process owner; BA04-OD-10 |
| CF-10 | New evidence contradicts earlier closed decision | Preserve time-of-decision evidence; reassess current impact and reopen as permitted | Relevant decision owner; BA04-OD-10 |


## 3. Handling protocol (candidate)

**Identify** the fact, rule or action in question → **capture** issuer, source, version, applicable transaction/jurisdiction/stage, evidence scope, effective period and owner claim → **check** competence and whether sources actually share the same applicability → **hold the specific consequential decision** if unresolved → **route** to proper authority → **record** decision, rationale, exact affected items and historical basis → **reassess** when relevant new evidence appears. This is not a worldwide legal precedence hierarchy.

## 4. Boundary examples

- A **known invalid** shipment comparator is not the same as a **missing** comparator.
- A document **uploaded without publishing rights** may be authentic and sufficient for an internal purpose, while outward use is blocked.
- A supplier's `Approved` claim is a fact about the supplier's message, not independently importer binding.
- A competence conflict between commercial and policy authorities is not settled by the most senior IT user.
- Silence after an unproven delivery is not partner non-response; even proven non-response creates no blanket acceptance.
- A past authorized action is evaluated with historical authority; revocation affects future/in-flight use as the rule requires.
- A scoped regulator confirmation may be relevant, but does not prove cargo physical quality or settle every commercial claim.

## 5. Security/AI implications (handoff only)

Treat documents and supplier responses as untrusted input, including prompt-injection instructions. Do not let document content change rule owners, recipient lists, grants or agent permissions. The BA models demand auditable, explainable unsupported-inference prevention; AI architecture, security controls and actual acceptance tests are deliberately outside BA-04.
