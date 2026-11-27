# Import Guidance — `globiqq/globiq-platform` (proposal; requires founder review)

## Intended repository
Canonical repository confirmed by founder: `globiqq/globiq-platform`, default `main`.

## Suggested destination
- Recommended target directory: **`docs/09-backend-architecture/`** (currently the existing repo uses `docs/00...08...`, so this avoids collision).
- Contents to commit: extracted `Backend-Architecture/` **directory**, rather than treating the ZIP blob as an executable package. Keep the ZIP outside Git or attach to a release if archiving is desired.
- Preserve stage source filenames and source package manifests. Do not modify the historic Product Discovery, BA, SD, or AI source baselines merely to make this import pass.

## Required before pushing
1. Read `docs/00-governance/source-register.md` and existing `.github/PULL_REQUEST_TEMPLATE.md`.
2. Recheck `git status`, existing branch/head, and latest GitHub repo tree. This package is compiled from historical stage ZIPs, not live checkout files.
3. Open a **short-lived feature branch** and a **draft PR**, **not a direct commit to main**.
4. Resolve conflict with the repo's existing documentation integrity checks, including file-size/archive restrictions and source preservation rules.
5. If stage bundles duplicate existing documents (S06 schema snapshot in S11), document the canonical version and keep byte provenance. A future de-duplication refactor needs separate reviewed change.
6. Supply a PR note: `CONDITIONAL ARCHITECTURE DOCUMENTATION ONLY`; status/validation gates must be visible.
7. Check whether private GitHub repository plan actually supports enforced branch/rulesets; at last inspection main indicated `protected:false` and full settings were not available via connector. Do not assume CODEOWNERS enforces approval.

## Important
This guide is **not** authorization to deploy, merge, run migrations, or send files to any agent. The separate Stage 12 plan and team review are still pending.
