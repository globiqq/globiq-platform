# Cross-functional SD-06 Review — مين يراجع إيه؟

كل عضو يراجع رسمته + شرحها خطوة بخطوة ويكتب Finding مع ID وليس تغييرًا صامتًا في الـBA.

| Role | Primary review | Key question |
|---|---|---|
| Founder / Business owner | SQ-06/10/13; AC-01…05/11; SYS-FL-03/08 | Are business responsibility and proposed scope faithfully limited? |
| AI Engineers | SQ-04/11/14; AC-14; SYS-FL-06 | Is AI advisory only? Can independent evaluation falsify the claim? |
| Data Analysis | SQ-02/03/15; AC-06/07/13; SYS-FL-05 | Are provenance, versions, rights, basis and freshness represented honestly? |
| Full-stack Engineer | SQ-01/05/07/08/09; ST-01/02/03; UC-01/02 | Can UI/API surface unknown, denied, versioning and multiple statuses without collapsing them? |
| Testing Engineer | 45 explanation files + 05_review/DIAGRAM_REVIEW_LOG.csv | Check all positive/negative/unknown paths against BA05 AC, BA06 NT, BA07 FT and BA08 oracle proposals. |
| DevOps Engineer | SQ-07/08/14, ST-02, SYS-FL-09 | What requires durable retries, correlation, observability and operator reconciliation, with no selected provider? |
| UI/UX Engineer | UC-01/02; SQ-12/13; AC-09/10/11; SYS-FL-07 | Can users distinguish submitted, confirmed, disputed, estimated and unauthorized safely? |

**Separation of concerns:** SD-06 captures cross-role behavior and boundaries, *not* model architecture, database/schema implementation, backend API choice, frontend framework, provider, deployment topology, or MVP selection. Specialist design continues after relevant gates.
