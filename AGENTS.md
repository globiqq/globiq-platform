# Globiq working rules for Codex

Read and follow [CLAUDE.md](CLAUDE.md) and [CONTRIBUTING.md](CONTRIBUTING.md) before work. Their repository rules apply equally to Codex; references to Claude Code as the acting agent also mean Codex. Keep those files canonical rather than copying their rules here.

- Apply the existing [Backend / mixed / non-Backend classification](CONTRIBUTING.md#which-changes-are-backend-changes). Do not impose Backend WP, ledger, GQ-12 or FLV requirements on unrelated workstreams; unclear scope defaults to Backend.
- For Backend work, read the [source-of-truth index](docs/10-backend-implementation/source-of-truth/README.md), [Amendment A1](docs/10-backend-implementation/plan-amendments/v1.1/GOVERNANCE_AMENDMENT.md) and its [approval record](docs/10-backend-implementation/plan-amendments/v1.1/APPROVAL_RECORD.md). Follow FLV-1 through FLV-9 and the [approval ledger](docs/10-backend-implementation/source-of-truth/APPROVAL_LEDGER.md); approved v1.1 governs superseded review wording. Preserve protected originals and historical statuses. Missing or conflicting sources or missing task authorization mean STOP.
- Work only within the maintainer-authorized task or WP. Onboarding and M0 exit do not authorize WP-M1-01, later implementation or framework selection. Report tests truthfully; never fabricate human verification, acceptance or independent review. Merges remain human-controlled; agents never approve, merge or deploy.

## Codex-specific adaptations

- `.claude/settings.json` is a Claude guardrail, not Codex permission configuration. Follow the same restrictions through every Codex tool, including shell and GitHub connectors. Inspect actual session permissions; report meaningful gaps or blockers without broadening access or treating this file as technical enforcement.
- Reuse the existing environment and [test harness](tests/harness/README.md). Follow the pre-push checks in `CLAUDE.md` and [local environment instructions](infra/local/README.md). On Windows use `python` for `python3` and `.venv/Scripts/python.exe` for `.venv/bin/python`. Do not create a duplicate environment or add dependencies, frameworks, CI or configuration merely for Codex.
- Use the session-specified commit attribution. If none is specified, use `Co-authored-by: Codex <noreply@openai.com>`; do not attribute Codex work to Claude.
