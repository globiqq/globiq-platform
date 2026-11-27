# 02 — Candidate module/packages, layers, ports, dependencies

## Layer candidate (language/framework neutral)
```text
apps/api/
  transport/             # HTTP controller adapters, session parsing, request DTO allowlists
  application/           # command/query use cases, UoW, policy-port calls, outcome mapping
  domain/                # entities, invariants, typed decisions; no HTTP/ORM/provider SDK
  infrastructure/        # ORM/repository adapters, object store, worker, audit, tracing
  modules/
    identity/ rights/ cases/ documents/ extraction/ review/
    linking/ comparison/ findings/ qualification/ catalog/ audit/
```
Folders are **candidate**, not a claim about repository structure. Actual `main` is a scaffold per Stage9.

## Allowed direction
Transport -> Application -> Domain; Infrastructure -> Application/Domain ports (dependency inversion). UI never calls private storage/worker; AI candidate never writes human decision tables; no module updates another module's authoritative state through direct SQL. Explicit use-case orchestration may coordinate multiple port interfaces, one consistent UoW for protected local effects.

## Typed ports (conceptual interfaces, not concrete Python protocol frozen)
- `IdentityContextPort`: trusted principal, active membership, AdminGrant, operational role and lock state.
- `AuthorizerPort`: `evaluate(actor, action, resource, purpose, rights, state, now) -> ALLOW/DENY/UNKNOWN + policy_ref`.
- `SourceRightsPort`: operation/source/recipient/derivative-specific permission; read != process != export.
- `VersionRepository`: immutability, uploader, maker assessment revision, digest, case and tenant linkage.
- `ReviewPort`: query effective review by exact version, field set/scope and maker-independent actor.
- `LinkPort`: qualify exact invoice/packing version pair and line/lot mapping.
- `RulesPort`: compare only qualified deterministic rule revisions and typed normalized fields.
- `ReliancePort`: authoritative effect-time `QUALIFIED/HELD/UNKNOWN`; not a cached UI status.
- `AuditPort`: emit minimal required decision records as part of same protected DB commit.
- `OutboxPort`: durable intent/event after commit; no external call inside DB transaction.
- `EvidencePort`: bound locator/status/bytes reference, NEVER infer evidence from AI text.
- `CatalogReleasePort`: publish only permitted fictional snapshot.

## Module ownership cards
See `registers/MODULE_PORTS.csv`: BE-M01 Identity, M02 Rights, M03 Cases, M04 Versions/Evidence, M05 Candidate intake, M06 Review, M07 Linking, M08 Comparison, M09 Findings, M10 Qualification, M11 Synthetic Catalog, M12 Audit. Twelve domain responsibilities within *one candidate core*, not twelve runtime services.

## Dependencies explicitly forbidden
`catalog -> trade case mandatory prerequisite`; `AI -> review approval write`; `comparison -> finding close`; `AdminGrant -> implicit Reviewer document read`; `UI -> object store unrestricted`; `other-module -> owner-table direct update`; `background projection -> skip authoritative hold`.

## Ownership ≠ authority
BE-M06 writes `ReviewEvent`, but only a qualified **human** may approve fields. BE-M10 writes `QualificationHold`, but triage/resolution actor authority depends on accepted D1 plus still-recommended execution mechanism. BE-M11 publishes catalog *only after rights*, does not certify suppliers. BE-M12 records audit but does not own source truth.

## Cross-module transaction trade-off
A single candidate relational transaction can persist state-owner record + audit + idempotency in one UoW; it cannot atomically include external OCR, S3 or message broker. Stage11 application service coordinates ports; avoid a God Module and avoid long DB transactions over external network calls.
