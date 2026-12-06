# Human Review workflow — mapped onto the existing Backend

**Status: PLANNING ONLY.** The twelve capabilities requested for Stage 09 are **mapped against existing operations**, not turned into new APIs, states or policies. Every row is classified using the Phase E vocabulary (see [`INTEGRATION_GAP_ANALYSIS.md`](INTEGRATION_GAP_ANALYSIS.md)): `REUSABLE`, `NEEDS_ADAPTATION`, `MISSING`, `BLOCKED_POLICY`, `BLOCKED_CONTRACT`. Operation ids are Stage 6 ids ([`STAGE6_OPERATIONS.csv`](../../09-backend-architecture/Backend-Architecture/06_Interactions_and_API_Contracts/registers/STAGE6_OPERATIONS.csv)).

## 1. The twelve capabilities

| # | Capability | Existing Backend mechanism | What is missing | Class |
|---|---|---|---|---|
| 1 | **Review case creation, exact document versions** | `TradeCase` (O09) + immutable `DocumentVersion` (O12/O13); every review/link/comparison record carries organization, case, document, version id, digest | nothing structural; real (non-fixture) bytes and NLP-processed versions | `REUSABLE` (+ ingress, below) |
| 2 | **Reviewer access and authorization** | `Role.REVIEWER` membership; independence from all recorded makers (`independent_people`); qualified scoped facts (`review_authority.qualified_facts`); case grants; O35 hold check; read grants `DocumentReadGrant`/`EvidenceReadGrant` | live authority is **uncommissioned** (fixture-signed grants); reviewer confidentiality for real customers (`WP-G-07`) | `REUSABLE` synthetic · `BLOCKED_POLICY` for real data |
| 3 | **Original document and Evidence visualization** | O14 source read, O15 evidence read (exact verified JSON); Stage 06 provides block-level evidence ids + annotated PDF on the NLP side | evidence locator is `UNAVAILABLE`; no viewer; no storage of Stage 06 ids/locators; WP-M5-01/M5-03 | `BLOCKED_CONTRACT` |
| 4 | **Inspect matching/mismatching fields** | O25 comparison detail (Contributor/Reviewer: `comparison_outcome`), O28 finding detail; Stage 08 findings as advisory | per-field detail beyond `quantity`; HTTP routes; advisory storage; UI | `NEEDS_ADAPTATION` + `MISSING` |
| 5 | **Review ambiguous / insufficient data** | `FieldCandidate.value_state` includes `AMBIGUOUS`, `MISSING`, `UNREADABLE`, `UNAVAILABLE`; Stage 07/08 carry the same states with reasons | state mapping approval (D-04); review of states other than a present `quantity` | `NEEDS_ADAPTATION` |
| 6 | **Reviewer comments and explanations** | none — `ReviewEvent`/`CorrectionProposal` hold no free text | free-text policy (data classification, "no raw documents in audit"), bounded structure | `MISSING` · `POLICY_GATED` |
| 7 | **Confirm or reject extracted information** | confirm: O21; correct: O20 (proposal, original never mutated) | **reject** has no operation; only `quantity` on `IV-01` | `NEEDS_ADAPTATION` (confirm/correct) · `MISSING` (reject) |
| 8 | **Clarification request / escalation** | none in the Stage 6 catalog | would be a new operation and policy | `MISSING` · `BLOCKED_POLICY` (no existing policy permits it) |
| 9 | **Record review decisions** | field-level: `ReviewEvent`; link: `VersionScopeLink`; finding: `Finding` (OPEN) | finding **disposition** O29/O30 | field/link `REUSABLE` · disposition `BLOCKED_POLICY` (`WP-G-01`) |
| 10 | **Immutable comparison history, auditable review events** | append-only models; `CommittedIntent`/receipt per effect; atomic audit (O41); replay vs conflict semantics | audit rows for the *advisory* artifact (new write) | `REUSABLE` |
| 11 | **Stale comparison results on document revision** | O36 derived `CURRENT`/`STALE`; qualified for IV-01→IV-02 only; unknown ⇒ `Unavailable` | other lineages; advisory staleness derivation | `NEEDS_ADAPTATION` |
| 12 | **Explicit recheck and reassessment** | O24 in **Draft PR #76** (not accepted); original O23 | acceptance of #76; Stage 08 re-run trigger | `BLOCKED_POLICY` (acceptance pending) for the Backend part |

