# 04 — Stage 3: Workload & capacity model (symbolic, evidence-first)

## Workload lanes
1. **Interactive protected API**: membership, list/open Case, read candidate/summary, review, link, compare request. Measure per-operation p50/p95/p99 response latency; not a single global average.
2. **Background document processing**: file intake, virus/safe-content handling, OCR/extraction, evidence normalization, retries. Separate queue wait from processing execution.
3. **Persistent records**: file versions, extracted candidates, history, link/compare snapshots, holds, audit, backups. Measure growth and restore integrity.
4. **Marketplace browse**: synthetic browse list/detail, page-size distribution and catalog refresh; **not search queries**.
5. **Human qualification**: independent review duration, rework burden, unclear-evidence rate and findings resolution; a cost/latency component independent of CPU.

## Symbolic workload equations — no forecasts asserted
Let `C_d` = actual cases/day, `D_c` = actual document *versions*/case including replacements, `P_d` = pages per version, `J_d` = processing job attempts per version, `K_c` = explicit eligible comparison runs per case, `R_v` = viewer-summary reads/day, `F_d` = file bytes per version. All unknown today.

- `uploaded_versions/day = C_d × D_c`.
- `pages_to_process/day = uploaded_versions/day × P_d` (stratify by document type and percentiles; mean-only masks peaks).
- `processing_attempts/day = uploaded_versions/day × J_d`; retries and duplicate delivery must be modeled explicitly.
- `document_bytes/day = uploaded_versions/day × F_d` before replicas/backups/audit and expiry.
- `comparison_runs/day = C_d × K_c`; **never** infer automatic re-check from v2 upload.
- `read_requests/day = interactive_case_reads + R_v + authorized_detail_reads + catalog_browse_reads` (collect separately).
- `arrival_rate_at_peak` requires measured peak concentration **and a declared time window**; do not equate daily active users with concurrent requests or RPS.
- For stable processing, required effective throughput must keep up with incoming eligible work plus retry volume, but worker concurrency and provider ceilings must be measured; Little's Law or queue formulas need validated assumptions.
- `cost_per_qualified_case = (compute + storage + provider + network + observability + review + correction + support attributable cost) / qualified_complete_cases` with denominator and attribution specified; not current price or financial forecast.

## Required load profiles (not numerical tests yet)
| Profile | Scope | Key failure pressure |
|---|---|---|
| LP-01 Solo Preview | founder uploads synthetic docs, sees candidates, no qualified self-review | Maker-checker bypass pressure |
| LP-02 Two-person review | Contributor uploads both; independent Reviewer approves/link, Contributor compares | end-to-end correctness |
| LP-03 Multi-maker | two makers prepare different docs; independent link confirmer required | actor independence |
| LP-04 Version burst | v1 reviewed; v2 upload and explicit recheck during concurrent reads | stale/version races |
| LP-05 Provider degraded | extraction timed out/ambiguous; later retry or unavailable | queue backlog, unknown outcome |
| LP-06 Revocation & Hold | access revoked or provenance hold while jobs are queued | stale authorization/use after revoke |
| LP-07 Browse catalog | many reads of synthetic products, source version changes | pagination freshness/caching leakage |
| LP-08 Recovery | database/doc store restored with last-admin holds | lineage integrity/RPO/RTO |

## Capture plan / data ethics
Instrument request type, environment, scoped org pseudonymous ID, document type, page count, file bytes, queue wait, processing duration, provider response/errors, resource rights decision, read-projection type, comparison outcome/freshness, retry count, cost class. Avoid raw content, identifiers and personal data in generic logs. Collect only approved permitted sample documents.

## Current evidence and testability
`registers/BE_WORKLOAD_INPUTS.csv` holds **18 unknown inputs**. No measured `RPS`, `p95`, payload percentiles, provider caps, actual concurrent customers, chosen hosting, API token rates, retention policies or live budget are supplied. A historical 20-shipment/month **pricing thought experiment** is not reliable workload evidence. No numeric SLO/cost/availability or infrastructure topology may be frozen from this model.
