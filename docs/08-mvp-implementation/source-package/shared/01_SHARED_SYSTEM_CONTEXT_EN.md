# Globiq MVP — Shared Context for ALL Engineers and AI Assistants
**Document:** SC-01 | **Status:** Working build context | **Source precedence:** latest founder directions outrank older technical candidate documents.

## Mission and present MVP
Globiq is an AI-supported global trade platform. The **current MVP** intentionally has **two independent capabilities**:

**A. Document Intelligence (core operational flow):** A private organization user manages a Trade Case, uploads and versions documents, receives AI-extracted field candidates with source evidence or explicitly unavailable evidence, reviews them, confirms which exact versions and shipment/lot/line scope are related, requests qualified comparisons, inspects potential discrepancies, and explicitly re-checks after material changes. AI does NOT approve document truth or trade compliance.

**B. Browse-only Marketplace (demo catalog):** People browse product and supplier cards and detail pages using a **synthetic company/product dataset to be derived from permissioned trade-route analysis**. Source data may describe exporting country, product, importing country; the generated firms and offers must be clearly fictional. Browse does NOT imply real offers, firm verification, origin certificates, supplier suitability, inventory, price accuracy or availability. NO Search API, natural-language search, intelligent matching, recommendation agent or marketplace transactions in the current MVP.

## Who owns what (FINAL CURRENT TEAM ALLOCATION)
- **Founder: Backend owner / integration coordinator.** Owns server-side app business state and protected resources. Do not assign this to an older named Backend engineer.
- **Mohamed Ragab: Sole AI/Data workstream owner including HIS TEAM.** He decides internal staff assignments, model approach, OCR, evaluation and data pipeline architecture. No external role pack subdivides his people.
- **Mostafa: Frontend/UI owner.** All user-facing screens, UI flows and accessibility/error semantics.
- **Aya: QA/Testing owner.** Test design/execution and evidence of actual results.
- **Samar: DevOps owner.** Developer environments, safe CI/CD and deployment operations. DevOps does not override business-state authorization.

## Canonical business principles carried from Gate A
1. **Private org workspaces**, server-enforced tenant/resource/action authorization; Workspace Admin is not Reviewer by default. Presets: Workspace Admin, Contributor, Reviewer, Viewer. Real permissions are decided and enforced by Backend, not request headers or UI controls.
2. `Document` vs immutable `DocumentVersion` vs AI's `FieldCandidate` vs human `ReviewEvent` are not interchangeable. Reviewer-approved v1 fields do NOT transfer approval to v2.
3. AI candidate values must expose `MISSING`, `AMBIGUOUS`, `UNREADABLE`, etc., and evidence with an `UNAVAILABLE` state when no verifiable location exists. Do not fabricate confidence, coordinates or values.
4. Linking is **evidence-gated**: AI may suggest a link; authorized Reviewer confirms exact versions AND applicable shipment/lot/line scope. Same Case or PO alone is not sufficient to declare comparable.
5. Only qualified comparison rules with necessary inputs may run. Otherwise `NOT_RUN` or `INCONCLUSIVE`. `MATCHED` is scoped to a qualified comparison, never shipment/compliance certification.
6. Findings have a separate closure workflow from immutable comparison results. `CLOSED_WITH_REASON` does not change a discrepancy to `MATCHED`.
7. Material change/new version/link change makes **dependent comparisons `STALE`**; no automatic re-check; an authorized explicit action creates a NEW comparison with current versions.
8. Independent status axes for processing, field certainty, review, link, comparison outcome, freshness, finding and rights. UI only surfaces relevant axes; no aggregate `VERIFIED / COMPLIANT` stamp.
9. `Receipt` has explicit subtypes. Until subtype is resolved and qualified, do not apply specialized payment/receiving rules. Credit Note and GRN are separate targeted families. 12 original types + these 3 = **15 targeted families**; availability to users is **per-family/per-subtype gated by qualification**.
10. **Synthetic-first** for implementation. Real customer data, external provider processing, publication of real supplier records and specialist customs/banking compliance have their own permissions/qualification; no implicit opt-in.

## Golden Path — first real vertical slice
1. An authorized Contributor/Reviewer creates/opens a private Trade Case and uploads a **synthetic or explicitly permitted sample** Commercial Invoice + Packing List.
2. Backend stores versioned references and submits extraction tasks to Ragab's AI/Data interface; AI returns candidate fields, states and evidence.
3. Frontend displays candidate and source; authorized Reviewer confirms/corrects.
4. Reviewer confirms the exact invoice and packing-list versions + relationship scope.
5. User explicitly requests a qualified comparison; system displays a scoped outcome and optional Findings.
6. Upload Invoice v2 → affected prior comparison becomes `STALE`; v2 requires new review/link; explicit Re-check produces a distinct new result.

**Starter field coverage** for Invoice/Packing List includes the founder's initial 12: Supplier name; Buyer name; Invoice number; PO number; Total value; Currency; Incoterms; Item description; Quantity; UOM; Net Weight; Gross Weight. Applicability differs by document type; never demand all fields from every document. Quantity/weight comparisons need unit, lot and shipment-scope qualification.

## CURRENT vs TARGET — never overclaim
**CURRENT VERIFIED CONTEXT:** a local Python/HTML mock (v0.2), with simulated extraction, synthetic quantity fixture and browse-only handmade demo records; mock behavioral tests reportedly passed in its own environment. No production auth, database persistence, actual PDF OCR, verified trade-derived catalog or deployment was established by that mock.
**TARGET:** actual permitted document intake and AI/Data outputs, server-side authorization/versioned storage, review/comparison workflow, browseable derived synthetic catalog, user-facing UI, QA evidence and safe staging. Real readiness is assessed per milestone and test.

## Explicitly outside this MVP
Automated agentic workflow, external bank/customs filing, legally binding compliance certificates, autonomous supplier contact, physical goods inspection, verified payment, advanced/intelligent Search, platform-wide chatbot/RAG, real supplier onboarding or transactions. These belong to larger vision or later stages.

## How to handle uncertainty
Use existing project code and documented decisions first. If a detail is not defined (framework, queue, ORM, schema, OCR model, cloud), mark `ENGINEERING_CHOICE / TBD`, choose a minimal reversible option within your workstream, and do not turn the choice into a founder decision unless it changes product behavior, data rights, critical security, significant cost or cross-team contracts.
