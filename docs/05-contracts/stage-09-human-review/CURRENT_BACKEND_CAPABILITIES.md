# Current Backend capabilities (read-only inspection)

**Status: PLANNING EVIDENCE ONLY.** Nothing in this file approves, promotes or implements anything. Labels: **[FACT]** read in code or a pinned record on the baseline; **[DOC-ONLY]** described in the plan or architecture but not in code; **[NOT-SUPPORTED]** absent; **[SYNTHETIC]** exists only as test infrastructure for fixtures, not a product capability.

Baseline inspected: `main` at `a0d33c0` (PR #77 merged). Unmerged work **not** part of that baseline: Draft PR #76 (WP-M4-02 explicit recheck, head `20b4093`). *Update 2026-12-18:* PR #76 has since been merged, and the HTTP surface line in §1 was re-read against the current routes; this file was **not** otherwise re-inspected, so the rest remains as of `a0d33c0`. Sources are cited through the [source-of-truth index](../../10-backend-implementation/source-of-truth/README.md); where the code and a record disagree the record's own wording is quoted, and the disagreement is listed in §6.

## 1. The governing facts

* **[FACT]** The Backend owns the human review lifecycle. The architecture's own sentence: *"TradeCase → Invoice DocumentVersion + PackingList DocumentVersion → AI field candidates (untrusted) → independent ReviewEvents on exact versions → independent version/scope Link → explicit Compare Request → immutable ComparisonRun + Finding(s)"* ([Stage 11 design doc 08](../../09-backend-architecture/Backend-Architecture/11_Detailed_Backend_Design/docs/08_REVIEW_LINK_COMPARISON_AND_FINDINGS.md)). **Human Review is therefore not a green-field system; Stage 09 must reuse it.**
* **[FACT]** All of it is **internal, first-party, synthetic, non-production**. M3 closed `M3_CLOSED_WITH_LIMITATIONS_SYNTHETIC_ENGINEERING_ONLY` (L-072); human QA is `NOT_PERFORMED — WAIVED_FOR_SCOPE` (W-002); "no customer-data, external-provider, operational, commercial, regulatory, demo release, real pilot, production or deployment authority" is granted ([M3 exit record](../../10-backend-implementation/source-of-truth/M3_EXIT_RECORD.md)).
* **[FACT]** `apps/api/README.md` still says "directory architecture only; no API server or production DB exists here yet". That sentence is **stale** (the code below exists); it is listed in §6, not corrected here.

## 2. What exists in code (`apps/api/src/globiq/`)

| Area | Operation (Stage 6 id) | Implemented in | Evidence/status | Notes that matter to Stage 09 |
|---|---|---|---|---|
| Identity, organization, membership, roles | O01–O05 | `platform/identity/`, `membership/` | merged M2 | roles `CONTRIBUTOR`, `REVIEWER`, `VIEWER`, admin; sessions via Django auth |
| Trade case | O09–O11 | `trade_execution/cases/` | WP-M3-01 accepted | **HTTP**: `POST/GET /api/v1/trade-cases`, `GET /api/v1/trade-cases/<id>` |
| Immutable document versions | O12–O13 | `documents/{models,services}.py` | WP-M3-02 accepted | **HTTP**: `POST …/trade-cases/<id>/document-uploads`, `POST …/document-uploads/<id>/commit`. Families are **only** `COMMERCIAL_INVOICE`, `PACKING_LIST`. Uploads are bound to **fixtures** (`fixture_id`, digest, byte count) |
| Private source / evidence read | O14–O15 | `source_read.py`, `evidence_read.py`, `private_source.py` | WP-M3-03/04 accepted | internal service calls only; evidence returns exact JSON with `original_locator_status = "UNAVAILABLE"` |
| Maker / provenance | O31 | `provenance.py`, `provenance_models.py` | WP-M3-04 accepted | "maker" = who prepared the version; drives reviewer independence. Live assessor **deferred** |
| Extraction request, candidates | O16–O19 | `extraction*.py`, `mock_extractor.py` | WP-M3-05 accepted | producer is the **local mock** `globiq.local.mock-syn-v1` (no model, no file I/O). 12 field keys (`supplier_name … gross_weight`); value states `PRESENT / NOT_APPLICABLE / MISSING / AMBIGUOUS / UNAVAILABLE / UNREADABLE`; **evidence is a constant** `UNAVAILABLE / FICTIONAL_FIXTURE_NO_SOURCE_PDF`. **No NLP ingress** |
| Field correction and review | O20, O21 | `documents/review.py`, `review_models.py`, `scope_review*.py` | WP-M3-06 accepted (bounded O20/O21) | `CorrectionProposal` and `ReviewEvent` are append-only; **only the `quantity` field**, fixture `IV-01`; reviewer must be `Role.REVIEWER`, independent of every recorded maker, with current provenance/rights/hold revisions |
| Version-to-scope link | O22 | `links/`, `link_authority.py` | WP-M3-07 S1+S2 accepted | `VersionScopeLink` is immutable and bound to exact invoice+packing versions, digests, attempts, coverage and a **Founder-attested synthetic Mapping B**; "not proof of a real shipment" (L-051) |
| Comparison | O23 | `comparison/services.py`, `models.py` | WP-M3-08 accepted (demo rule only) | **Backend-owned, deterministic.** `ComparisonRun` DB constraints pin `rule_id = demo_quantity_lot`, `rule_version = demo-v0.1-not-qualified-for-trade`, `rule_status = DEMO_TEST_ONLY_NOT_QUALIFIED_FOR_TRADE`, `freshness_at_creation = CURRENT`, `current_reliance = UNKNOWN`. Outcomes `NOT_RUN / INCONCLUSIVE / MATCHED / POTENTIAL_DISCREPANCY`. Compares **reviewed** `quantity` for one requested lot; unit must be present and equal else `INCONCLUSIVE` |
| Finding | O27, O28 | `findings/` | WP-M3-09 accepted | `Finding` is append-only; DB constraint `finding_open_quantity_only` allows **only** `field = quantity`, `disposition = OPEN`. Detail read needs a distinct disclosure grant |
| Recipient-safe projections | O25, O26 | `comparison/projection_queries.py`, `recipient_dtos.py`, `comparison_projection_authority.py` | WP-M3-10 accepted | Contributor/Reviewer: `comparison_outcome` detail; Viewer: `execution_state`, `freshness` only; stale-history disclosure excluded; unknown audit applicability denies |
| Hold / reliance guard | O35 | `platform/decision_qualification/` | WP-M3-11 accepted | default-deny; **live authority uncommissioned** → `UNKNOWN`, never `VERIFIED_NO_HOLD` outside tests |
| Freshness | O36 | `comparison/freshness.py` | **WP-M4-01 merged (PR #75)**, L-074/075/076 | derived `CURRENT` / `STALE` from exact committed version lineage; qualified **only** for the approved IV-01 → IV-02 lineage, any other lineage is `Unavailable` (fail closed); never rewrites history, never re-runs |
| Transactional audit and idempotency | O41 | `platform/audit/` | WP-M2-05 accepted | every protected effect commits with its audit/receipt (`record_applied`); same key + same intent replays, changed intent conflicts; no raw documents in audit |

**HTTP surface [FACT, re-read from `config/urls.py` and the module `urls.py` files on 2026-12-18]:** `auth/` (csrf, login, session, logout), `membership/` (organizations, invitations, accept, role, status), `api/v1/trade-cases`, the two document-upload routes, and **five read-only reviewer GETs** (comparison detail, lifecycle summary, finding, version metadata, version-scope link state). **No HTTP route exists for compare, review, link or finding creation, recheck, extraction or catalogue**; those are service functions exercised by the PostgreSQL product tests under `tests/integration/postgres/wp_m3_*`, `wp_m4_01`.

**Web app [FACT]:** `apps/web` calls the Backend only for authentication; the dashboard's "Human Review", "Discrepancy detected", "Compliance 92 % … UCP 600" items are **static mock data** (`dashboardData.js`). They are not backed by any Backend record and must not be mistaken for capability.

## 3. What is documented but not implemented [DOC-ONLY]

| Item | Source status |
|---|---|
| **O24 explicit recheck** | Draft PR #76, **not merged, not accepted**: Founder verification "not yet given" (`evidence/product-runtime/wp-m4-02.md` on the PR branch). Depends on WP-M4-01 + WP-M3-07 |
| **O29 ProposeFindingDisposition / O30 RecordFindingDisposition** | `WP-G-01`, gate `BLOCKED_POLICY`: "no mutation endpoint until approved"; G10-04 must define actor, reason taxonomy, evidence sufficiency, conflict rules, audit rights |
| Non-demo comparison rules | `WP-G-04` `BLOCKED_POLICY` (publisher authority G10-03); "test-only rules cannot issue verified customs/LC/banking claims" |
| Late-maker provenance, triage, scoped hold, idempotency recovery, race regression | WP-M4-03 … M4-07, not started |
| Storage lifecycle, job dispatcher, **extraction contract & offline evaluation**, **provider boundary** | WP-M5-01 … M5-04 (`WP-M5-03` is the Backend ↔ AI contract: "adapter accepts scoped exact-version request, returns candidates and uncertainty"); not started; M5-04 gate `EGRESS_DISABLED_UNTIL_RIGHTS` |
| Typed frontend contract and safe UI states | WP-M5-08, depends on WP-M3-10, M5-07, M4-01 |
| Other document families (15 target categories, receipt subtypes) | `WP-G-09` deferred; "target categories, not implemented" |

## 4. What is **not supported** [NOT-SUPPORTED]
Real customer documents and real data (WP-G-03) · real reviewer confidentiality boundary (WP-G-07) · any NLP/Document-Processor ingress, including `out-0.1` and `cmp-0.1` · fields other than `quantity` in review, comparison and finding · a free-text review comment, a reject-extraction decision, a clarification request or an escalation (no Stage 6 operation exists for any of them) · live authority, live O35, deployment, production RLS · a review UI.

## 5. Synthetic infrastructure versus product functionality
Everything in §2 passed **disposable-PostgreSQL product tests** with fixtures, signed-fixture "grants" (`signature` columns), a Founder-attested Mapping B and a mock extractor. That is *accepted internal synthetic engineering scope*. It is **not** a production-ready review system: authority sources are uncommissioned, rights are fixture grants, and the only data are fictional fixtures. Stage 09 planning must keep that distinction visible in every document it produces.

## 6. Disagreements and stale statements found (recorded, not fixed)
1. `apps/api/README.md` "no API server" versus code and M3 acceptance (stale). *Refreshed 2026-12-18.*
2. `docs/README.md` still labels `10-backend-implementation` "not implemented" (stale relative to M3/M4-01). *Refreshed 2026-12-18.*
3. Backend family names (`COMMERCIAL_INVOICE`, `PACKING_LIST`) versus NLP types (`invoice`, `packing_slip`); the owner decision "no automatic `packing_slip` → `PACKING_LIST` mapping" (Q8) is still in force.
4. The pair `Invoice ↔ Packing List` of the Backend is **not** one of the five closed NLP pairs (`config/comparison_pairs.json`).
5. PV-05 gross weight stays `UNRESOLVED_REFERENCE_DISCREPANCY` (M3 exit record).
