# Dependencies, Parallel Lanes and Critical Chain

## Interpreting this DAG
A hard edge `A → B` means the specified minimum accepted evidence from A must be available before protected work in B. It **does not** imply A is deployed or B has approval. The graph is acyclic. Delivery order is a recommendation; dependencies can be reopened after a validated ADR change.

## Safe parallelism
| Lane | Work that can overlap | Why it is safe | Coordination stop |
| --- | --- | --- | --- |
| M0 environment | Repo governance, QA harness and synthetic fixture work after source pin | Different files, common source manifest | Reconcile frozen fixtures before M1 tests |
| M1 A/B prototypes | Django and FastAPI implementations of identical scenarios | Isolated experiments, same test oracles | No cherry-picking business rules; same test corpus |
| M2 infra | Real PostgreSQL environment in parallel with framework spikes | Engine validation not framework adoption | Production ORM schema after M1 winner |
| M3 QA/FE | Safe DTO mocks and independent negative test design alongside Backend domain work | Contracts derived from Stage6 | No FE authorization or direct AI/DB access |
| M4 vs M5 | Version/hold hardening and catalog fixtures / private storage adapter | Separate source state owners | M5 publication waits rights; M3 golden path never relies on catalog |
| M5 AI/Data | Offline synthetic extraction evaluation vs Backend worker adapter | Candidate-only contract | No AI direct Review/Link/Comparison writes |
| M6 quality | Security tests, recovery prep, and metrics setup after relevant components exist | Independent QA/DevOps lanes | M6 milestone cannot close with missing P0 or unqualified rights |

## Unsafe overlap
Do not parallel-edit the same versioning/membership/review aggregate or PostgreSQL migration in competing branches without shared contract revision and merge serialization. No task may silently relax an accepted D1 rule, promote proposed ADRs, or open a policy-blocked public mutation.

## Logical longest prerequisite chain (hop count, not elapsed time)

`WP-M0-01` → `WP-M0-02` → `WP-M0-05` → `WP-M1-02` → `WP-M1-04` → `WP-M2-02` → `WP-M2-03` → `WP-M2-04` → `WP-M2-06` → `WP-M3-01` → `WP-M3-02` → `WP-M3-03` → `WP-M3-04` → `WP-M3-05` → `WP-M3-06` → `WP-M3-07` → `WP-M3-08` → `WP-M4-01` → `WP-M4-02` → `WP-M4-06` → `WP-M4-07` → `WP-M6-01` → `WP-M6-06` → `WP-M6-07` → `WP-M7-01` → `WP-M7-02` → `WP-M7-03` → `WP-M7-04`

This chain is longest by number of dependency links in the **recommended** DAG. It is **not** a calendar critical path: actual durations, staff availability, risk buffers, or cost estimates are missing. Recompute after team estimation and outcome of M1/M2 spikes.

## Conditional fork/stop conditions
- **M1 framework tests fail:** no framework selected; rework both prototypes / evaluate another justified option, do not proceed with framework-specific production implementation.
- **M2 PostgreSQL isolation fails:** block tenant-dependent protected writes; fix strategy, do not weaken RLS/policy.
- **M3 hold authorization source missing:** default deny review/link/compare; do not ship a permissive mock guard.
- **M4 D1.31 mechanics unapproved:** automated risk triage remains blocked; accepted basic D1 guard stays fail-closed.
- **M5 source rights missing:** do not publish a provenance-claimed derived synthetic catalog; keep disabled or clearly distinct hand-authored demo as separately permitted.
- **M6 critical test fails:** repair/retest before M7 acceptance; exceptions require authorized documented risk decision.

See `registers/DEPENDENCY_EDGES.csv` and `diagrams/WBS_DEPENDENCY_GRAPH.mmd` for machine-readable complete DAG.
