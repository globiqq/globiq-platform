# 08 — Team handoff for Stage 2/3

| Role | Read first | Action producing new evidence | Required handoff |
|---|---|---|---|
| **Founder / Backend** | Drivers BE-AD-01..09,14–16, D1 policy register | Inspect actual application branch if any; draft protected app contract; synthetic authorization/race tests | Working `CURRENT_VS_TARGET`; route baseline and security test logs |
| **Ragab / AI/Data** | BE-AD-03,05,10–12 and QAS 04/10/13/17/20 | Define safe candidate/evidence contract, page-size and processing distributions; independent label plan | Permitted fixture inventory, extraction results, latency and rights limitations |
| **Mostafa / Frontend** | QAS 07/14/16/20; `Viewer Summary` | UI statuses for hold, stale, unknown and summary; observe route payload safety | Screen-to-contract mapping and privacy-aware UI checks |
| **Aya / QA** | 20 QAS + 30 test candidates | Own independent reproducible test execution; no fake PASS status | Result artifacts with actual output/method/fixture/version, defects |
| **Samar / DevOps** | BE-AD-08,12,13; QAS 08/17/18/19 | Inventory executable deployment context; instrument p95, queues, storage, restore | Controlled environment plan, measured restore/capacity results |
| **Qualified rights/domain owner** | Rights gates / comparison oracles | Approve scope-specific source, disclosure and policy applicability | Traceable formal permissions and domain evaluation standards |

## Lightweight collaboration order
1. Founder confirms known GitHub `main` scaffold; obtains any relevant real code branch or current worktree. No automatic assumption that app exists elsewhere.
2. Backend, FE and AI agree **one synthetic Invoice↔PackingList scenario** and minimal candidate evidence, review, link, comparison interfaces.
3. Aya writes negative tests from test candidates; Samar prepares safe local/staging instrumentation.
4. Only after first real instrumented runs: revisit p95, upload limits, worker concurrency, cost and topology alternatives.
5. Real supplier/customer data requires independent rights/pilot gate first.

## Handoff success criteria
Each role knows what's source-approved, what's proposed and the verification needed. Work products are **requirements and design inputs**, not orders to deploy or claim compliance.
