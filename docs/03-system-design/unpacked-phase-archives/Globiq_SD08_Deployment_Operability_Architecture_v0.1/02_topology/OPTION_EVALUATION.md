# Deployment strategy candidates and reversibility
**Status:** RESEARCH / not vendor- or build-approved.

## Option D-1 — Single application deployment (O2 minimal)
One versioned application package with in-process LM boundaries, scoped synchronous port calls and explicitly controlled external-effects adapter. The persistence layer can be logically partitioned despite running behind one DB deployment. Best for initial simple experiments where no independent worker scaling needs proof. **Risks:** long document processing can tie up request resources; one rollout blast radius; process crash affects all in-process modules. An O2 application can run >1 replica if dependencies support this; monolith does not mean one machine.

## Option D-2 — O2 with separately executed background process (candidate intermediate)
Same governed codebase/module boundary conventions, but worker process executes only delegated bounded jobs, with queue/storage candidate and distinct credentials. **Important:** a separate worker process is not inherently a separately managed microservice. Job envelopes contain minimal identifiers, rights reference and expiration, not raw cross-org source. Rights and competence rechecked before protected read and effects. Worker cannot approve.

## Option D-3 — O3 hybrid independent AI/document worker
Core has distinct deployment from sandboxed AI/document worker(s); contract versions, network boundary, resource limits and runbooks added. Candidate for measured CPU/GPU, privacy or failure isolation. **Risks:** queued work expiry, schema drift, operational overhead, idempotency and licensing changes.

## Option D-4 — O4 selective core bounded-context extraction
Only after domain stability + ET-01…07 evidence. Per-service data ownership, schema compatibility, secure events and reconcile/rollback. Explicitly not recommended without proof.

## Conditional recommendation
Start architectural experiments with D-1; test D-2 if expensive async work or out-of-band tasks exist within selected scope; escalate to D-3 if isolation/cost/load measurements justify. D-4 depends on independent operational owner and migration/release evidence. **No selected deployment target today.**

## Reversibility and anti-patterns
- Module owner != DB user != cloud service != trade principal.
- No replication or release strategy can turn unqualified evidence into authoritative fact.
- Multi-AZ, Kubernetes, service mesh, and multi-region are **candidates only**. Their adoption requires measured goals and cost/operational readiness.
- Per-customer or per-country residency/processing need must be established by a competent authority; do not infer global availability from global product vision.
