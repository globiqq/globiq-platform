# Rule catalogue — Document Comparison 0.1

Source of truth: [`config/comparison_rules.json`](../../config/comparison_rules.json) (`cmp-rules-0.1.0`); code: [`comparison/rules/checks.py`](../../comparison/rules/checks.py), [`comparison/engine/items.py`](../../comparison/engine/items.py). **Every rule is an engineering proposal; none is an approved business rule.** The rules add **no pair**: they describe the five pairs closed by `config/comparison_pairs.json`. A is the first type of the pair, B the second.

## 1. Order of reasoning (identical for every rule)
1. A value absent from Output or `not_present` → `MISSING_VALUE` (two absent values: `BOTH_VALUES_MISSING`, rule C2; a missing value is never zero).
2. A value Extraction/Interpretation flagged (`ambiguous`, `unreadable`, `not_processed_failed`, interpretation `ambiguous`/`invalid`/…) → `AMBIGUOUS`.
3. The rule's own relation on the normalised values (below).
4. A **difference** on a value whose Stage 06 evidence is not `location_verified`, or whose table row is untrusted, is **never asserted as `MISMATCH`** → `REQUIRES_REVIEW` (`DIFFERENCE_ON_LIMITED_TRUST`). Equal values stay `MATCH` but the side is marked `trust: limited` and cannot support an overall "matched".

## 2. Normalisation (equality only; reported values are always raw + normalised)
| Id | Applies to | Operation | Not done |
|---|---|---|---|
| N-TEXT | text | Unicode NFKC, whitespace and line breaks → one space, trim, case-fold | punctuation is kept |
| N-REF | references | N-TEXT | separators are **not** removed: `PO-001478` ≠ `PO001478` → `REFERENCE_FORMAT_VARIANT` → `REQUIRES_REVIEW` |
| N-NAME | party names | N-TEXT | legal suffix is kept (`Ltd` ≠ `Limited`); one name containing all words of the other → `NAME_PARTIAL_OVERLAP` → `REQUIRES_REVIEW` |
| N-DECIMAL | quantities, amounts, counts | Interpretation's decimal string → `Decimal`, exact equality | **no tolerance, no rounding** (no approved business rule defines one) |
| N-UNIT | units | N-TEXT | **no alias table, no conversion** (`EA` ≠ `each`; `kg` ≠ `lb`) |
| N-DATE | dates | Interpretation's ISO date; an ambiguous day/month stays `AMBIGUOUS` | the engine never re-decides the date order |

## 3. Value kinds
| Kind | Outcomes |
|---|---|
| `reference` | equal → MATCH · separators only → REQUIRES_REVIEW · else MISMATCH |
| `name` | equal → MATCH · partial overlap → REQUIRES_REVIEW · else MISMATCH |
| `description` | equal → MATCH · else REQUIRES_REVIEW (`DESCRIPTION_DIFFERS`, never MISMATCH) |
| `date` | equal → MATCH · else MISMATCH · not an interpreted date → AMBIGUOUS |
| `receipt_date` | receipt before the PO date, or before the PO delivery date → REQUIRES_REVIEW (an early date needs version/context review) · otherwise MATCH ("not earlier"; **lateness is not evaluated**) |
| `count` | equal → MATCH · else REQUIRES_REVIEW (package counts can mean different things) |
| `weight` | different units → NOT_COMPARABLE (never converted) · equal → MATCH · else REQUIRES_REVIEW |
| `role_note` | always NOT_COMPARABLE (`ROLE_DIFFERENT`): a consignee is not automatically the buyer; both values are shown |
| `currency` / `money` | currency basis first (below), then the amount policy |

**Currency basis:** both codes equal → ok · different codes → `NOT_COMPARABLE` (`CURRENCY_DIFFERENT`) · both a bare symbol, same symbol → ok with qualifier `CURRENCY_SYMBOL_ONLY` (a symbol does not establish a code) · different symbols → `NOT_COMPARABLE` · code on one side only or a code against a symbol → `REQUIRES_REVIEW` (`CURRENCY_BASIS_UNCERTAIN`) · none stated → compared with qualifier `CURRENCY_NOT_STATED`.
**Money policies:** `equal_review` (differ → REQUIRES_REVIEW), `equal_strict` (differ → MISMATCH), `credit_total` (credit equal → MATCH; lower → `PARTIAL_CREDIT_AMOUNT`; higher → `CREDIT_EXCEEDS_INVOICE_AMOUNT`, both REQUIRES_REVIEW — never a financial action).

## 4. Units of quantity (all quantity policies)
Unit of a row = the `uom` cell, else the quantity cell's interpreted unit. **Different units → `NOT_COMPARABLE`. A unit on one side only → `REQUIRES_REVIEW` (even when the numbers are equal).** Neither side prints a unit → **default**: compare the numbers and add qualifier `UNITS_NOT_STATED` ("only the numbers are equal"); **`--strict-units`**: `NOT_COMPARABLE` (`UNIT_NOT_STATED`). **[OPEN — owner decision 6 of the readiness audit; the audit's recommended answer was "refuse"; the default here was chosen so the unit-less GRN/PO pair, the first target, can be exercised.]**

