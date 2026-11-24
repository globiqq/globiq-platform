# SD-07 Quality / Reliability Architecture — falsifiable candidates

## Quality drivers inherited from SD-01
- Data isolation & rights AD-01; delegated authority AD-02; provenance AD-03; multi-axis status AD-04.
- Bounded AI AD-05; useful AI/non-AI comparison AD-06; partial external failures AD-07.
- SD-01 has 30 candidate QAS; this SD-07 layer links them to 14 quality fitness activities, not to invented acceptance thresholds.

## End-to-end observability design (conceptual)
Every candidate workflow should be explainable through a human-auditable trail: request reference, current rights determination, source revision, observation/response status, pending/scope, human decision and known unknowns. Sensitive data should not be logged unnecessarily. No assumption of a distributed tracing vendor or metrics stack.

## Availability and degradation
External lookup, AI extraction and message transport can fail separately. Research alternative should define safe degraded behavior: pending/manual, source attribution, no lost observation. For the unselected O2 deployment exploration, do not claim independent module deployment; a separate AI worker O3 may be evaluated later if latency/scale demand tests justify it.

## Performance/capacity measurements to collect
User load model, peak concurrency, document page/size distribution, languages and OCR failure rate, provider timeout and cost distribution, latency percentiles, acceptable manual turnaround, data retention cost, quotas and fair use. **No numeric SLA, RTO, RPO, latency budget or throughput target is approved**. Record service objectives explicitly only after stakeholder needs and budgets are quantified.

## Verification layers
1. Desk/diagram analysis cannot prove performance or security.
2. Fixture-level tests on synthetic or appropriately permissioned records, with positive/negative/unknown outcomes.
3. Integration fault simulation in restricted test environment if actual integrations exist and are authorized.
4. Human/domain oracle for regulatory/commercial semantics, rights evidence and user comprehension.
5. Load/soak chaos and recovery experiments only after infrastructure and targets selected.

## No green status conflation
Quality signal for a human case must distinguish `ReviewNoConflictDetected`, `UnableToVerify`, `TransportAck`, `RecipientResponded`, `CorrectionSubmitted`, `CorrectionVerified`, `AdminClosed`, and `BusinessResolved` as independently qualified statements. Names illustrate semantics, not a persistent state machine approved for the future database.
