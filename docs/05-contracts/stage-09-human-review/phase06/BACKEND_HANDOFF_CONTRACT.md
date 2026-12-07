# Stage 09 Phase 06 - Backend handoff contract (Track B readiness)

**Status: preparation only. Track A (the local Document Agent MVP) is not Track B and must never be reported as Backend integration.** This document lists what the local workflow already produces in the shape the Backend team will need, which seams are ready, and what remains theirs to build and approve. Nothing here is a Backend approval, a verification, a risk acceptance or a ledger event, and no decision D-01..D-17 is treated as taken.

## 1. Boundary kept by Track A

The local agent does **not**: create or modify a Backend `ComparisonRun`, `Finding`, `DocumentVersion`, link, review or disposition; add a protected-write service or route; import any Backend module or Django; open a database connection; turn a local run into a document record; approve anything. A test (`ArchitecturalBoundaryTests`) fails if the agent's code imports Django, a database or network client, or mentions Backend table names, and the web client refuses a run document that claims `backend_record: true`.

## 2. What the Backend team receives

| Artifact | Contract | Ready for the Backend? |
|---|---|---|
| Stage 07 Output per document (`07_output.json`) | `out-0.1` (NLP-internal, provisional) | Shape exists. It is **not** the Backend `extraction_result` schema; the projection and the open gaps are in `ragab_nlp/OUTPUT_BACKEND_INTEGRATION_GAPS.md`. |
| Stage 08 comparison (`comparison.json`) | `cmp-0.1` (provisional) | Shape exists; unchanged. |
| Stage 09 advisory (`advisory.json`) | `stage09-advisory/1` (candidate) | Produced by the real run. It passes the pure `validate_advisory()`; `prepare_storage()` **refuses** it without Backend-supplied bindings (verified by `BackendHandoffReadinessTests`), so it cannot be stored by accident. |
| Worker command line | `python -I local_agent/worker.py --pdf <file> --out-dir <dir>` -> stage files + `worker_status.json` | A candidate shape for a future worker command path. Idempotent per input bytes; exit code 0 whatever the processing outcome; the status file is the contract. |
| Run state | `local-run.schema.json` (`local-agent-run/1`) | Local only. Documents the vocabulary of stage statuses, comparison states and outcomes; **not** to be stored in the Backend. |
| Report | `report.json` (`local-agent-report/1`) | Reproducible; `content_digest` over the deterministic part. |

## 3. Seams that are ready (so the NLP workflow need not be redesigned)

1. **Input seam.** The worker takes a PDF path and an output folder. In production the bytes would come from the Backend's custody (an authorized, hash-bound read), be written to a private working folder and passed to the same command. Nothing in the worker depends on how the file arrived; it re-verifies the SHA-256 at the end (`source_unchanged`).
2. **Identity seam.** `document_id` is `doc_<sha256[:12]>`, `source_digest` is the SHA-256 of the exact bytes, and `application_document_version` is **null**. The Backend would supply its own document-version id as an application label (Output echoes `attempt_id`, `document_version_id`, `processor_profile_revision`, never generates them). The advisory carries `backend_binding: UNRESOLVED` with `document_version_id: null`.
3. **Result seam.** The orchestrator's output is exactly three JSON documents (two Output files, one comparison) plus the advisory. A Backend ingestion step would validate them (`validate_source`, `validate_advisory`) and bind them to exact versions with `prepare_storage()` inside a transaction it owns.
4. **Relationship seam.** The local "declaration" is the existing fixture-manifest form, bound to two digests. A production relationship would come from the Backend's own link record (a qualified link between two exact versions). The comparison engine already takes the relationship as an input claim and never infers it.
5. **Display seam.** The Review Workspace keeps Backend-owned reads (`/dashboard/documents/review` read routes) and the local section visibly separate. When the Backend can serve advisories, the existing `AdvisoryView` can read them; the local section is then removed or kept as a developer tool.

## 4. What remains for the Backend team (not done here, not started)

All of these need the Founder / Backend Lead's decisions, the FLV-7 evidence set and a per-WP risk acceptance recorded before merge:

- **D-01 and the authority design** for any advisory persistence, the protected-write service, its authorization, tenant and role checks, audit events and migration (the draft is held outside the repository; finding F-P4-1 about the database reset of accepted suites is still open).
- **Document custody and version binding**: how a worker obtains exact bytes of an exact `DocumentVersion`, and how a result is bound back to it (EV-03 is `not_applicable` today).
- **Authorization and tenancy** for starting a comparison, for reading results and for serving source PDFs and evidence overlays (the local server has none; the Backend's "no authorized evidence dereference" gap stands).
- **Qualified document links** and the policy decision about `packing_slip` versus `PACKING_LIST` (Q8 / D-PL).
- **Worker deployment**: process isolation, resource limits (including memory), queueing, retries and idempotency recovery, secrets, observability without logging document contents.
- **Real-data handling policy**: lawful basis, retention, deletion, regional storage. Until it exists, **no real company document may be processed**.
- **PostgreSQL evidence** for anything that touches protected data. Phase 06/07 touched none, so none was produced; the CI-only suites (`wp_s09_03`, accepted O25 scenarios) remain unexecuted here.
- **Human Review actions** (approve, reject, clarify, comment) and finding disposition: blocked by policy (WP-G-01).

## 5. Rules that must survive the handoff

Raw values stay raw; an absent value is absence, never zero; ambiguity stays ambiguity; `processed` is never `approved`; `MISMATCH` is never a Backend finding; a declared relationship is never "verified"; the classifier score is uncalibrated and the threshold is not changed to make a case pass; a refused or failed document gets no manufactured result.