## 5. Quantity policies
| Policy | A (compared) vs B | Outcomes |
|---|---|---|
| `equal_strict` | A = B | equal MATCH · else MISMATCH |
| `received_vs_ordered` | received (A) vs ordered (B) | equal MATCH · less → REQUIRES_REVIEW `RECEIVED_LESS_THAN_ORDERED` (possible partial receipt, rule unresolved) · more → `RECEIVED_MORE_THAN_ORDERED` (possible over-receipt alert) |
| `invoice_vs_packing` | invoiced (A) vs shipped (B, with its ordered/backordered) | equal MATCH · invoiced > shipped and the packing slip shows a shortfall → REQUIRES_REVIEW `PARTIAL_SHIPMENT_DOCUMENTED` (backordered > 0) or `SHORT_SHIPMENT_NOT_BACKORDERED` (shipped < ordered, no backorder) · otherwise MISMATCH (also whenever shipped > invoiced) |
| `invoice_vs_shipping_order` | invoiced (A) vs shipping order (B) | equal MATCH · shipping < invoiced → REQUIRES_REVIEW `POSSIBLE_PARTIAL_SHIPMENT` (the shipping order prints no backorder) · shipping > invoiced → MISMATCH |
| `packing_vs_shipping_order` | packed shipped (A, with context) vs shipping order (B) | equal MATCH · differ and a shortfall is shown on the packing slip → REQUIRES_REVIEW · else MISMATCH |
| `credit_vs_invoiced` | credited (A) vs invoiced (B) | equal MATCH · less → `PARTIAL_CREDIT` · more → `CREDIT_EXCEEDS_INVOICED` (REQUIRES_REVIEW) |

## 6. Item alignment (rule `<pair>-10`)
Rows are joined **only** on an exactly equal, extracted item code (N-REF). Never on description, position or similarity. Duplicate codes on one side → `AMBIGUOUS` (`ITEM_CODE_DUPLICATED`); rows are **never summed**. A row without an item code → `AMBIGUOUS` (`ITEM_KEY_MISSING`). An item present on one side only → `REQUIRES_REVIEW` by pair semantics (GRN item not on the PO / PO item not received; invoice item not on the packing slip …) — except **credit note ↔ invoice**, where an invoice item that is not credited is expected on a partial credit note and produces no finding. A row whose alignment is not `resolved` (or that has cells without a column, duplicate cells, no cells) is **never joined**: one `<id>:rows:A|B` finding (`ROW_UNTRUSTED`) lists it, and an item on the other side that might sit inside such a row is `AMBIGUOUS` (`ITEM_COUNTERPART_IN_UNTRUSTED_ROW`), never "missing" and never a mismatch.

## 7. The checks per pair (`M` = material, `S` = supporting)
**GRN ↔ PO** (A = `goods_received_note`, B = `purchase_order`) — required for "matched": GP-01, GP-12, GP-13.
GP-01 M PO reference equals PO number · GP-02 S supplier name · GP-03 S buyer (the GRN has no buyer field in Output → `MISSING_VALUE`, reported) · GP-04 S GRN order date = PO date · GP-05 S receipt date not earlier than PO delivery date · GP-06 S carrier · GP-10 M item coverage/alignment · GP-11 S description · **GP-12 M ordered quantity printed on the GRN equals the PO quantity (`equal_strict`)** · **GP-13 M received vs ordered (`received_vs_ordered`)**.

**Invoice ↔ Packing Slip** — required: any of (IP-01, IP-02), and IP-12. IP-01 S sales order no. · IP-02 S customer PO no. · IP-03 S customer id · IP-04 S supplier · IP-05 S buyer · IP-10 M · IP-11 S · **IP-12 M invoiced vs shipped (`invoice_vs_packing`)**. Price/weight are compared only when the same meaning exists on both documents: a packing slip has no price, so none is compared.

**Invoice ↔ Shipping Order** — required: IS-01, IS-12. IS-01 M sales order no. (`order_id` alone does not link two documents; this compares the reference only) · IS-02 S supplier (Output does not carry the shipping-order issuer → `MISSING_VALUE`) · IS-03 S buyer vs consignee (always `NOT_COMPARABLE`) · IS-04 S freight charge (`equal_review`; shipping cost is not the goods total) · IS-10 M · IS-11 S · **IS-12 M invoiced vs shipping-order quantity**.

**Packing Slip ↔ Shipping Order** — required: PS-01, PS-12. PS-01 M sales order no. · PS-02 S tracking no. · PS-03 S package count · PS-04 S total weight · PS-10 M · PS-11 S · **PS-12 M packed vs shipping-order quantity**.

**Credit Note ↔ Invoice** — required: CI-01, CI-04, CI-05, CI-12. CI-01 M original-invoice reference = invoice number · CI-02 S supplier · CI-03 S buyer · **CI-04 M currency basis** · **CI-05 M credit amount vs invoice amount (`credit_total`)** · CI-10 M (credited item not on the invoice) · CI-11 S · **CI-12 M credited vs invoiced quantity** · CI-13 S unit price (`equal_review`).

## 8. Deliberately not implemented
Line totals / subtotal / tax arithmetic (Stage 05 deferred them, OI-28) · summing several documents against one (one invoice with two packing slips is compared **pair by pair**, shipments are not added up) · any tolerance, rounding, date window or price window · any new pair, any `packing_slip` → `PACKING_LIST` mapping · financial reconciliation · approval · attributing a difference to a party (G4).
