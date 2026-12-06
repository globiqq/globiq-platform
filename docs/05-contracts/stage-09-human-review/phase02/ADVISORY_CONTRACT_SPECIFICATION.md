# Phase 02 — advisory boundary contract specification

**Status: CANDIDATE. Not approved, not published, not a Backend contract.** It records what was implemented in `packages/contracts/stage09_advisory/` and what that implementation does and does not mean. It is not a verification, an approval or a risk acceptance, and it creates no ledger entry. Decisions D-01 to D-17 remain `OPEN`; this contract implements only the bounded direction authorized for this work package (advisory isolation, Q8 preserved, no invented units or values) and approves nothing else.

Baseline: Phase 01 commit `b617f26` on `main` `2ea8f5e5ca13aeb23c514afd9ddb02ef4b77e113`.

## 1. Purpose
Stage 08 produces `cmp-0.1` results. The Backend owns the review lifecycle and does not trust AI output (`STAGE08_TO_BACKEND_CONTRACT_MAPPING.md`). This contract is the **boundary representation** that lets a `cmp-0.1` result be *checked* for structural and semantic compatibility and *shown as advice* without becoming Backend authority.

An advisory document is **never**: a Backend `ComparisonRun`, a Backend `Finding`, a completed human review, a verified document relationship, or a regulatory or commercial approval. The Backend comparison engine is untouched.

## 2. What a document contains
(Authoritative shape: `advisory-boundary.schema.json`. Field paths come from the real Stage 08 schema; nothing is invented.)

| Block | Content | Source |
|---|---|---|
| `advisory_contract` | `globiq.stage09_advisory` / `stage09-advisory/1` (constants) | this contract |
| `advisory_id` | `adv_` + 16 hex, a deterministic hash of the contract version, the source comparison id and the two source digests | derived |
| `authority` | `class = ADVISORY_NON_AUTHORITATIVE`; `backend_comparison_run`, `backend_finding`, `human_review_completed`, `relationship_independently_verified` all constant `false`; `granted_authority = NONE` | constants |
| `source` | source contract name and version (`cmp-0.1`), `comparison_id`, engine rules version, pair id, overall status, result category, the source's own `human_review_needed`, qualifiers | `cmp-0.1` |
| `documents[2]` | role; **source** document id, output id, SHA-256 digest, document type, processing outcome, `usable`; `family_mapping` (taxonomy object); `backend_binding` | `cmp-0.1` inputs |
| `relationship` | mode, label, basis, `independently_verified` (constant `false`), `backend_link = NOT_A_BACKEND_LINK` | `cmp-0.1` |
| `findings[]` | per finding: source finding id, rule id, scope, item key, original outcome and category, reason codes, qualifiers, `review_required_by_source`, `quantity_semantics`, both sides (field id, path, `present`, raw / interpreted / normalized value, extraction state, evidence id, status, trust, location), and `mappings` | `cmp-0.1` findings |
| `unresolved_issues[]` | the source's issues (code, severity, detail) | `cmp-0.1` |
| `mapping_summary` | counts per mapping status, `unresolved_backend_bindings`, `pair_displayable_against_backend`, `open_decisions` | derived |
| `validation` | `status = VALID`, `source_contract_version = cmp-0.1`, `errors = []` | derived |

Source identity and Backend identity are **different spaces**. `source_document_id` (`doc_<hex>`) and `source_output_id` (`out_<hex>`) are NLP ids. `backend_binding` is always `{status: UNRESOLVED, reason: NO_BACKEND_VERSION_MAPPING, document_version_id: null}`: the adapter never generates, guesses or copies a Backend document-version id, and the schema rejects any non-null value.

`review_required_by_source` is computed from the **structured** finding outcome (`outcome != MATCH`), never from the Markdown report (`STAGE08_TO_BACKEND_CONTRACT_MAPPING.md` §8). The source's document-level `human_review_needed` flag is carried as advisory.

## 3. Validation: what is rejected
`validate_source()` returns stable error codes; `adapt()` returns `valid = false`, `advisory = None` and those errors (never a partial document):

