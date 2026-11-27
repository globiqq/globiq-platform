# 15 — End-to-End Walkthroughs Under Failure

## W-01 Compare request timeout after successful commit
1. Eligible Contributor requests Compare of `Invoice v1 ↔ Packing List v1` in exact lot/scope with key K1.
2. Backend checks role, rights, qualified review, independent link, rule, current hold, expected revisions.
3. DB commits C1 outcome and mandatory audit; HTTPS response drops.
4. Client retries K1 with identical scoped payload. Backend resolves K1 → C1; no duplicate run. `UNKNOWN` exposed while reconciliation if commit cannot yet be established.
5. A later genuine Re-check requires new K2 after new eligibility checks.

## W-02 AI worker returns old result after Invoice v2
1. Queue contains extraction attempt A1 for Invoice v1.
2. Invoice v2 committed while worker still running. A1 returns.
3. Result must be attributable only to v1/digest/pipeline; cannot overwrite or approve fields for v2.
4. Comparisons based on v1 become `STALE` as appropriate; no automatic new Link or Review.

## W-03 New provenance evidence while Review approval page open
1. Reviewer opens Invoice v1 at provenance revision P1.
2. Qualified evidence/triage activates authoritative Hold P2.
3. Reviewer attempts approval using stale expected P1.
4. Backend checks current P2 and Hold at effect: deny/hold and write appropriate evidence; frontend refreshes without leaking protected maker details.
5. Independent qualified Reviewer performs requalification; no direct “Admin override”.

## W-04 Private PDF blob missing after DB restore
1. DB shows DocumentVersion v1 and ReviewEvent R1, but object digest not found.
2. ReadEvidenceArtifact and new extraction blocked for that object; show evidence unavailable, not fictional page/quote.
3. Restore object snapshot and verify digest + tenant+lineage; run hold/rights invariants before reactivation.
4. R1 historical record remains historically truthful, but current reliance must not presume accessible evidence if qualification requires source.

## W-05 External AI provider timeout / 429
1. Authorized synthetic job created with scoped rights and budget.
2. Provider 429 -> bounded defer according to policy; provider timeout with possible acceptance -> `REMOTE_OUTCOME_UNKNOWN`, no blind duplicate charge/processing.
3. Independent protected trade-case UI remains available if DB/policy healthy; extraction not represented as completed.
4. Job reconciler with provider query or manual operator action; no AI approval.

## W-06 Cross-tenant ID enumeration
1. Attacker in Org A guesses Org B comparison ID/list count.
2. Backend scopes authorization and uses minimal projection; does not reveal resource existence or associated metadata.
3. Alerts/diagnostics log generic denial and restricted incident correlation, not raw invoice contents.

## W-07 Finding closure/rule publish or recovery attempted without authority
1. Endpoint/operation exists in candidate contracts but has no qualified policy authority.
2. Execution refused; no admin fallback, no universal recovery operator, no “demo approved”.
3. Escalate founder + competent domain/rights authority at actual implementation gate; meanwhile synthetic nonconsequential flows continue.
