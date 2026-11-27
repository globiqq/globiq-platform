# 02 — Business capability → behavior → responsibility → owner

Status: **current synthetic MVP decomposition**; `IN`/`OUT` flags are scope, not readiness.

| Capability | Required behavior | Responsibility | Owner | Source | MVP |
|---|---|---|---|---|---|
| Private organization workspace | Invite, activate/suspend membership, govern admin grants, recover last admin | Identity ownership and secure authorization | BE-M01 / BE-M02 / BE-M12 | D1; MVP | IN |
| Case context | Create private case and store typed trade-scope claims | Owner of case context, independent of sourcing | BE-M03 | MVP; S4 | IN |
| Source document intake | Register original and versions with provenance & safe evidence refs | Immutable version/evidence record owner | BE-M04 | MVP; S4 | IN |
| AI-assisted extraction | Request permitted OCR/extraction and validate candidate field/evidence | Backend receives candidates; AI/Data owns models | BE-M05 + EXT-AI-DATA | MVP | IN |
| Independent review | Approve/correct version-specific field values by non-maker | Human qualification and review event owner | BE-M06 | D1; MVP | IN |
| Scoped version linking | Confirm exact Invoice & PL versions and lot/line scope | Link confirmation owner | BE-M07 | D1; MVP | IN |
| Qualified comparison | Execute explicit scoped rule and maintain immutable outcome | Comparison run owner | BE-M08 | MVP | IN |
| Discrepancy management | Present findings and record closure/disposition without changing outcome | Finding owner; closure actor pending | BE-M09 | MVP | IN — authority TBD |
| Risk/reliance protection | Protect against retrospective Maker conflict and stale guards | Hold/reliance owner | BE-M10 | D1 | IN |
| Browse-only fictional catalog | Validate AI/Data release and display synthetic cards and details | Publish & serve catalog; AI/Data upstream source | BE-M11 + EXT-AI-DATA | MVP | IN |
| Decision trace | Correlate auditable protected decision references | Audit port and redacted record | BE-M12 | D1; S4 | IN |
| Intelligent Search | Search ranking, keyword/fulltext or recommendation | Not in current MVP | NONE | MVP SC-01 | OUT |
| Agentic external trade execution | Contact suppliers, bank/customs filing or autonomous workflow | Not in current MVP | NONE | MVP SC-01 | OUT |
| Verified supplier transaction | Real offers/prices/stock, supplier user accounts | Not in current MVP | NONE | MVP SC-01 | OUT |

## Boundary judgments
- An **AI Agent** is not an authority or default microservice. Evidence extraction and evaluation remain Ragab's AI/Data internals; the backend stores accepted candidate outputs and enforceable case truth.
- A user-facing **screen** is not a backend component. Frontend can render multiple roles, but it cannot authorize or determine hidden disclosure rights.
- Physical parties, shipments, PO-to-lot multiplicities and obligations remain *claims/context references* unless qualified by the business. A `TradeCase` is not a legal shipment certification.
- A **Finding** is not a customs violation or legal determination. A confirmed doc link does not establish verified cargo.
- The catalogue is RJ-01 browse-only and trade docs are RJ-02. Optional handoff cannot become mandatory or silently create contractual state.
