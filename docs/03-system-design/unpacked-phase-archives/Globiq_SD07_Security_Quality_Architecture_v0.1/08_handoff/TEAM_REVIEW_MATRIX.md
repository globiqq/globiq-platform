# Role-specific SD-07 review guide

| Role | Read first | What to challenge | Return artifact |
| --- | --- | --- | --- |
| Founder / Business owner | `07_review/OPEN_DECISIONS_AND_GATES.md` | Scope, competent approval, which data may be shared | Bounded decision + explicit unresolved list |
| AI Engineers | `03_security_controls/SECURITY_ARCHITECTURE_CANDIDATE.md` | LLM prompt injection, tool boundaries, provider transfer, independent oracle | Scoped AI security threat response and evaluation protocol |
| Data Analyst | `04_quality_and_reliability/QUALITY_ARCHITECTURE_AND_MEASUREMENT.md` | Dataset lineage, contamination, metrics definitions, error costs | Data provenance and ground-truth quality review |
| Full-stack Engineer | `02_threat_model/THREAT_SCENARIOS_24.csv` | AuthZ per object, response disclosure, state UX integrity, no untrusted output execution | Logical boundary tests and candidate interfaces |
| Testing Engineer | `06_verification/SECURITY_NEGATIVE_TEST_PLAN_24.csv` | Authorized-positive, negative, unknown fixtures and signed oracles | Executable test specifications and evidence register |
| DevOps Engineer | `04_quality_and_reliability/QUALITY_ARCHITECTURE_AND_MEASUREMENT.md` | Secret handling, logging/data minimization, resilience, failure/rollback | Operational security and observability candidate review |
| UI/UX Engineer | `05_diagrams/SD07-FL-04.mmd` | Do users distinguish uncertain from verified states, and rights denial from missing data? | Status/consent/error communication design critique |

**All specialists must preserve SD06 v0.1.1 candidates and BA09 boundaries; no role can independently approve business authority or client rights.**
