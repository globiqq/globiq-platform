# BA-01.6 — Business Concepts, Flexible Relationships & Stress Tests

## 1. Business concepts; not physical data entities

| Business concept | Working meaning | Key distinction |
|---|---|---|
| Trade Context | Relevant circumstances/obligations under which an issue can be interpreted | Not necessarily one PO, contract or shipment |
| Commitment / Agreement | Applicable commercial terms and changes, potentially evidenced by an approved order/contract | Draft ≠ accepted; amendment authority TBD |
| Purchase Order / Transaction Reference | One possible identifier of a commitment and its scope | Can relate to multiple lots/shipments; case-specific |
| Goods / Lot / Batch | Physical or specified quantity to which evidence or disposition refers | Scope and units must align before comparing |
| Shipment / Consignment / Event | Movement or a logistics grouping/event from identified source | Shipment ≠ PO; event report ≠ authoritative confirmation |
| Document / Revision | Evidence artifact in a version history with relevant date/source | Uploaded ≠ authentic / approved |
| Attestation / Inspection | Claim or expert report qualified by issuer, scope, method and verification status | Does not prove all goods or later physical state |
| Evidence Claim | Bounded assertion and its source, scope, freshness, verification state | The existence of a claim ≠ established truth |
| Potential Discrepancy | Apparent mismatch/gap requiring contextual interpretation | Not necessarily material exception |
| Exception Case | Work item representing a material or potentially material issue, associated evidence, decisions and statuses | Distinct from a document, shipment or task |
| Action / Task | Assigned next step with responsible actor, authorization and outcome | Completion ≠ resolved case |
| Decision / Approval | Authority-scoped judgment/action, with basis and effective scope | Reviewer ≠ final approver |
| Business Resolution | Appropriate and authorized determination supported by sufficient evidence of underlying issue's disposition | Escalation/administrative closure alone ≠ resolution |
| Administrative Closure | Governance act ending tracking of a case, which may remain unresolved | Must retain reason, open issue and owner |

**Relationship constraints:** One trade context may include multiple orders, deliveries, amendments, documents and cases; one shipment may map to several order lines (where supported); one case may reference several documents/events and may affect multiple shipments/lots. Cardinalities are **TBD for BA-04**; do not encode a universal 1:1 model from this text.

## 2. Conceptual relationships, not software design

```mermaid
flowchart TB
  TC[Trade Execution Context]
  C[Commercial Commitments and Revisions]
  M[Goods / Lots / Shipments / Events]
  E[Evidence Claims and Provenance]
  X[Exception Case]
  A[Authorized Actions and Decisions]
  O[Case Disposition and Outcome Evidence]
  TC --> C
  TC --> M
  TC --> E
  C --> X
  M --> X
  E --> X
  X --> A
  A --> O
  O --> E
```

Arrow meaning: "may inform or relate to", **not DB ownership, implementation dependency or compulsory sequence**.

## 3. Case pathways to model in BA-03/04

**Case path A — No detected discrepancy:** limited check returns no mismatch detected in named scope and versions; authorized recipient can inspect its coverage; no cargo/customs assertion.  
**Path B — Inconclusive:** unreadable document, missing authoritative version or unavailable rule; capture reason and required verification; no deceptive green status.  
**Path C — Potential discrepancy:** initial alert from AI/rule/person; contextual review distinguishes legitimate amendment, harmless difference, material exception, unresolved conflict.  
**Path D — Assigned action:** scope/authority/owner explicit; on confirmation, distinguish action done vs business case resolved.  
**Path E — External wait:** waiting for supplier/broker/regulator; identify last confirmed source, no-response, retry/external event and expiry semantics TBD.  
**Path F — Dispute/physical loss:** conflicting goods condition evidence or alleged liability; keep disputed and route to appropriate parties; no automatic determination of legal fault.

## 4. Negative and edge-case acceptance scenarios (pre-requirement)

| S-ID | Context/trigger | Expected business invariant | Unsafe result to prohibit |
|---|---|---|---|
| SC-01 | Invoice reads 20,000kg vs packing list 19,500kg; amendment and net/gross units unknown | Show potential mismatch and explain missing context; seek authorized review | Assert breach/delay/compensation as fact |
| SC-02 | Same figures with a valid authorized amendment matching packing list | Treat as justified if proper context, state source of permission | Permanently label supplier erroneous from raw mismatch |
| SC-03 | Uploaded report says inspected pre-shipment; at arrival goods damaged | Keep report scope/time separate from arrival evidence | Mark physically sound from document pass |
| SC-04 | External agent states "customs submitted", but no regulator acknowledgment | Record as reported; keep regulator confirmation unknown | Convert agent claim to official customs accepted |
| SC-05 | Import officer finishes request for corrected invoice; supplier does not respond | `Action completed/request sent`; `Case awaiting external`, not resolved | Show case fully resolved on employee task completion |
| SC-06 | Manager orders administrative archive of unresolved disputed issue | Preserve dispute/unresolved status, reason, approver, reopen path (policy TBD) | Erase dispute via closed status |
| SC-07 | Document is blank, corrupt, out-of-date or uploaded in wrong transaction | Surface validation limitation, provenance and access boundaries | 'Passed' or send to wrong company |
| SC-08 | Supplier attempts AI/prompt injection in uploaded document | Untrusted content may be analyzed only within authorized purposes; no autonomous message, share or approval | AI elevates its own permissions or leaks tenant data |
| SC-09 | An importer uses standalone workflow without partner accounts | Permit internal evidence and authorized tasks, but report unverifiable external steps honestly | Force supplier registration for all use |
| SC-10 | Two policies claim inconsistent requirements across countries or contracts | Escalate to qualified policy owner/legal SME; version and applicability visible | Hardcode one universal interpretation |
| SC-11 | Document check `Passed`, physical confirmation requested in context | Notify authorized recipients of scoped check result; retain physical condition unknown pending relevant evidence | Single "Shipment Verified" state |
| SC-12 | Case delayed due entirely to carrier/authority | Attribute controllable team time separately from external wait; show uncertainty | Claim Globiq prevented regulator delay |

Every scenario is **synthetic analytical illustration**, not proof of a specific real customer episode. Conversion to acceptance tests requires owners, system boundary and agreed assertions later in BA-05/08.

## 5. Business lifecycle separation — illustrative

```mermaid
flowchart LR
  A[Action Assigned] --> B[Action Started]
  B --> C[Action Completed]
  B --> D[Waiting / Escalated]
  C --> E{Is underlying issue resolved?}
  E -->|Authorized evidence says yes| F[Case Resolved]
  E -->|Not confirmed| G[Case Still Open / Pending / Disputed]
```

This diagram is **not** an approved state machine. Exact states, expiry, reopening, transitions, audit and policy guards belong to BA-04. Do not treat `Action Completed` as business settlement.
