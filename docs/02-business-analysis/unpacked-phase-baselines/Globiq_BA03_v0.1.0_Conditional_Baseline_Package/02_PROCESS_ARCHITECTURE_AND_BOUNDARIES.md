# BA-03.2 — Process Architecture, Boundary Canvas & Interfaces

## 1. Scope decision and decomposition

`BA-03-D01` approves two analysis levels, **not** a two-module product design. **L0** contextualizes pre- and post-shipment obligations, **L1** deeply analyzes signal/review/exception/evidence/authority/coordination. **L2** is just the detailed walkthrough of selected L1 `RP-01`, not a third expansion of scope.

| Level | Analytical perimeter | Excluded inference |
|---|---|---|
| L0 | Existing trade commitment → preparation → applicable documents → logistics/external events → receipt/reconciliation → disposition | Globiq operates customs, insurance, banking, freight or whole ERP |
| L1 | Signal observation → bounded review → qualified case if needed → authorized action → follow-through/disposition | Every signal is material or needs partner onboarding |
| RP-01 | Apparent document quantity/version/scope mismatch and authorized clarification | One universal importer AS-IS, first MVP or OCR-first architecture |

L0 context can begin from PO/contract without prior RJ-01. `RJ-01` supplier discovery remains a distinct optional upstream handoff. Scope includes pre-shipment, in-transit and post-receipt exceptions as interfaces; detailed **physical discrepancy** sits in future RP-03, not silently conflated with document review.

## 2. Business process boundary canvas for RP-01

| Item | Candidate definition | Epistemic state |
|---|---|---|
| Trigger | Recognized/received **apparent** variance needing review | Analyst candidate; actual sources vary |
| Entry | Enough signal identity to start authorized review; full contract context may be missing | Candidate |
| Primary beneficiary | Internal import/operations team of S-02 active importer | Founder analytical reference |
| Accountable process owner | Client's competent process owner **to identify** | Open: BA03-OD-01/05 |
| Inputs | Referenced PO/contract, packing list/invoice, amendments, relevant unit/time/lot, source, versions | Conditional by transaction |
| Boundary crossings | Review/authority, importer ↔ supplier or service provider, external acknowledgment | Subject to BA-02 D01-D04 |
| Positive outputs | Correctly justified difference; confirmed scoped correction or competent acceptance | Candidate |
| Non-final outputs | Awaiting response, awaiting authority, disputed, unable to determine, administrative closure with unresolved marker | Not commercial resolution |
| Re-entry | Material new evidence, revoked authority, amended obligation, incorrect prior context | Must preserve historical record |
| Business objective | Credible lower net effort + faster **authorized** action, no worse safety/truth | BO-01..06; unmeasured |

## 3. Process interfaces and truth boundaries

| Process / external interface | What it may supply | What it must not imply |
|---|---|---|
| Sourcing/Procurement | Prior contract/order/amendment | Supplier qualification or purchase occurred in Globiq |
| Document preparation | Version, file, values, attestation | Upload means authentic/official/approved |
| Freight forwarder / broker | Reported shipment or document events | Regulator-certified status or commercial amendment approval |
| Goods inspection / receipt | Scoped physical condition/quantity evidence | Document match implies goods sound |
| Finance/bank | Scoped settlement or instrument events if authorized | Bank instrument legally issued by platform |
| Customs/regulator | Official status if verified from competent channel | Forwarder report is official clearance |
| Decision authority | Competent approval for specific decision domain | IT Administrator may substitute |

## 4. Candidate AS-IS process variability (unvalidated)

| Variant | Distinguishing context | Changed handoffs / evidence | No inference allowed |
|---|---|---|---|
| BA03-VR-A — Internal-led Review | Importer's internal ops follows issue | Internal reviewer/process owner leads | Operations manager is always commercial approver |
| BA03-VR-B — Broker-assisted | Authorized broker/forwarder handles some activity | Cross-organization service/handoff needed | Service provider may settle importer's contract |
| BA03-VR-C — Pre-shipment | Apparent variance before dispatch | Supplier/document preparation actors | Shipment reference must already exist |
| BA03-VR-D — In-transit / external | Issue emerges during carriage or external process | Reported event, official status boundary | Third-party report is official confirmation |
| BA03-VR-E — Receipt / physical | Quantity/quality issue on arrival | Receiver/inspector evidence separate from documents | Document pass means physical goods pass |
| BA03-VR-F — Offline counterparty | Supplier won't use Globiq account | E-mail/phone/other permitted channel, source limitations | Portal enrollment is mandatory for value |

Variants are **cross-cutting dimensions**, not mutually exclusive process types. A broker-assisted pre-shipment exception may use several at once. Process modeling must record where actual steps *vary* while preserving shared invariants such as competent decision authority, evidence provenance, and no false resolution. Neither prevalence nor cost ranking is established; BA03-OD-02 remains open.

## 5. Explicit anti-scope

No mandatory integrations, no enforced full document bundle for every case, no final feature list, no SLA, no quantified workload, no fixed country/commodity, no case-wide partner access, no guaranteed live shipment tracking, no invented cross-border policy hierarchy.

## 6. Evidence prerequisites

Before promoting a process step to observed AS-IS: identified importer and process variant, authorized case reference, event chronology, contemporaneous data availability, participant check, conflicts/missing evidence noted. `E-04/E-10` and `INT-01` are **leads for study**; not actual RP-01 cycle-time proof.
