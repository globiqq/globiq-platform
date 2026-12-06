# Phase 02 — mapping rules and unresolved cases

**Status: CANDIDATE rules. Every rule is deterministic and pure (`packages/contracts/stage09_advisory/vocabulary.py`). A mapping failure is reported, never converted into a match, an approval or a verified relationship. Nothing here approves a mapping.**

## Taxonomy
`MAPPED` (a recorded decision or an exact identity exists) · `UNMAPPED` (nothing is known, no equivalence is assumed) · `UNSUPPORTED` (the Backend has no home for it) · `POLICY_BLOCKED` (a recorded policy forbids or withholds it) · `REQUIRES_DECISION` (undecided; a proposal may be quoted). These names are not asserted to become permanent product enums.
Every mapping object is `{status, backend_target, reason, decision_refs}`; `backend_target` is null unless the status is `MAPPED` or the field exists in the Backend.

## Rules
| Aspect | Rule | Result in the real fixtures |
|---|---|---|
| **Document type → Backend family** | `invoice` → `COMMERCIAL_INVOICE`: `MAPPED` (NLP-owner decision of 2026-11-20; Backend acceptance still open, BD-7). `packing_slip`: `POLICY_BLOCKED`, **never `PACKING_LIST`** (owner decision Q8). `packing_list`: `REQUIRES_DECISION` (no decision maps it). `credit_note`, `goods_received_note`, `purchase_order`, `shipping_order`: `UNSUPPORTED` (no Backend family). Any other value, including null: `UNMAPPED`. | IP01, IP03, IP04: invoice mapped, packing_slip blocked; the credit-note and GRN/PO pairs unsupported; 0 of the closed pairs displayable |
| **Field names** | exact name only. `quantity`: `MAPPED` (the only field the Backend reviews, compares and records findings for). A name in the Backend's 12 candidate fields but not reviewed (e.g. `po_number`): `UNSUPPORTED`. Anything else (`quantity_shipped`, `quantity_ordered`, `item_code`, `sales_order_number` …): `UNMAPPED`; no equivalence such as `quantity_shipped` ≈ `quantity` is assumed. | 23 of 24 Stage 08 compared fields have no Backend home |
| **Outcomes** | Stage 08 outcome vocabulary is preserved verbatim. Every outcome maps to `UNSUPPORTED`: the Backend derives its own `NOT_RUN / INCONCLUSIVE / MATCHED / POTENTIAL_DISCREPANCY` from reviewed values (D-01). `MISMATCH` is never a Backend finding; `MATCH` is never `MATCHED`. An unknown outcome is rejected at validation. | all findings in all fixtures |
| **Value states** | the Stage 07 state is carried unchanged; its mapping is `REQUIRES_DECISION` and names the proposed target (D-04: `extracted→PRESENT`, `not_present→MISSING`, `ambiguous→AMBIGUOUS`, `unreadable→UNREADABLE`, `not_applicable→NOT_APPLICABLE`, `not_processed_failed→UNAVAILABLE`). An absent state is `UNMAPPED`. **No value is converted**; an ambiguous value is never presented as confirmed. | every compared side |
| **Quantity semantics** | `quantity_semantics` reports `applicable`, `ambiguous` (`AMBIGUOUS` outcome or an ambiguous side) and `value_absent` (a side not present). Missing is never zero: an absent side keeps `raw_value = null`. | IP-12 quantity finding |
| **Units** | cmp-0.1 carries unit **flags**, not unit values. `UNIT_DIFFERENT` → `UNSUPPORTED` (no conversion without an approved rule); `UNIT_ON_ONE_SIDE_ONLY` → `REQUIRES_DECISION`; `UNIT_NOT_STATED` / `UNITS_NOT_STATED` → `POLICY_BLOCKED` (the Backend rule returns `INCONCLUSIVE` without a present, equal unit; D-05); a quantity or weight finding with no flag → `REQUIRES_DECISION` (equality cannot be established from the result). A non-unit field has `units = null`. **No unit is invented or converted.** | IP01, IP03, IP04, CI01, GRN/PO: `UNITS_NOT_STATED` → `POLICY_BLOCKED` |
| **Scope** | Stage 08 aligns by item code or header; the Backend compares per requested lot under an attested mapping. Always `UNMAPPED` (gap G-04). | all findings |
| **Evidence** | an evidence id → `REQUIRES_DECISION` (the Backend stores no Stage 06 id and has no dereference: WP-M5-01/03, D-10, D-11). A missing id → `UNMAPPED`; **no id is invented**. The location (page, block order, block number, precision, quote, reference status) is carried unchanged, as block-level evidence. | all sides with evidence |
| **Source version binding** | `UNRESOLVED`, reason `NO_BACKEND_VERSION_MAPPING`, `document_version_id` null. Backend ids are UUIDs and `dv-syn-*` fixture ids; Stage 08 ids are `doc_<hex>`/`out_<hex>` and SHA-256 digests. No mapping table exists, so none is generated. | both documents of every fixture |
| **Relationship provenance** | mode, label, basis preserved; `independently_verified` always `false`; `backend_link = NOT_A_BACKEND_LINK`. A synthetic assumption or an unresolved relationship never becomes a verified link (only the independent human act O22 creates one). | all fixtures |

## Unresolved cases (all stay explicit)
1. `packing_slip` ≡ `PACKING_LIST` — undecided by the NLP owner (D-PL); keep Q8 (**D-03**).
2. Backend acceptance of `invoice` → `COMMERCIAL_INVOICE` — open (BD-7).
3. Types with no Backend family (credit note, GRN, purchase order, shipping order) — would need `WP-G-09`.
4. Value-state mapping — proposal only (**D-04**).
5. Unit policy for advisories and for missing units (**D-05**).
6. Lot versus item-code scope (gap G-04).
7. Evidence dereference and Backend version binding (**D-10**, **D-11**, WP-M5-01/03).
8. Any Backend outcome derived from advice — deliberately never (**D-01**).

## Why `invoice` is `MAPPED` but the pair is still not displayable
`pair_displayable_against_backend` requires **both** documents to be `MAPPED` **and** both Backend bindings resolved. Bindings are never resolved at this boundary, so the value is always `false` in this phase, whatever the family mappings say.
