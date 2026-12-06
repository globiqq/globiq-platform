# Stage 08 (`cmp-0.1`) → Backend contract mapping

**Status: PLANNING ONLY — a candidate mapping, not an agreed interface.** No Backend contract mentions `cmp-0.1` today (`packages/contracts/` and `docs/05-contracts/` hold only READMEs). Nothing here changes Stage 08 or the Backend. Labels: **[FACT]**, **[PROPOSAL]**, **[POLICY_GATED]**, **[INCOMPATIBLE]**, **[OPEN]**.

Stage 08 sources: `services/document-processor/ragab_nlp/comparison/` (engine, schema `comparison/contracts/cmp-0.1.schema.json`), `docs/document_comparison/COMPARISON_CONTRACT.md`, the Stage 07 contract `OUTPUT_CONTRACT.md` (`out-0.1`). Backend sources: see [`CURRENT_BACKEND_CAPABILITIES.md`](CURRENT_BACKEND_CAPABILITIES.md).

## 1. The central compatibility finding
`cmp-0.1` **cannot be stored as a Backend `ComparisonRun` or `Finding`**, and should not be. Reasons, each a **[FACT]**:
1. `ComparisonRun` is a **Backend-owned deterministic computation** over *reviewed* field values of exact versions under a *qualified rule*; its DB constraints fix `rule_id`, `rule_version` and `rule_status` to the demo rule (`comparison_demo_rule_fixed`) and `current_reliance` to `UNKNOWN`. A run that Stage 08 computed outside the Backend would be an AI-asserted outcome.
2. The architecture states the Backend must not trust AI output: AI candidates are "untrusted", and **a rule publisher authority is an open policy gate** (`WP-G-04`, G10-03).
3. `Finding` is constrained to `field = quantity`, `disposition = OPEN` (`finding_open_quantity_only`).
4. The Backend's link (O22) is an *independent human act* with a Founder-attested mapping; Stage 08's relationship is a *declared fixture assumption* or an unverified dataset candidate.

**Recommended direction [PROPOSAL, needs Founder decision D-01]:** treat `cmp-0.1` as a **non-authoritative advisory input** attached to exact document versions to *help a reviewer*, while the **Backend keeps computing its own comparison** (O23) from human-reviewed values. Details in [`HUMAN_REVIEW_ARCHITECTURE.md`](HUMAN_REVIEW_ARCHITECTURE.md).

## 2. Identity and binding
| Stage 08 field | Meaning | Backend counterpart | Compatibility |
|---|---|---|---|
| `inputs.*.source_digest` | SHA-256 of the exact PDF bytes (Intake digest, copied by Stage 07) | `DocumentVersion.digest` | **Compatible in principle** (both are SHA-256 of the stored bytes). Today the Backend digest is a *fixture* digest; real PDFs need the real-byte path (WP-M3-03/M5-01) |
| `inputs.*.document_id` (`doc_<12 hex>`) | NLP document id (for local PDFs the digest prefix; do not rely on that) | `Document.id` (UUID), `DocumentVersion.id` (UUID) | **Different spaces.** Never use as a key. Bind by **digest + the Backend's own version id supplied by the Backend** |
| `inputs.*.output_id` (`out_…`) | Stage 07 content identity | none | optional audit reference only |
| `comparison_id` (`cmp_…`) | content identity of the result, excluding input *locations* | none | usable as an **idempotency/dedup reference**; not an authority identity |
| `inputs.*.document_type` | `invoice`, `packing_slip`, `shipping_order`, `credit_note`, `purchase_order`, `goods_received_note` | `Family`: `COMMERCIAL_INVOICE`, `PACKING_LIST` only | **[INCOMPATIBLE]** vocabulary and coverage. Owner decision Q8: **no automatic `packing_slip → PACKING_LIST`**; only `invoice → COMMERCIAL_INVOICE` is allowed. Only **one** Stage 08 pair (Invoice ↔ Packing Slip) is even adjacent to the Backend's Invoice ↔ Packing List pair, and equating them is **POLICY_GATED** (D-03) |
| `pair.pair_id` | one of five closed pairs | the Backend compares one pair: invoice version + packing version under an O22 link | not equivalent; no pair mapping without D-03 |
| `engine.rules_version`, `rules_file` | NLP rule catalogue `cmp-rules-0.1.0` | `ComparisonRuleVersion` (publisher authority open) | a Stage 08 rule is **not** a Backend rule version; it is advisory |

