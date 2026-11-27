# 03 — Runtime Topology Alternatives

## Architecture A — One giant CRUD backend + synchronous OCR
**Pros:** minimal startup; tiny deployment footprint. **Cons:** mixes uploader, reviewer and rule authority; latency and request timeouts during OCR; isolation hard to test; historical invariants easy to violate. **Assessment:** reject for protected MVP behavior, even if good for a disposable mock.

## Architecture B — Domain-modular core, same deployment, ports/adapters; optional worker process
**Pros:** BE-M01..M12 remain logical owners; cross-module coordination can use one strong transaction boundary where valid; simpler support/rollback/security than 12 services; FE→BE and AI proposals stay separate. Worker can move out without redesigning domain.
**Cons:** enforce module interfaces and code ownership; single core process contention if CPU/OCR put in request path; DB can be single point of failure until ops design.
**Assessment:** **PREFERRED candidate** for Synthetic MVP. Worker may be separate process without becoming autonomous trade-authority service.

## Architecture C — Core backend + separately deployed document processor and broker from day one
**Pros:** isolates CPU/memory and provider volatility; workers can be scaled independently. **Cons:** delivery deduplication, job and broker outage, retries/backlog, observability, and provider rights need careful design and operational resources. **Assessment:** CONDITIONAL when measured/prototype extraction work exceeds acceptable interactive budget or requires durable jobs. Broker choice deferred.

## Architecture D — Distributed microservices, each domain block own DB and API
**Pros:** independent scale/teams and security isolation if genuine needs. **Cons:** 12 logical blocks would introduce distributed transactions, retries, policy divergence, multi-system audit, deployment complexity and risk of duplicated ownership. **Assessment:** NOT JUSTIFIED by current team, unknown load and initial pilot scope; revisit on measurable independent scaling/release or regulatory tenancy need.

## Chosen topology *candidate*
```text
Browser (React UI candidate; FE choice outside Stage7)
  -> HTTPS JSON entrypoint / authn
    -> BACKEND MODULAR CORE (12 logical BE-M blocks, 1 authoritative domain decision boundary)
       -> PostgreSQL candidate [domain records + transactional audit/intents]
       -> Private object storage [immutable doc bytes + evidence]
       -> Extraction job port -- optional durable dispatcher --> sandboxed AI/OCR worker
       -> Catalog read model [fictional browse-only, versioned]
```

**No** customer data or external providers enabled by this sketch. No 12-service count, broker vendor, language, external SSO, deployment region or cloud is approved.

## Where failures should stop
- OCR unavailable: extraction pending/failed; case reading and reviewed history remain available where authorized.
- Catalog publication blocked: existing qualified demo browse version may remain; trade cases unaffected.
- Policy/rights/hold source unavailable: deny new consequential operations, even if a cached screen says eligible.
- Audit-required transaction fails: do not commit a protected state change without reconstructible audit.
