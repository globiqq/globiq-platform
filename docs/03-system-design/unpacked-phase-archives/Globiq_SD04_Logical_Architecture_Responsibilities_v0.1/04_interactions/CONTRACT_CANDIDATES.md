# Eight architecturally significant contract sketches (not APIs)
**Status:** `DRAFT / LANE A / CONDITIONAL EXPLORATION — NOT APPROVED FOR BUILD`  
**Date:** 2026-10-25 | **Decision:** Founder accepted **O2 as exploration baseline**, **O3 conditional worker study**, **O4 possible future**, NOT a deployment or product-scope authorization.  
**Source:** BA00–09 conditional; SD00–03 exploratory; selected SP-A/B/C/D and MVP `NONE`.


## IC-02 — Evidence use qualification
- **Direction/owner of contract meaning:** LM-03 proposes/requests; LM-04 owns the authoritative internal operation result, subject to external business authority.
- **Inputs (semantic, not DTO fields):** EvidenceRef; claimed principal; intended operation(read/extract/index/etc); scope; purpose; derived flags; decision-time.
- **Outputs:** Scoped allow/deny/unknown + policy version/provenance + expiry if known.
- **Failure/unknown:** Unknown/expired/revoked=>DENY; no raw content read before decision.
- **Timing, retry, concurrency and version notes:** No numeric expiry defaults; no broad cache reuse of eligibility.
- **Implementation still open:** API shape, transport, response schema, identity provider, storage, idempotency mechanism, transaction scope, service topology, ownership review.

## IC-05 — Review-to-case qualification
- **Direction/owner of contract meaning:** LM-05 proposes/requests; LM-06 owns the authoritative internal operation result, subject to external business authority.
- **Inputs (semantic, not DTO fields):** FindingRefs; context snapshot/version; rule sources; uncertainty; reviewer identity claim.
- **Outputs:** CaseEligibility candidate: Qualified / NotQualified / Indeterminate + basis.
- **Failure/unknown:** Unqualified / unknown => no business case transition.
- **Timing, retry, concurrency and version notes:** Idempotent referral key for repeated observations; not forced case.
- **Implementation still open:** API shape, transport, response schema, identity provider, storage, idempotency mechanism, transaction scope, service topology, ownership review.

## IC-10 — Action check at external effect
- **Direction/owner of contract meaning:** LM-09 proposes/requests; LM-07 owns the authoritative internal operation result, subject to external business authority.
- **Inputs (semantic, not DTO fields):** Intended action; principal; approver; grant evidence; affected resource; effect-time; context revision.
- **Outputs:** ActionEligible / Denied / Unknown + reason and time.
- **Failure/unknown:** Expired or changed grant must deny, even if queued earlier.
- **Timing, retry, concurrency and version notes:** Re-evaluate immediately before external effect.
- **Implementation still open:** API shape, transport, response schema, identity provider, storage, idempotency mechanism, transaction scope, service topology, ownership review.

## IC-11 — Independent disclosure check
- **Direction/owner of contract meaning:** LM-09 proposes/requests; LM-04 owns the authoritative internal operation result, subject to external business authority.
- **Inputs (semantic, not DTO fields):** Payload/evidence and derivatives; recipient; destination; purpose; method; effect-time.
- **Outputs:** DisclosureEligible / Denied / Unknown + qualified scope.
- **Failure/unknown:** No inferred rights from IC-10 or earlier preview.
- **Timing, retry, concurrency and version notes:** No send or attachment staging without positive gate.
- **Implementation still open:** API shape, transport, response schema, identity provider, storage, idempotency mechanism, transaction scope, service topology, ownership review.

## IC-13 — External exchange attempt ledger
- **Direction/owner of contract meaning:** LM-09 proposes/requests; Unselected channel adapter owns the authoritative internal operation result, subject to external business authority.
- **Inputs (semantic, not DTO fields):** Intent ID; outbound request reference; recipient and policy-qualified payload; correlation.
- **Outputs:** Separate attempt ID; transport observation; ambiguous result.
- **Failure/unknown:** Timeout=>OutcomeUnknown; no auto agreement/official confirmation.
- **Timing, retry, concurrency and version notes:** Retry only after external semantics and idempotency evidence.
- **Implementation still open:** API shape, transport, response schema, identity provider, storage, idempotency mechanism, transaction scope, service topology, ownership review.

## IC-14 — Response claim capture
- **Direction/owner of contract meaning:** LM-10 proposes/requests; LM-09 owns the authoritative internal operation result, subject to external business authority.
- **Inputs (semantic, not DTO fields):** Channel observation ID; claimed sender/issuer; decision class; reference; arrival time.
- **Outputs:** Qualified/unknown response evidence; provenance and effect limitations.
- **Failure/unknown:** Unverified broker claim cannot prove official act.
- **Timing, retry, concurrency and version notes:** Preserve contradictions; review case before changing disposition.
- **Implementation still open:** API shape, transport, response schema, identity provider, storage, idempotency mechanism, transaction scope, service topology, ownership review.

## IC-18 — Optional RJ01-to-RJ02 handoff
- **Direction/owner of contract meaning:** LM-11 proposes/requests; LM-02 owns the authoritative internal operation result, subject to external business authority.
- **Inputs (semantic, not DTO fields):** Selected offer ref; authorized human intent; scope/parties; eligibility; versions.
- **Outputs:** Proposed context linkage or no handoff.
- **Failure/unknown:** No discovery prerequisite, no implicit contract execution.
- **Timing, retry, concurrency and version notes:** No write into LM02 until authorized, rules validated.
- **Implementation still open:** API shape, transport, response schema, identity provider, storage, idempotency mechanism, transaction scope, service topology, ownership review.

## IC-21 — Research AI-assisted observation
- **Direction/owner of contract meaning:** LM-12 proposes/requests; LM-05 owns the authoritative internal operation result, subject to external business authority.
- **Inputs (semantic, not DTO fields):** Allowed test fixture/version; constrained task; model revision; independent oracle scope.
- **Outputs:** Proposal with evidence anchors/unknown/limitations.
- **Failure/unknown:** Prompt injection or confidence unsupported => no Passed or auto action.
- **Timing, retry, concurrency and version notes:** No real customer content without qualified rights; research only.
- **Implementation still open:** API shape, transport, response schema, identity provider, storage, idempotency mechanism, transaction scope, service topology, ownership review.
