# SD08 release/readiness gate
**Documentation prepared** if: candidate option and status clear; 12 HC mapping; QAS impact index; data/effect/rights invariants; failure, signal and drills; paired diagrams/explainers; source attribution and QA manifest.

**Do not promote to build** until: BA09 Lane B authorized scope, data rights/processor agreements, selected region and provider, test owner/oracle, SLO/RTO/RPO and budget, operability on-call, actual integration/idempotency contracts, security approval, load/recovery/security/visual diagram tests, ADR signoff.

## Study evidence routing
- BA scope/auth changes → founder/domain BA owners.
- Rights/retention/AI provider changes → right holder/legal/security and LM-04/LM-12 boundaries.
- External ACK/timeout failures → LM-09 and HC-06, SD06 relevant sequence.
- Restore gap or lost decision history → LM-03/LM-07/LM-10 and HC-02/04/07.
- Topology D-1/D-2/D-3 extraction → SD03 ET-01…07 with comparison baseline and new ADR.

## Explicit unverifed items
Document QA tests ≠ architecture fitness experiment. CSV crosswalk ≠ approved behavior. Source code readable ≠ Mermaid/PlantUML render verified. Documentation completion ≠ infrastructure deployed or operational recovery demonstrated.
