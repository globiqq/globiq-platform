# Failure, consistency and truth across deployment options
**Status:** `DRAFT / LANE A / RESEARCH ONLY / NO APPROVED ARCHITECTURE OR BUILD`  
**Version/date:** v0.1 / 2026-10-25  
**Baseline:** BA00–BA09 Conditional; SD00–SD02 derived studies; no new rights or business permissions.  
**Selected MVP, technology, service topology:** `NONE`.

## Case 1: locally approved request, external status unknown
A user is authorized to prepare a message, the channel request times out after an ambiguous result. Record the *local attempt and trustworthy evidence*, not `Delivered`. Make repeat attempts idempotent **at the Globiq operation boundary** where feasible and reconcile with provider identifiers if reliable. External recipients can still observe duplicate communication; *exactly-once business effect* is not guaranteed.

## Case 2: async work already queued, authority revoked
Any queued task is a request to *evaluate* an operation, not a permanent authorization. Re-evaluate representation, action competence, disclosure rights, policy version, recipient, purpose and time before consequential effect. Preserve historical trace without unauthorized leaks.

## Case 3: transactional outbox vs direct send
If chosen design has a persistent state change plus event publication, transactional outbox is **a candidate** to avoid dual-write inconsistency. Consumers may see duplicate/reordered messages; dedupe, version checks and monitoring still required. See AWS guidance: https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/transactional-outbox.html

## Case 4: Saga caution
If independently deployed contexts must coordinate multiple local transactions, Saga is **one candidate**. A compensating state operation cannot automatically cancel an external customs decision, financial obligation or other real-world business act. Use source-qualified external reconciliation + human authority. See Microsoft: https://learn.microsoft.com/en-us/azure/architecture/patterns/saga

## Hard rules in any topology
- Separate source facts, attributed claims, technical delivery states, official outcomes and trade authority.
- `Unknown` and `Unable to Verify` are first-class outcomes; retries must not invent confirmation.
- Preserve decision-time evidence and effective rule versions.
- Avoid forwarding raw sensitive payloads in broad pub/sub or unprotected observability.
- A central policy module is not by itself proof of correctness; independent decision oracle/tests still needed.