## 2. The reviewer's journey (recommended, using only existing operations plus the advisory read)
1. **Intake.** Contributor commits exact versions (O12/O13). *Existing.*
2. **Processing.** Backend orchestrates NLP 01–07 for the exact version (O16 → O18). *Ingress missing: [`INTEGRATION_GAP_ANALYSIS.md`](INTEGRATION_GAP_ANALYSIS.md) G-01.* Candidates are **untrusted**.
3. **Advisory.** When a relationship is *declared*, Stage 08 runs and its `cmp-0.1` is stored as an immutable advisory artifact bound to both versions. *New write; FLV-7.*
4. **Reviewer reads** (rights-filtered, hold-checked, audited): original, candidates with raw values and states, Stage 06 evidence refs, the advisory findings with their `trust`, `processing_quality`, `unresolved_issues`.
5. **Field review.** O21 confirm, or O20 correct → O21 confirm; independent of the makers. *Existing, `quantity` only.*
6. **Link.** O22 confirm the exact version/scope link (independent human act, with a real mapping attestation). *Existing.* The advisory's `synthetic_fixture_assumed` provenance never substitutes for this.
7. **Comparison.** O23 request; the Backend rule runs on **reviewed** values. *Existing; demo rule only.*
8. **Finding.** O27 immutable `OPEN` Finding when the Backend outcome is `POTENTIAL_DISCREPANCY`. *Existing.*
9. **Disposition.** Disabled (`WP-G-01`). A UI may show an *uncommitted note*, never set `CLOSED_WITH_REASON`.
10. **Revision.** A new version makes earlier runs `STALE` (O36), never inherits review/link; fresh review + link, then explicit O24 recheck. *Existing / PR #76.*

## 3. Worked case — `IP03` (invoice 10 vs packing slip 9, `BK-R201`, `IP-12`)
| Step | What happens | Authority |
|---|---|---|
| Stage 08 result | `MISMATCH` / `potential_mismatch`, `human_review_needed: true`, relationship `synthetic_fixture_assumed`, `independently_verified: false` | advisory |
| Backend stores | immutable advisory record: `comparison_id`, both digests, finding list, evidence ids, quality block, relationship provenance verbatim | none |
| Reviewer sees | "AI-suggested, relationship unverified": item `BK-R201` 10 vs 9, evidence p.1 blocks 15/16 (`location_verified`), `UNITS_NOT_STATED` | read only |
| Reviewer acts | confirms/corrects the `quantity` candidates (O21/O20), then confirms the link (O22) — which for fixtures is the Founder-attested synthetic Mapping B | Backend, independent human |
| Backend compares | O23 demo rule needs a **lot** and a **unit**; IP03 has neither ⇒ `NOT_RUN`/`INCONCLUSIVE`, **not** `POTENTIAL_DISCREPANCY` | Backend |
| Outcome for the reviewer | the advisory says "difference worth reviewing"; the Backend says "inconclusive: unit/lot missing" — the reviewer must resolve the data gap (e.g. correct the candidate unit) before any Finding can exist | human |
| Finding | none unless the Backend rule later yields `POTENTIAL_DISCREPANCY`; then `OPEN` only | Backend |

The example shows the property the Founder asked to preserve: **a synthetic relationship never becomes "independently verified"**, and the advisory result never turns into a Backend decision.

## 4. What the Reviewer must never be able to do
Set a Finding to closed (until WP-G-01) · approve a document or a comparison · turn an advisory `MATCH` into a Backend `MATCHED` · edit a historical outcome, evidence or freshness · reuse a previous version's review or link on a new version · read evidence/original they hold no grant for.
