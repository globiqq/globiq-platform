# Agent usage/cost/collaboration plan (backend-only)

No made-up token/cost/time estimates. Once rollout is authorized, log task ID, agent role, model/version if available, session start/end (real), tool/cost usage from actual vendor reports if available, scope, commits, tests and review effort. Compare against accepted budget and team availability; no default 'unlimited parallel agents'.

## Context controls
- Per-task concise working set: governing source status/index, affected module/interface, oracles and fixtures; avoid full repo/context repeated.
- Separate long audit outputs into read-only reviewer summary; do not trust summaries as evidence of executed commands.
- Ask targeted source lookups for missing constraints; do not infer them from prior chat or from a model's internal memory.
- Reconcile task context after source updates; require exact commit and SHA when sessions restart.

## Reporting contract
`wp_id/task_id`, milestone, state, owner/reviewer, commit SHA, branch, changed paths, planned vs executed tests with exit status, blocked policy references, external calls/permissions, defects, next decision, timestamps. At weekly engineering reviews, report velocity only from accepted tasks not generated LOC; track P0 denial tests, rework, unresolved rights and risk burndown.

## Rollout gates
Start only after final plan acceptance, policy/branch/CI verification and signed synthetic data fixture rights. First agent task may be read-only repo audit, not automatically authorized coding. Finite automated budget/permission limits should be configured based on actual team experience, not assumed numeric values in plan.