## 3. Relationship provenance (must not be inflated)
| Stage 08 `relationship.mode` | Honest Backend meaning | Rule |
|---|---|---|
| `synthetic_fixture_assumed` | a first-party synthetic test assignment — the nearest Backend analogue is the Founder-attested **Mapping B** synthetic scope (L-051: "an authored test assignment, not proof of a real shipment or commercial relationship") | carried verbatim as provenance; **never** converted into an O22 link |
| `dataset_candidate_unverified` | no Backend analogue | advisory only; shown "unverified" |
| `unresolved` | refused by Stage 08 | nothing is sent |
| *(any)* | `independently_verified` is **always `false`** in `cmp-0.1` | the Backend DTO must keep the field and may never set it true |

A Backend `VersionScopeLink` is created only by O22 (independent reviewer, review refs, exact mapping). **Receiving a `cmp-0.1` never creates, implies or substitutes a link**, and a manifest/fixture assumption must never be presented in any Backend response as "linked" or "verified".

## 4. Outcomes
| Stage 08 `outcome` | Stage 08 `result_category` | Review implication | Backend analogue (O23 demo rule) |
|---|---|---|---|
| `MATCH` | `matched_within_checked_scope` | none by itself; **not an approval** | `MATCHED` |
| `MISMATCH` | `potential_mismatch` | reviewer should inspect | `POTENTIAL_DISCREPANCY` |
| `REQUIRES_REVIEW` | `potential_mismatch` or `insufficient_data` | reviewer decision needed (partial receipt/shipment/credit, unit on one side, untrusted row …) | no analogue (Backend: `INCONCLUSIVE`) |
| `MISSING_VALUE`, `AMBIGUOUS` | `insufficient_data` | data gap; reviewer may confirm/correct the field | `INCONCLUSIVE` / `NOT_RUN` |
| `NOT_COMPARABLE` | `not_comparable` | different unit/currency/role | `INCONCLUSIVE` |
| overall `not_run` (refusal) | `null` | nothing was compared | `NOT_RUN` (different meaning) |

Stage 08 has **six** finding outcomes and **four** result categories; the Backend has four run outcomes. **The mapping above is explanatory, not translational:** the advisory DTO keeps Stage 08's own vocabulary and the Backend never derives its `ComparisonRun.comparison_outcome` from it.

## 5. Fields, values and units
* **Fields [FACT]:** Stage 08 compares many fields (PO reference, parties, dates, item quantities, unit price, weights, currency …). The Backend's review/compare/finding path handles **`quantity` only** (fixture `IV-01`, one requested lot). All other Stage 08 findings have **no Backend home**.
* **Value states [PROPOSAL, needs D-04]:** `extracted → PRESENT`, `not_present → MISSING`, `ambiguous → AMBIGUOUS`, `unreadable → UNREADABLE`, `not_applicable → NOT_APPLICABLE`, `not_processed_failed → UNAVAILABLE`. A `value_status` that Stage 07 marks ambiguous must **never** arrive as `PRESENT`.
* **Units [FACT, important]:** the Backend rule returns `INCONCLUSIVE` unless **both** units are present non-empty strings and equal. Stage 08 by default compares unit-less numbers and flags `UNITS_NOT_STATED`. **The stricter Backend rule governs** any Backend outcome (D-05).
* **Scope [FACT]:** the Backend compares per **requested lot** under an attested scope mapping; Stage 08 aligns per **item code**. There is no lot concept in `cmp-0.1`.

## 6. Evidence
| `cmp-0.1` side field | Backend counterpart | Gap |
|---|---|---|
| `evidence_id` (`ev_…`, Stage 06, bound to the PDF SHA-256) | `evidence_ref` (UUID) in review records; extraction evidence is the constant `UNAVAILABLE / FICTIONAL_FIXTURE_NO_SOURCE_PDF` | **[GAP]** no Backend field stores a Stage 06 id or locator; WP-M5-03 contract is the owner |
| `location` (`page_number`, `block_orders`, `block_no`, `quote`, `location_precision`) | evidence read returns `original_locator_status = UNAVAILABLE` | **[GAP]** block-level only (Stage 06); a viewer can mark the block, not the word |
| `evidence_status`, `trust` (`verified_location` / `limited`) | none | must be shown to the reviewer; `limited` values must never be presented as confirmed |
| `raw_value`, `normalized_value` | `raw_value`, `normalized_value`, `uom` on `FieldCandidate` | compatible shape; **raw first** |
| `uncertainty_codes`, `trust_reasons` | `value_reason` | richer in Stage 08 |

**Rule [PROPOSAL]:** the Backend **re-verifies** that each cited `evidence_id` belongs to the exact `source_digest` of the version it stores (Stage 06 `resolve()` semantics) and **never renders a location it cannot bind to its own stored bytes**; an unbound reference is shown as "evidence unavailable", never fabricated.

## 6a. Processing quality and limitations
`processing_quality.{A,B}` (`processing_outcome`, classifier status/score/threshold, `untrusted_table_rows`, flags) and `limitations[]` must travel with the advisory record. They are **separate from outcomes and from relationship**; a Backend DTO must not collapse them into one status. `unresolved_issues[]` (`blocking` / `info`) are reviewer to-do items, not decisions.

