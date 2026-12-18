# N-4: Sprint branch disposition

**PROPOSED, pending Founder signature.** Prepared 2026-12-18 on `main` at `016e573`.

## Question
What happens to `feat/mvp-delivery-sprint` (12 commits, 59 files, +3165/-130)?

## Founder input (session message, 2026-12-18; not a signature)
Do not merge as is; preserve it; extract only what is valuable through normal governed WPs; the branch is not touched; `_bootstrap_enrolled_organization` is a guard weakening and must never be extracted.

## Preservation
**[Verified]** Local tag `archive/feat-mvp-delivery-sprint-20261218` -> `32c97f7289db23145fb46fde77517e0181aae8e5`. It is local only and **not pushed**; a tag that exists on one machine is not a backup. `backup/mvp-before-authenticated-full-stack` (`1e420ac`) is an ancestor, so it adds nothing.

## What it changes (all [Verified] from the diff, not run)
- Backend, security-sensitive: `reviewer_reads/projections.py` (tightens the output: quantity-only rows, finite numbers) and `identity/membership/services.py` (splits out `_bootstrap_enrolled_organization`, which creates an organization **without** the `SYNTHETIC_ORG_BOOTSTRAP` check; the check stays only in the original caller).
- A new `local_mvp` Django app and `config/local_mvp.py` (own login views, models, migration, gateway middleware, fixed port and role names). `identity_views.py` and `views.py` were **not reviewed** **[Unknown]**.
- Frontend auth client and pages, `packages/contracts/stage09_advisory` offline verifiers, local-agent edits, seven `scripts/dev/mvp_*` scripts, an evidence file claiming "31/53".
- No ledger, WP, register or CI changes. Merge check against `origin/main` `016e573` on 2026-12-18 (`git merge-tree --write-tree`): **3 conflicts, all frontend** (`apps/web/src/App.jsx`, `apps/web/src/pages/dashboard/support/SettingsSecurity.jsx`, `apps/web/src/pages/dashboard/support/settingsData.js`) and **0 backend conflicts**. The branch's base is `2cd0674`, 41 commits behind `origin/main`. The result is only as current as that SHA.

## Extractable (each as its own governed WP or PR)
| Item | Route | Why |
|---|---|---|
| Frontend `djangoSessionClient` | frontend PR, per N-3 | Closest working reference to the contract |
| Quantity-only projection hardening | small Backend WP with FLV-7 evidence | Tightens an existing guard |
| `stage09_advisory` offline verifiers | with the AI owner | Contract work, no Backend authority |
| Local-agent edits | frontend/AI lane | Outside the Backend |
| `mvp_postgres.py` | reference only | Shows a `NOSUPERUSER` local role; **not** a way around the CI gate |

## Not extractable
- `_bootstrap_enrolled_organization`: a guard weakening. Never extract.
- The `local_mvp` app, its settings, its login views, port/role constants, the TLS and token scripts: not production code and outside the governance regime.
- The "31/53" progress claim: the ledger is the only status authority.

## Related item (facts only)
`test/s09-o22-o31-s1-verification`: its commits `4dd6cdd` and `2244926` are on `main` through PR #87 **[Verified]**; the third, `4a18b74`, is not **[Verified]**. It carries ledger rows L-106 to L-111, which `main`'s ledger does not contain (it ends at L-105). Tag `archive/test-s09-o22-o31-s1-verification-20261218` -> `4a18b74a174cd081617bb3304e6e833bd2e13930` (local). Whether those rows should reach `main` is the Founder's decision; an agent does not append them.

## Recommendation
Keep the archive tags, push them only if the Founder wants a remote copy, and treat the table above as the extraction backlog. Do not merge, rebase or delete the branch.

Founder signature: ____________________  Date: ____________
