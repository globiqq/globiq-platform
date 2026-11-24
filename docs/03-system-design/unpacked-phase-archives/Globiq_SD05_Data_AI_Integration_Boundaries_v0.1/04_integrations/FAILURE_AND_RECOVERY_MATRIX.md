# Failure / recovery thought experiments (not executed)

| Failure point | State that remains defensible | Prohibited automatic assumption | Candidate next action | Related |
|---|---|---|---|---|
| Invoice extraction fails | `UNABLE_TO_VERIFY` | `PASSED` or invented field | human review, retain parse error with no raw secret in public logs | NT-01/02 |
| Active revision becomes superseded | historical result with older reference | new revision silently validates prior decision | version-aware recomputation after rights | NT-03/20 |
| Rights withdrawn while AI job queued | proposal not yet processed | previous grant still valid | hold/abort affected steps, preserve minimal legitimate audit | NT-18/19 |
| External send times out after possible handoff | `EFFECT_UNKNOWN` | definitely failed or delivered | provider status query if authorized or human reconcile; avoid unsafe duplicate | NT-22 |
| Webhook arrives twice/out of order | attributed evidence with duplicate marker | perform commercial action twice | validate signature, dedupe and reconcile chronology | NT-11/22 |
| Source says 'customs approved' but not official | `REPORTED_CLAIM` | regulatory confirmation | request qualified source / official correlation | NT-10/21 |
| Case admin closed, claim unresolved | `ADMIN_CLOSED`, `BUSINESS_OPEN` | compensation paid or dispute resolved | retain owner and open business disposition | NT-12 |
| AI supplies unrelated tenant evidence | blocked, incident candidate | useful generated summary | isolate; log purpose-limited evidence; investigate | NT-04/09/19 |
| Supplier price timestamp expired | `STALE/UNKNOWN` | live price | ask issuer or flag comparison incomplete | NT-15 |
| Monitoring detector unavailable | protection must still enforce | alerting guaranteed | fallback to preventive policies; alert human per scope | NT-23 |