## 7. Worked example — `IP03_invoice_packing_quantity_discrepancy`
Stage 08 result `cmp_3dc12476cb8ed871` **[FACT, read from the local run]**:

| | Document A (invoice, `inv_base`) | Document B (packing slip, `ps_short9`) |
|---|---|---|
| Item / rule | `BK-R201` / `IP-12` | `BK-R201` / `IP-12` |
| Field | `quantity` (row `p1_t1_r1`) | `quantity_shipped` (row `p1_t1_r1`) |
| Raw → compared | `10` → `10` | `9` → `9` |
| Evidence | `ev_1f468e46e29c5849`, `location_verified`, p.1 block 15 | `ev_a838096bb0d5d6b6`, `location_verified`, p.1 block 16 |
| Trust | `verified_location` | `verified_location` |

Outcome `MISMATCH` (`QUANTITY_DIFFERS`), `result_category` `potential_mismatch`, overall `potential_mismatch`, `human_review_needed: true`; the second item (`HL-K330`, 20 vs 20) `MATCH`; relationship `synthetic_fixture_assumed`, `independently_verified: false`; qualifiers `RELATIONSHIP_ASSUMED_BY_FIXTURE`, `UNITS_NOT_STATED`; both documents `processed`, no untrusted rows.

**What the Backend would do with the same two documents today [FACT, from `evaluate_quantity`]:** *not* `POTENTIAL_DISCREPANCY`. The demo rule requires a requested **lot** and a present, equal **unit** on both sides; IP03 prints neither, so the Backend answer would be **`NOT_RUN` (no lot) or `INCONCLUSIVE` (no unit)**. This is the clearest illustration of why Stage 08 is advisory: the two engines are **not equivalent** and the Backend's stricter, human-qualified path governs.

**How IP03 should enter the review workflow without claiming verification [PROPOSAL]:**
1. A trusted ingestion path stores `cmp-0.1` as an **immutable advisory artifact** bound to the Backend's exact version ids and the digests (rejecting any digest mismatch), with `relationship.mode`, `independently_verified: false`, `comparison_id` and the processing-quality block preserved verbatim.
2. A Reviewer sees it as **"AI-suggested, unverified relationship, advisory"** next to the original documents and Stage 06 evidence.
3. The Reviewer performs the *existing* human steps: field review (O20/O21), independent link (O22) with a real mapping attestation, then the Backend's own comparison (O23).
4. The advisory item changes nothing in `ComparisonRun`/`Finding`; the quantity difference becomes a Backend `Finding` only if the **Backend** rule yields `POTENTIAL_DISCREPANCY` on **reviewed** values.

## 8. The report inconsistency ("Human review needed: yes" with an empty section)
**[FACT, reproduced on IP03]** the report shows `Human review needed: yes`, a populated "What differed" section (the `MISMATCH`), and an **empty** "What needs human review" section.
* **Cause:** `reporting/report.py` builds section 8 only from `outcome == REQUIRES_REVIEW`; a `MISMATCH` is placed in section 6, a `MISSING_VALUE/AMBIGUOUS/NOT_COMPARABLE` in section 7. `overall_assessment.human_review_needed` is computed in `engine/compare.py: assess()` as *"category is not matched, or any REQUIRES_REVIEW/AMBIGUOUS/MISSING_VALUE"*. The two definitions of "needs human review" differ. This is a **presentation inconsistency, not a wrong result**: the JSON findings and category are internally consistent (`RES-4` passes).
* **Consequence for Stage 09:** the Backend must **not** read the Markdown report and must **not** derive review work from the section headings. It must use the structured fields.
* **Proposed contract rule [PROPOSAL]:** review work items = every finding whose `outcome != MATCH` (plus `unresolved_issues[severity = blocking]`); the document-level flag `human_review_needed` is advisory. A future Stage 08 change (report section = the same set; optionally an explicit `review_items[]`) is **deferred and not part of this task**.

## 9. Known limitation carried (deferred by the Founder)
The Stage 08 stage-hash snapshot test (`tests/comparison/test_boundaries_and_regression.py`) **fails on the repository copy**: of 56 pinned files, 3 (the legacy-experiment model) are intentionally absent from the repo and 23 stage/configuration files differ in content from the local snapshot (not a line-ending effect; the cause was not investigated). Recorded as a **known limitation; not fixed and not blocking** this analysis.

## 10. Fields that must never exist in a Backend DTO derived from `cmp-0.1`
`approved`, `verified`, `certified`, `compliant`, `decision`, `success`; an `independently_verified: true`; any outcome that overwrites `comparison_outcome`; any disposition (`CLOSED_*`). `cmp-0.1` itself forbids these keys (RES-2), and the Backend must keep that property.
