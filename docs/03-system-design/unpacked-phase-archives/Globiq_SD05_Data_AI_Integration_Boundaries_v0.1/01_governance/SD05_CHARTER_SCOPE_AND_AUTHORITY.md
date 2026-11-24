# SD-05 — Charter, Authority & Scope

## Why SD-05
SD-04 defined LM-01…12 logical responsibility candidates, 26 DOM, 26 IC sketches. SD-05 answers where data originates, how it moves, what may be processed, where AI is only a research proposal, and how unconfirmed external effects remain uncertain. It does **not** choose storage engine, queue, vendor, model, agent framework, cloud region, API topology or task cadence.

## Source priority
1. BA09 controlled source/handoff (HC-01…12), which explicitly preserves BA01…08 conditional facts and validation gaps.
2. BA06 exact IR/DS/AO/DQ/NT source registers and Source Passport distinctions.
3. SD01 quality scenarios, SD02 domain/trust context, SD03 O2/O3 options, SD04 12-module candidate ownership and IC-01…26.
4. External frameworks inform *candidate patterns*, never retroactively authorize business obligations or rights.

## Scope guardrails
- RJ-01 is **independently useful**. No supplier discovery prerequisite to RJ-02.
- Stage-specific evidence does not mean mandatory inspection for every shipment. Upload ≠ issuer authenticity ≠ share entitlement ≠ legal/official acceptance.
- Business authority ≠ technical record ownership ≠ external fact authority. All three must be represented independently.
- A claims ledger records what source said when, **not that the asserted event happened**.
- A correct extraction from the wrong lot is an incorrect business result; net/gross cannot be conflated; newest upload may not be effective revision.
- Rights are evaluated **before processing** and rechecked at controllable external effects; model proposals cannot expand rights.
- Authorization and data disclosure are **independent gates**. Notify/AI/supplier recommendation cannot self-authorize commercial acceptance, filing, payments, insurance, customs or third-party approval.
- Unknown from a timeout is not a failure or success proof; retries can duplicate external effects.
- *Observability itself* can disclose sensitive content. Telemetry must be minimized and rights-governed.

## Candidate solution elements, strictly not approved
In-process module ports, short-lived jobs, worker isolation for document processing, append-oriented evidence versions, policy decision interface, typed event envelopes, redaction & audit adapters, replay-safe connectors. Specific implementation mechanisms require trade-off evidence and reviews.

## Why not deep AI architecture here?
This stage sets **input/output, authority, data rights, uncertainty, failure, evaluation, and test seams**. ML/Data Architecture may later select OCR/LLM, RAG, embeddings, multi-agent orchestration, tools, prompts, fine-tuning and serving if tests show value. Changing an SD05 invariant needs ADR and affected BA review.
