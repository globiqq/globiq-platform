# Agent concurrency, edit ownership, branches

## Principle
Parallelize **independent read-only research and test-oracle writing** first. Parallel edits only when scopes, prerequisites and merge ordering are provably separate. One authoritative state owner per task; Backend state only Backend owner commits; AI and FE deliver through contracts.

## Recommended isolation
- One worktree/branch per implementation task, with explicit file-allowlist and task ID. Context and filesystem isolation verified.
- No two implementers modify the same schema/migration, authority policy guard, or API schema in parallel.
- On overlapping state/authorization contract, designate one owner and sequence other work after a signed interface checkpoint.
- Worktree is not a security sandbox: still needs permission boundaries, limited network and scoped credentials.
- Agent reviewers can run read-only on same diff snapshot; tests run in disposable DB/container with synthetic data.

## Safe examples
- QA writing negative oracles for M1 while DevOps sets up synthetic test DB and Ragab creates permit-labeled fixtures (per dependency gates).
- Backend planning M3 case design while AI/Data separately evaluates mock candidate payloads; commit only after pinned contract.
- Frontend adapter smoke checks on already versioned DTO; no direct protected DB or source bytes.

## Unsafe examples
- Two agents concurrently edit `memberships` + `authorize_review` with no single state authority.
- One writes migration and another assumes its schema already merged.
- AI Agent writes successful 'approval' directly into Backend state.
- PR comment triggers automatic deployment or merge of model-proposed change.

## Conflict resolution
`DETECT` overlapping paths/semantic state → `PAUSE` dependent changes → human selects owner & order → rebase into one tested contract version → rerun tests/QA review → human merge. Rewriting history or force push to main never automated. Record collision as planning issue and update graph if needed.
