# Pairing policy — which pairs, which relationship, which refusal

Status: Implemented — Pending Owner Manual Verification. Code: [`comparison/pairing/pair_policy.py`](../../comparison/pairing/pair_policy.py). Labels: **[FACT]**, **[DEFAULT]** (engineering default, not approved), **[OPEN]**.

## 1. The only pairs
**[FACT]** The five pairs closed by `config/comparison_pairs.json` (`pairs_closed: true`, config 0.4.1, **not edited**): `invoice_packing_slip` (Invoice ↔ Packing Slip), `invoice_shipping_order`, `packing_slip_shipping_order`, `credit_note_invoice`, `grn_po` (documents of type `goods_received_note` only). The engine derives the pair from the two document types in **either input order**; `--pair` may name one, and it must fit the types. Anything else is **refused** with `PAIR_NOT_CONFIGURED` / `PAIR_TYPES_MISMATCH` — the engine never adds a pair and never maps types onto one: `packing_slip` is **not** `PACKING_LIST`, purchase order ↔ invoice is **not** a pair, two documents of one type are **not** a pair. The brief's other examples (PO ↔ Commercial Invoice, Invoice ↔ Packing List, …) are reported as a gap, not implemented. Tested: `test_unsupported_combinations_are_refused_not_added`, `test_the_rule_catalogue_adds_no_pair`, `test_packing_slip_is_not_equated_with_packing_list`.

## 2. Relationship provenance — three modes, no "verified"
| Mode | Meaning | Allowed when | Label shown |
|---|---|---|---|
| `synthetic_fixture_assumed` | A fixture manifest **declares** these explicitly created SYNTHETIC documents to be one test transaction | the manifest says `synthetic: true`, names the same pair (or none), and lists the **SHA-256 of both documents** (so the assumption cannot silently apply to other bytes) | "ASSUMED — synthetic test fixture (trusted fixture assumption, NOT verified)" |
| `dataset_candidate_unverified` | A pair of existing dataset documents the readiness audit listed as a candidate (category 2 *documentary evidence* or 3 *similar, not confirmed*) | only with `--experimental`; both documents' SHA-256 must be in the audit manifest's set | "EXPERIMENTAL — unverified dataset candidate (NOT verified)" |
| `unresolved` | nothing was declared | never: an authoritative comparison is **refused** (`RELATIONSHIP_UNRESOLVED`) | "UNRESOLVED — no relationship declared" |

`independently_verified` is **always `false`** (schema constant, checked by RES-1/RES-4). **A shared reference number is never a relationship**: two clean documents with the same PO number and no declared relationship are refused (`test_matching_reference_numbers_never_create_a_relationship`).

## 3. The assumption is not proof
A fixture assumption only makes the comparison **runnable**. The extracted values are still compared and real differences are reported: a GRN citing PO905502 against a PO905501 fixture pair gives `GP-01 MISMATCH` (case G07); a credit note citing INV-70009 against INV-70001 gives `CI-01 MISMATCH` (case CI04). Dataset candidates keep the audit's own category in the result; it is never upgraded.

## 4. Eligibility — all reasons are collected, not only the first
`INPUT_INVALID` (Stage 07 verification failed, unknown schema, no digest, unreadable file) · `SAME_DOCUMENT` (identical SHA-256) · `DOCUMENT_NOT_PROCESSED` (`not_processed` / `failed` / `rejected_inputs`: the classifier's score, threshold and reason are **preserved** in the refusal and in `processing_quality`) · `TYPE_UNRESOLVED` · `PAIR_NOT_CONFIGURED` · `PAIR_TYPES_MISMATCH` · `RELATIONSHIP_UNRESOLVED` · `EXPERIMENTAL_MODE_REQUIRED` · `RELATIONSHIP_CLAIM_INVALID`. A `partial` document is eligible but can never produce "matched". The classifier threshold (0.26) and every stage are untouched; a refused invoice stays refused.

## 5. Dataset relationship categories (carried, not decided)
The readiness audit's categories — 1 explicit link (none exists in the dataset), **2 documentary evidence** (shared key + same parties), **3 similar, not confirmed** (e.g. S05: same order id, different issuer), 4 unrelated — are read from `SELECTED_SAMPLE_MANIFEST.json` (**read-only**) and reported unchanged. **[DEFAULT]** both 2 and 3 are comparable only in experimental mode; **[OPEN]** whether category 3 should be refused outright, and how a runtime link will ever be established (audit decisions 1 and 3: attestation list, a Backend link record, or a human-confirmed candidate).

## 6. One document, several partners
One invoice with two packing slips is two comparisons (cases IP07a/IP07b); each pair reports its own partial-shipment context; the shipments are **not summed** and no aggregate verdict exists. **[OPEN]** whether aggregation across shipments is wanted.
