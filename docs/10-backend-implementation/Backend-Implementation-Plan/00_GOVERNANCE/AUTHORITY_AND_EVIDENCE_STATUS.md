# Authority and evidence — interpretation guide

## Distinct approvals
1. **Founder-accepted domain policies D1.01–D1.30**: preserved as accepted *only within their documented scope*; not a blanket release permission.
2. **D1.31**: recommendation, not automatically promoted even if metadata is inconsistent.
3. **Stage10 11 canonical ADRs**: recommended/proposed/policy-gated; **none finalized**.
4. **Stage11 candidate SQL/OpenAPI**: design artifacts, not live migrations/implemented endpoints.
5. **Stage9**: 72 PASS, 1 expected XFAIL reference/contract evidence; product runtime acceptance **NOT_MET**.
6. **Stage12.1/2/3**: prepared planning documentation; Stage12.4 compilation is **awaiting founder acceptance**.
7. **WP acceptance** requires actual code, product tests, human review, evidence and explicit qualified signature; does not itself authorize release.
8. **Synthetic demo approval** is distinct from **real customer/provider/pilot/production** approvals.

## Evidence vocabulary
`DESIGNED_NOT_RUN`, `EXECUTED_REFERENCE_ONLY`, `EXECUTED_PRODUCT`, `REVIEWED`, `ACCEPTED_TASK`, `BLOCKED_ENV`, `BLOCKED_POLICY`, `FAILED`, `WAIVED_WITH_AUTHORITY`.

**Never convert** `DESIGNED_NOT_RUN` to PASS. A Green docs-integrity workflow is not backend CI. Agent-generated assertions are not test evidence. `TESTED_PRODUCT` without environment, commit, commands and logs is not accepted. `ACCEPTED_TASK` is not architecture or deployment acceptance.

## Fail-safe rules
- If rights/source/tenant/role/version/provenance/hold/audit are unqualified at effect-time: **deny impacted protected operation**.
- No real customer documents or unqualified provider egress; no live Finding disposition, emergency admin recovery, commercial-rule publishing without explicit authority.
- Synthetic marketplace cannot claim a real supplier or verified rights derived from unlicensed/unknown source data.
- Unknown outcome after timeout needs reconciliation, never blind replay of protected writes.
