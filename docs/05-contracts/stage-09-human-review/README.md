# Stage 09 — Human Review: architecture and Backend integration (planning package)

**Status: PLANNING ONLY — for Founder review. No implementation, no product-behavior change, no Backend API, schema, migration, policy or ledger entry is introduced by this package. Nothing in it is a verification, approval or risk acceptance.** Stage 09 implementation requires an explicit Founder GO per package.

## Baseline and scope
* **Integration baseline:** `main` at `a0d33c0` (PR #77 merged), locally fast-forwarded from `origin/main`. **Not in the baseline:** Draft PR #76 (WP-M4-02 explicit recheck) and Draft PR #32.
* **Pipeline:** `Document Upload → NLP Stages 01–07 → Comparison Stage 08 → Human Review Stage 09`. Stage 08 (`cmp-0.1`) was **not modified**; its known limitations are recorded, not fixed.
* **All evidence is synthetic.** The Backend review spine passed disposable-PostgreSQL product tests under fixtures (M3 closed with limitations, synthetic engineering only); it is not a production system.

## The finding that shapes everything
**The Backend already owns the human review lifecycle** (field review O20/O21 → independent link O22 → Backend-computed comparison O23 → immutable Finding O27/O28; holds O35, freshness O36, recipient-safe reads O25/O26, atomic audit O41). Stage 09 therefore **connects and exposes** that lifecycle; it does not create a second review system. Finding disposition (O29/O30) is **`BLOCKED_POLICY`** (`WP-G-01`).

## Recommended architecture (one line each)
1. Stage 08 `cmp-0.1` enters the Backend as a **non-authoritative advisory artifact** bound to exact versions; it never becomes a `ComparisonRun` or `Finding`, never grants approval, never verifies a relationship.
2. The Backend keeps computing its own comparison from **human-reviewed** values under its own rule; freshness, reliance and disposition stay independent axes.
3. Build **read paths first** (typed DTO routes over existing operations), then **one** new protected write (the advisory record), then the UI; NLP ingress and evidence dereference follow the M5 contracts; extensions and disposition stay behind their policy gates.

## Documents
| File | Purpose |
|---|---|
| [`CURRENT_BACKEND_CAPABILITIES.md`](CURRENT_BACKEND_CAPABILITIES.md) | what exists in code, what is only documented, what is not supported, synthetic vs product |
| [`STAGE08_TO_BACKEND_CONTRACT_MAPPING.md`](STAGE08_TO_BACKEND_CONTRACT_MAPPING.md) | `cmp-0.1` ↔ Backend identity, outcomes, evidence, provenance; the IP03 worked example; the report inconsistency |
| [`HUMAN_REVIEW_ARCHITECTURE.md`](HUMAN_REVIEW_ARCHITECTURE.md) | boundaries, diagrams, reuse analysis, options, risks |
| [`HUMAN_REVIEW_WORKFLOW.md`](HUMAN_REVIEW_WORKFLOW.md) | the twelve capabilities mapped to existing operations; reviewer journey; IP03 walkthrough |
| [`REVIEW_STATES_AND_TRANSITIONS.md`](REVIEW_STATES_AND_TRANSITIONS.md) | existing states, derived (not stored) workflow position, no new state |
| [`AUTHORIZATION_AND_AUDIT.md`](AUTHORIZATION_AND_AUDIT.md) | reused authorization model, proposed protected writes (FLV-7), audit rules, policy gates |
| [`DOCUMENT_VERSION_AND_FRESHNESS.md`](DOCUMENT_VERSION_AND_FRESHNESS.md) | versions, staleness, no inheritance, recheck |
| [`INTEGRATION_GAP_ANALYSIS.md`](INTEGRATION_GAP_ANALYSIS.md) | every requirement classified: reusable / adapt / missing / policy-blocked / contract-blocked |
| [`IMPLEMENTATION_PLAN.md`](IMPLEMENTATION_PLAN.md) | proposed work packages, order, dependencies, file-change proposal, risks |
| [`TEST_AND_ACCEPTANCE_PLAN.md`](TEST_AND_ACCEPTANCE_PLAN.md) | automated and manual plan, P0 negative paths, acceptance per package |
| [`OPEN_DECISIONS.md`](OPEN_DECISIONS.md) | decisions the Founder must take |

## Boundaries restated
NLP 01–07: processing, extraction, interpretation, evidence. Stage 08: deterministic findings, no approval. Stage 09 / Backend: the human workflow under the **existing** authority model. The Backend does not blindly trust AI results; Stage 08 never overwrites a human decision; a new version never inherits an earlier review or link; tenant isolation, immutable history, authorization boundaries and reliance restrictions are preserved. Items needing new authority are labelled `POLICY_GATED` with the smallest necessary change.

## Not done in this task
Stage 09 code · any change to Stage 08 · any Backend/API/schema/policy change · branch merge, push or PR · any ledger entry. This package is on a **local, uncommitted** task branch `docs/stage-09-human-review-architecture` created from `main`.
