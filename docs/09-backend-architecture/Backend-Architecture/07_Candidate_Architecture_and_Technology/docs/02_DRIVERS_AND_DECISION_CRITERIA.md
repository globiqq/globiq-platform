# 02 — Evaluation Method and Architecture Drivers

## Mandatory gates (non-compensatory)
- **G1 Confidentiality:** no cross-tenant, unauthorized field/property, or derived-data disclosure.
- **G2 Human decision independence:** uploader/preparer cannot approve exact version; two-version link confirmer independent of both makers.
- **G3 Historical consistency:** immutable versioned source/review/run; STALE and reliance HOLD do not rewrite outcome.
- **G4 Truthfulness:** extraction may be unknown/fail; AI output never becomes business authority.
- **G5 Failure recovery:** retry/timeouts do not duplicate protected intent; unknown results are reconciled.
- **G6 Permitted data:** rights evaluated before storage, extraction, export and catalog publication.
- **G7 MVP scope:** no search/chatbot/agentic external trade/bank/customs actions.
- **G8 Evidence status:** cannot label unimplemented and unmeasured capability production-ready.

A choice failing a P0 gate is **rejected regardless of a high score in ease or speed**.

## Drivers mapped to candidate capabilities
| Driver IDs | Leading concerns | Candidate response |
|---|---|---|
| 01,02,06,07,14 | Auth, maker-checker, revocation, recovery, contracts | Trusted app-level policy service/ports, effect-time checks, scoped DTOs and auditable decisions |
| 03,04,09,13 | Version lineage, state axes, consistency, restore | Relational transactions and append-only decision records, DB references, recoverable backups |
| 05,10 | OCR/AI untrusted candidates and accuracy | Replaceable worker adapter, versioned attempts, independent fixtures, source/evidence references |
| 08 | Partial failures/duplicates | Command idempotency, durable intent/outbox, replay-safe processors, reconciliation |
| 11 | Synthetic browse-only catalog | Versioned read-only release with strict public/demo claim boundaries |
| 12 | Workload, capacity, costs | Instrument before scaling; symbolically model pages/bytes/provider spend/human effort |
| 15,16 | Modularity and truthful maturity | Small deploy topology, explicit boundaries, proposed ADRs, no production claim |

## Weighted comparison method (for candidate review, not scientific measurements)
Weights: Requirement/security fit **30**, integrity/consistency **25**, implementation & team fit **15**, operability **15**, reversibility/cost **15** = 100. Ratings are *architectural reasoning 1–5*, not measured benchmarks. Missing hard gate overrides total. Scores are used **only inside comparable alternatives**, not across unrelated DB/framework choices. See `registers/TECHNOLOGY_DECISION_MATRIX.csv`.

## Workload assumptions explicitly unverified
We have no verified `organizations_total`, `pages_per_document`, `peak_concurrent_requests`, `OCR seconds/page`, provider quota, cost-per-qualified-case, retention window, latency SLO or RPO/RTO. Stage7 does not invent them. Stage8 must define instrumentation and measurement; high-cost decisions are revisited after spikes.
