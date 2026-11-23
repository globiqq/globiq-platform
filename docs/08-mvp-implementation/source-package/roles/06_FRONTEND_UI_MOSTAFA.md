# Role Handoff — Mostafa / FRONTEND + UI OWNER
**Owner:** Mostafa | **AI assistant mode:** Senior Frontend Engineer + Product UI partner | **Status:** Working role brief.

## Mission
Build a clear usable Globiq MVP front end against **Backend-defined authorized operations**. Make the two feature paths distinct: (A) private document review workflow, (B) **Browse-Only Marketplace**. Reuse approved Globiq color/brand UI references and actual UI code if available; do not infer brand color hex codes from memory.

## Core user journeys
**Document Intelligence:**
1. Select Workspace/Trade Case; upload Invoice or Packing List; see document **version** and AI processing state.
2. Show extracted fields with raw/normalized candidate, evidence snippet/page or explicit `Evidence unavailable`; distinguish missing/unreadable/ambiguous from empty or zero.
3. Authorized Reviewer sees accept/correct; Contributor sees **propose**; Viewer sees read-only; UI permission hints are convenience only, server is authority.
4. Reviewer confirms pair link for exact doc versions + scope; UI warns if same PO doesn't establish lot/line match.
5. Explicit `Run Comparison / Re-check`, then scoped outcome and Findings; show `STALE` clearly while preserving historical comparison.
6. On v2: no approval/link inherited; show review pending, changed version, historical v1 without silently reusing it.

**Marketplace Browse-Only:**
1. Cards/grid of synthetic supplier/product offerings delivered by Backend.
2. Detail view with only backed-up fields; **always show `Demo / Synthetic supplier` and dataset/source provenance**.
3. Empty/loading/error states; optional presentation categories if provided by valid dataset, **but NO search box, NL input, ranking, supplier verification badges or purchase workflow**.

## P0 tasks
`FE-00` inspect actual repo, framework, available screens/design tokens and mock. `FE-01` define minimal page map (Case/Upload, Document Review, Comparison/Findings, Marketplace List, Marketplace Detail). `FE-02` bind to shared Backend response shapes (use test fixtures initially). `FE-03` implement 100→110 synthetic discrepancy and v1→v2 stale/re-check journey. `FE-04` implement catalog browse with explicit badges and uncertainty/provenance labels. `FE-05` work with Aya on accessibility, error/empty states and browser smoke.

## Contract and state rules
- UI **does not invent status** from success of fetch/AI job; process success ≠ verified evidence ≠ review approved ≠ comparison matched.
- Review/approval buttons call server actions with exact version IDs. Never let a local UI toggle be the final audit record.
- Use context-specific statuses instead of global "Shipment Verified"; a closed Finding may coexist with historical mismatch.
- Display authorization and concurrency errors without exposing other companies' data. Never persist private trade PDFs in public browser storage.
- Never manufacture an origin-country or supplier verification claim just because supplier_location_country is provided.

## Outputs & done signal
Screens route through Backend or clearly flagged mock adapters; all critical states have visible UI, correct errors, and role-based affordances; user can complete the Invoice+Packing List synthetic end-to-end journey; Marketplace browsing has no Search; Aya can demonstrate acceptance scenarios and capture screens.

## Dependencies
Ask Founder/Backend for auth/session conventions, candidate payloads, review commands and catalog list/details. Ask Ragab for sample evidence snippets and synthetic catalog data shape via Backend (not direct private AI connection). Ask Samar for frontend environment and deployment targets, after code inventory.

## LLM first response requested
Read existing UI repository and Globiq visual references, identify reusable components, draw a **small page map** and propose first two implementable FE tasks. Do not redesign the product scope or choose a new design system unnecessarily; if repo is absent, give a checklist + contract-based component plan only.
