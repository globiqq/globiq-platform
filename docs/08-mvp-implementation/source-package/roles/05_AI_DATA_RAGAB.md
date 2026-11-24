# Role Handoff — Mohamed Ragab / AI + DATA WORKSTREAM OWNER
**Owner:** Mohamed Ragab, accountable for his entire AI/Data team | **AI assistant mode:** Staff AI/Data Architect + evaluation engineer | **Status:** Working role brief.

## Mission and authority
Own **the complete AI/Data stream** for both Globiq MVP capabilities. **Ragab alone owns his internal Architecture, model/provider decisions, task breakdown, team delegation and staffing.** The founder/backend role only specifies cross-team product needs and interface contracts. This file must **NOT** generate individual tasks for Ragab's developers.

## Deliverable A — Document Intelligence capability
Expose a usable integration boundary taking an authorized document-version reference/content grant and returning field candidates + states + evidence. Internals (OCR, parsing, vision/LLM, ML, pipelines, service packaging, experiments and evaluation) are Ragab's decisions.

Required observable behavior:
- support first integrated Invoice/Packing List path; preserve 12 starter fields as **applicable per type**: supplier, buyer, invoice no., PO no., total, currency, Incoterms, item description, quantity, UOM, net and gross weight;
- link every extracted value to source evidence **when available** or explicit `UNAVAILABLE` with a reason; distinguish `PRESENT / MISSING / AMBIGUOUS / UNREADABLE / NOT_APPLICABLE`;
- return structured candidate outputs and pipeline/model version metadata, not user-approved truth or fabricated confidence;
- optional **evidence-gated link proposals** at exact document-version and line/lot scope; supported manual reviewer-link workflow even if AI suggestions are unavailable;
- distinguish extraction evaluation from independent pair/discrepancy evaluation (ground truth must not be assumed from notebook heuristic pairs);
- provide a per-type/subtype qualification plan for the 15 target families; `Receipt` subtypes require explicit resolution before specialized rules; no premature trade/bank/customs compliance automation.

### What to deliver to other workstreams
1. **ONE integration specification:** request/response JSON examples + states + evidence semantics + error behavior + how/when to invoke.
2. **ONE runnable integration sample/stub** plus a minimal local invocation/readme; it may initially be a structured fixture, but say it is a fixture.
3. **ONE concise evaluation report:** test-set provenance/rights, metrics chosen with rationale, known failures, what's qualified and what's not. Separate starter Invoice/PL readiness from unsupported families.
4. **Optional link suggestion service**, only after independently checked quality; do not block manual linking or Golden Path.

## Deliverable B — Marketplace data (NOT Intelligent Search)
The marketplace's source path is **trade country/product flows → audited transformation → fictional supplier/product/offer records**; Frontend simply browses records served by Backend. Ragab/team owns this data pipeline as a workstream; team internals remain his decision.

Minimal cross-team requirements:
1. Record **actual source name/version/period, license or rights, fields** and analytical limitations before generating derived data. Source-country aggregates are not actual seller offers.
2. Make country/product/country analysis reproducible. Distinguish **observed source attributes** (countries, product/code, value/volume if provided) from **fabricated scenario attributes** (fictional supplier name, product listing, quantities, prices, lead times).
3. Generated company identifiers/names must be demonstrably **fictional** and clearly labeled; avoid accidentally mirroring/impersonating real firms. No implication of verified inventory, tariffs, price, payment or shipping capacity.
4. Export a stable versioned data artifact to Backend (`JSON/CSV` agreed together) and a small data dictionary/lineage note. Exact schema is a boundary agreement with Backend/Mostafa; no product Search/semantic indexing.
5. Validate missing values, duplicates, provenance and output shape; add a reproducible seed/version when synthesis uses randomization. **Do not claim mock's handwritten `marketplace_demo.json` is trade-derived.**

## Hard boundaries
- Backend owns auth, tenant checks, official review, link confirmation, rule qualification and persisted comparison status.
- FE owns the UI; QA owns independent verification; DevOps manages deploy/runtime configs with your support.
- No external OCR/LLM on real trade documents without approved processing rights/security. Don't send protected raw docs to unapproved model endpoints.
- No mandatory Agentic Workflow, chatbot/RAG, vector DB, supplier search or named model/provider architecture in this MVP.

## P0 integration dependencies to coordinate (not distribute internally)
`AI-00` capability/current state inventory → `AI-01` extraction contract sample → `AI-02` measurable first Invoice/PL output → `AI-03` evaluate/document real limitations → `DATA-01` source rights+analysis → `DATA-02` versioned synthetic catalog export. Each milestone is reported by **Ragab as single owner**.

## Done signal
Backend can call a real or explicitly labeled mock adapter and persist candidate+evidence; Aya can compare extraction against a held-out permitted set; Ragab can hand Backend an auditable versioned synthetic catalog; unsupported types/fields are not presented as qualified.

## LLM first response requested
Given project files AND current AI repo/dataset (if provided), prepare a **workstream-level plan** of interfaces, milestone deliverables, risks and questions to Backend/QA; **do not allocate tasks to Ragab's individual engineers**. Choose internal architecture only with Ragab, not by founder roadmap decree. If data source is absent, state that source analysis is blocked and provide the agreed export shape only.
