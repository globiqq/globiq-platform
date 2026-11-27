# 08 — Trade execution state model and qualified comparison path

## First vertical slice: exact source versions
TradeCase (private org) -> Invoice DocumentVersion + PackingList DocumentVersion -> AI field candidates (untrusted) -> independent ReviewEvents on exact versions -> independent version/scope Link -> explicit Compare Request -> immutable ComparisonRun + Finding(s). Users may create TradeCase without first visiting Marketplace.

## Field review
ReviewEvent confirms/edits reviewed fields based on source evidence, exact version/scope and qualified known makers, never declares invoice legal authenticity. A Reviewer may correct AI candidate values *as a human review decision* but must preserve source original, candidate and correction provenance; don't overwrite AI extraction history. If in-platform maker unknown/conflicted, hold/requalify as required. External original issuer staff being unidentified is not, alone, proof of reviewer conflict.

## Scope-qualified version link
A link consists of exactly invoice_version_id + packing_version_id + qualified shipment/lot/line mapping; PO number alone is insufficient. Confirming human Reviewer must be independent of both versions' makers; same qualified Reviewer may review and link both. Link uses immutable event and required audit; link success does not mean fields match.

## Deterministic comparison
A qualified rule revision must declare which fields, units, scope mappings and inconclusive conditions apply. Evaluate exact version-bounded reviewed values, normalized UOM, active rights, current holds and link. Outcome axis candidate: `NOT_RUN` / `INCONCLUSIVE` / `MATCHED` / `POTENTIAL_DISCREPANCY`; network execution unknown is **separate** `UNKNOWN` status, not `NOT_RUN`.

Example synthetic case: Invoice v1 says 100 cartons; PL v1 says 110 cartons; qualified rule and same LOT-A ⇒ `POTENTIAL_DISCREPANCY`, which does not establish real goods fraud or bank/customs breach. `Finding` may be recorded as candidate discrepancy but is a separate human disposition process.

## Version change and freshness
Invoice v2 110 cartons: old v1 ReviewEvent/Link/Run remain immutable. Any affected prior run is no longer CURRENT for the newer source context; no v1 approvals inherited by v2. Fresh independent review and link, then *new explicit* recheck. Never auto-run on new version arrival or automatically convert old potential discrepancy to match.

## Current reliance is separate from history
| Axis | Example | Mutates historical result? |
|---|---|---|
| Historical outcome | `MATCHED` on v1 snapshots | NO |
| Freshness | `STALE` because v2 arrived | NO |
| Reliance qualification | `HELD` because new material maker evidence | NO |
| Finding disposition | `OPEN`, possible later `CLOSED_WITH_REASON` | NO |

## Finding closure gate
`O29` proposal and `O30` authoritative disposition are blocked as activated public operations until **G10-04** defines actor, reason taxonomy, evidence sufficiency, conflict rules and audit rights. A UI may show an uncommitted note but must never set official `CLOSED_WITH_REASON` by assumption. Similarly `ComparisonRuleVersion` publisher authority is **G10-03**, no unapproved rule publish action.

## Result disclosure
Contributor/Reviewer details conditional on rights, with source ids/rules/findings if specifically allowed. Viewer only lifecycle execution/freshness (no outcome/values/counts/partner names) if the derived lifecycle state itself is disclosed under rights; Admin only no default detail. Different DTO, not a serialized detailed entity with hidden UI fields.

## Acceptance tests
P0: cross tenant; source version immutability; maker self-review account bypass; unqualified maker set; missing review/link; PO-only link; UOM mismatch; rule unavailable; active hold; v2 no inherited review; explicit recheck; original outcome unaffected by finding status; Viewer allowlist; failure/timeout UNKNOWN; duplicate same compare intent; retry after revocation.
