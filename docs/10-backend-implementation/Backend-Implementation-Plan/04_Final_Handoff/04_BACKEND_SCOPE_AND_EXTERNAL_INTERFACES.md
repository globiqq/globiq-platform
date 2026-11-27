# Backend-only scope and external integration boundaries

## Included (Backend-owned)
- API transport/DTO, versioned protocols and server-side response disclosure.
- Identity, memberships, operational roles, scoped access rights, D1 maker-checker and admin separation.
- Case, document, immutable version, evidence refs, extraction candidates stored after checking provenance.
- Human review/link, comparison request/qualified deterministic rule application, finding history and current holds/reliance.
- Idempotency, outbox/worker intent, audit transactional consistency, source-byte digest references, and Backend operational telemetry.
- PostgreSQL candidate schema/migration/rollback, actual DB integration tests, synthetic catalog qualified read APIs.
- Backend CI, P0 security, recovery, performance measurement and Backend-specific deployment planning (not real launch approval).

## External handshake only
| External team | Contract Backend expects | Product area **not** in scope |
|---|---|---|
| Ragab — AI/Data | Source-linked `FieldCandidate` proposals, correct `UNAVAILABLE`, model/fixture evaluation, catalog candidate dataset provenance | Training OCR/NLP models, independent agentic system architecture, complete ML pipelines |
| Mostafa — FE | Versioned request/response DTO consumption, viewer redaction/status UX expectations, compatibility test acceptance | Website design, React pages, visual effects, FE component implementation |
| Aya — QA | Independent test oracles, product run logs and defect/acceptance evidence | Claiming synthetic reference tests qualify the real product |
| Samar — DevOps | Actual CI enforcement, isolated test DB/object store, secrets and restore experiments | Organization-wide cloud procurement, production SLA until approved |
| Business/domain/rightsholder | Approval for rule publication, rights, finding disposition, recovery and source disclosure | Implicit permission granted by generated code or AI decisions |

## Current MVP boundary
- **Commercial Invoice + Packing List** first, English + approved synthetic data; additional document families are targeted, not supported by default.
- Marketplace = **synthetic browse-only**. No Search engine, Chatbot/RAG, autonomous Agentic Workflow, real buyer–supplier transaction or customs/bank compliance certification.
- Trade Case does not depend on Marketplace browsing; any sourcing-to-case handoff would be explicit and permissioned.

**Note:** The original WBS is preserved exactly; this document does not add new feature tasks or silently change the MVP.
