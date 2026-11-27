# 17 — Contract & Negative Test Plan

See `registers/STAGE6_CONTRACT_TESTS.csv` for executable-target scenario rows, owners, proof and seam refs. **No runtime tests executed.** Local static QA will validate JSON examples against chosen schemas, CSV completeness and ZIP digests only.

## Test layering
1. **Static contract checks**: JSON Schema syntax, fixture validity, required field checks, no viewer leakage keys; document cross-references.
2. **Provider/consumer contract tests**: FE accepts pending/unknown/held/stale states; AI returns version-specific proposals; Backend validates producer identity and evidence provenance.
3. **Integration tests**: protected write + audit, tenant checks, v2 stale without auto-run, review/link/compare dependencies, catalog release isolation.
4. **Security/abuse tests**: role forgery, IDOR/BOLA, Viewer detail escalation, signed source URL leakage, provider egress without rights, recovery two-account same human, malicious AI/PDF prompt content.
5. **Concurrency/failure tests**: last-admin race, cross-org membership race, review vs maker amendment, queued extraction vs revoked rights, compare vs hold, duplicate retries/unknown remote outcome, stale projections.
6. **Capacity/operability tests** after real work: p95 interactive and processing latency, error budgets, concurrency, dataset growth, no invented thresholds.

## Golden-path acceptance proof order
- P0: guarded synthetic case, v1 upload, AI candidate with UNAVAILABLE evidence represented truthfully, authorized independent review, explicit exact pair scope link, qualified or NOT_RUN compare, v2 stale, explicit recheck, protected source access, catalog list/detail synthetic labels.
- P0: negative cases and oracle; unauthorized cross-org, Viewer detail and Admin-only document denial, self maker approval, unqualified rule/line mapping, no auto run, hold revision races.
- P1: recovery proof, Finding disposition, external exports remain blocked until qualified business/legal decision; build exact tests only after gate.

## Contract freeze is not runtime readiness
Signoff needs owner review of payloads and error semantics. A JSON Schema validator passing a synthetic fixture is **not** evidence that OCR ran, rights exist, the FE can consume, or the API is safe under concurrency. Aya records test code, version, run environment, result, attachments and defect tracking when implementation exists.