| Code | Case |
|---|---|
| `NOT_AN_OBJECT`, `MISSING_KEY`, `BAD_INPUT`, `BAD_FINDING`, `BAD_SIDE`, `BAD_OVERALL`, `BAD_ELIGIBILITY` | structural defects of the source |
| `UNKNOWN_SOURCE_CONTRACT`, `UNKNOWN_SOURCE_VERSION` | anything but `globiq.document_comparison` / `cmp-0.1`; checked first, nothing else is trusted afterwards |
| `BAD_COMPARISON_ID` | not `cmp_` + 16 hex |
| `MISSING_DIGEST` | a usable input without a SHA-256 digest |
| `MALFORMED_DIGEST` | not 64 lowercase hex characters |
| `BAD_EVIDENCE_ID`, `BAD_EVIDENCE_STATUS` | not `ev_` + 16 hex; status outside the Stage 06 vocabulary |
| `BAD_RELATIONSHIP_MODE` | outside `synthetic_fixture_assumed`, `dataset_candidate_unverified`, `unresolved` |
| `RELATIONSHIP_CLAIMED_VERIFIED` | `independently_verified` other than `false` |
| `APPROVAL_LIKE_KEY` | `approved`, `verified`, `certified`, `compliant`, `decision`, `success`, `disposition`, `approved_by`, `verified_by` anywhere |

A hand-written validator is used (the Backend lock has no `jsonschema`). A test proves it agrees with the **real** Stage 08 JSON Schema on all seven fixtures and rejects what that schema rejects.

## 4. Validation examples
* **Valid:** `ip04` (partial shipment): valid; advisory validates against the schema; `pair_displayable_against_backend = false`.
* **Refused source stays refused:** `g11` (a document was not processed) and `g13` (no relationship) produce an advisory with `overall_status = not_run`, **no findings**, and a blocking unresolved issue; nothing is invented to fill the gap.
* **Rejected:** `schema.version = "cmp-0.2"` → `UNKNOWN_SOURCE_VERSION`; `source_digest = "abc"` → `MALFORMED_DIGEST`; an unusable digest removed → `MISSING_DIGEST`; `evidence_id = "ev_xyz"` → `BAD_EVIDENCE_ID`; `independently_verified = true` → `RELATIONSHIP_CLAIMED_VERIFIED`; an added `approved` key → `APPROVAL_LIKE_KEY`.
* **IP03 (previously analysed):** invoice 10 versus packing slip 9, `QUANTITY_DIFFERS`, source outcome `MISMATCH`. In the advisory: both raw values preserved as the strings `"10"` and `"9"`, `review_required_by_source = true`, outcome mapping `UNSUPPORTED` (no Backend outcome derived), units `POLICY_BLOCKED` (`UNITS_NOT_STATED`), scope `UNMAPPED` (item code versus lot), `authority.backend_finding = false`. Run `python3 tests/contracts/stage09_advisory/demo_ip03.py`.

## 5. Schema and versioning policy
* JSON Schema draft 2020-12, version constant `stage09-advisory/1`, `additionalProperties: false` throughout; a document of another version is rejected, not interpreted.
* Digests `^[0-9a-f]{64}$`, evidence ids `^ev_[0-9a-f]{16}$`, ids `^adv_[0-9a-f]{16}$` / `^cmp_[0-9a-f]{16}$`.
* A `noDecisionKeys` rule forbids the approval-like property names on every object that can carry data.
* **Any** property or status change is breaking and needs a new `stage09-advisory/N`, new tests and consumer review. Only source contract `cmp-0.1` is accepted; no best-effort handling of unknown versions.
* The Stage 08 schema was **not** changed to simplify this contract; no existing schema, snapshot or protected NLP file was modified.

## 6. What this contract does not do
It does not persist anything, add an endpoint, call the Backend, bind a document version, create or imply a `VersionScopeLink`, approve a document family, convert a unit or value, or derive a Backend outcome. Ingestion of an advisory (a protected write needing FLV-7 evidence) is not implemented and not authorized.

## 7. Remaining policy and contract dependencies
| Dependency | Why it matters here | Status |
|---|---|---|
| D-01 (advisory vs rule promotion vs run storage) | the contract assumes option A (advisory input); it is a recommendation, not an approval | `OPEN` |
| D-03 / Q8 (family and pair mapping) | `packing_slip` stays `POLICY_BLOCKED`; no pair is displayable | `OPEN` |
| D-04 (value-state mapping) | quoted as a proposal; every value state stays `REQUIRES_DECISION` | `OPEN` |
| D-05 (unit policy) | missing units are `POLICY_BLOCKED`; no unit is invented or converted | `OPEN` |
| D-10 / D-11 and WP-M5-01/03 (evidence and transport) | evidence ids cannot be dereferenced; version binding cannot be resolved | `BLOCKED_CONTRACT` |
| WP-G-01, WP-G-04 | no disposition, no rule publisher | `BLOCKED_POLICY` |
| An ingestion write path for advisories (S09-WP-4) | persisting an advisory | not authorized; needs migration and FLV-7 |
