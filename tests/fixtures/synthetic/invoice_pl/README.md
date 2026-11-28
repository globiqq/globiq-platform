# Synthetic Invoice / Packing List fixtures (WP-M0-04)

> **DEMO, test-only.** Every document, party, value and outcome here is fictional and hand-authored. These are not real documents, extraction results, human reviews, confirmed links or qualified trade rules.

The fixtures are qualified for **Backend tests and interface checks only**, under ledger event L-018. They are checked by the `fixtures` suite of the [Backend harness](../../../harness/README.md).

## Files

| File | Content |
| --- | --- |
| `<ID>.content.json` | The document content model, one per document version (`IV-*` invoices, `PV-*` packing lists).<br>It records the family, `family_profile_revision`, `document_version_id`, version and supersession, plus `lot_ref` and `source_file: NONE_NO_PDF_OR_IMAGE`.<br>It also records the 12 baseline fields, each with `state`, `raw_value`, `normalized_value` and `uom`. |
| `<ID>.expected_extraction.json` | The expected Stage 6 `extraction_result` for that version. It is a **fixture expectation, not a real extraction** (`pipeline_version: none-fixture-expectation-v0`). |
| `scenarios.json` | Five scenarios with their expected Stage 6 `comparison_detail` under the test-only demo rule. |
| `FIXTURE_INVENTORY.csv` | One row per file: family, profile, version, SHA-256, origin label, rights status, permitted operations and ledger reference. It also has a separate `catalog-source` row, which is **NOT_QUALIFIED** (L-019). |

## Field rules (Stage 6, `06_BACKEND_AI_DOCUMENT_PROCESSOR.md`)

- **The 12 fields:** `supplier_name`, `buyer_name`, `invoice_number`, `po_number`, `total_value`, `currency`, `incoterms`, `item_description`, `quantity`, `uom`, `net_weight`, `gross_weight`.
- **Packing List applicability:** `total_value`, `currency` and `incoterms` are `NOT_APPLICABLE`. This is a fixture profile choice, not a qualified family profile.
- **Value states:**
  - `PRESENT` needs a raw value.
  - `AMBIGUOUS` has no normalized value.
  - `MISSING`, `UNAVAILABLE` and `NOT_APPLICABLE` carry no value.
  - Extraction `UNAVAILABLE` is distinct from `MISSING`; PV-05 `gross_weight` shows the difference.
- **Evidence:** every entry is `UNAVAILABLE` with the reason `FICTIONAL_FIXTURE_NO_SOURCE_PDF`. No page, snippet or coordinate is ever invented.

## Scenarios (demo rule `demo_quantity_lot`, `demo-v0.1-not-qualified-for-trade`)

| ID | Source | Documents | `comparison_outcome` | `freshness` | `current_reliance` |
| --- | --- | --- | --- | --- | --- |
| S1 | Stage 4 W1 | IV-01 + PV-01, 100 vs 100 carton | `MATCHED` | `CURRENT` | `UNKNOWN` |
| S2 | Stage 4 W3 | IV-03 + PV-03, 100 vs 110 carton | `POTENTIAL_DISCREPANCY` | `CURRENT` | `UNKNOWN` |
| S3 | Stage 4 W2 | S1 after IV-02 supersedes IV-01 | `MATCHED` (historical, unchanged) | `STALE` | `UNKNOWN` |
| S4 | Stage 4 W4 | IV-04 + PV-04, carton vs kg | `INCONCLUSIVE` (no qualified conversion) | `CURRENT` | `UNKNOWN` |
| S5 | Stage 6 value states | IV-05 + PV-05, PL quantity `MISSING` | `NOT_RUN` (inputs not eligible) | `CURRENT` | `UNKNOWN` |

**The three axes stay separate.** The outcome is historical and is never rewritten. Freshness changes only when a compared version is superseded, and there is no automatic re-run. Reliance stays `UNKNOWN`, because no human review or link confirmation exists. `OPEN` is never a `comparison_outcome`. Every scenario records `review_status: NOT_PERFORMED` and `link_status: NOT_CONFIRMED`.

## Changing a fixture

Any byte change breaks its inventory SHA-256, and the harness fails. Update the inventory, then record a new qualification event in the ledger. Never add real, derived or customer data, PDFs or images.
