# Agent access, isolation and supply-chain policy

**This document proposes controls, not live Claude Code settings.** Installed version and actual effective permissions must be verified. A model-facing 'don't do X' instruction is not a security control by itself.

| Asset/action | Discover / Plan / Review Agent | Implementation Agent (after approval) | Enforcement recommendation |
|---|---|---|---|
| Read source baselines | Only explicit permitted, pinned read-only paths | Same | Sanitized mirror/index, restricted filesystem |
| Change task paths | Denied | Only approved allowlist/feature branch | OS workspace boundaries + reviewer diff check |
| Read `.env`, credentials, customer PDFs | Denied | Denied | Filesystem and secret store access isolation |
| Install or upgrade dependencies | Denied | Human-permissioned and reviewed only | Dependency review, lockfile diff, license/vuln scan |
| Run tests | Read-only agents need no writes; approved safe test mode | Approved test commands | Sandboxed disposable environment, command allowlist |
| External HTTP/network | Denied by default | Denied; specific permit after review | Egress firewall/container rules + no sensitive files |
| DB migration / destructive seed | Denied | Test/staging only after explicit human approval | Separate low-priv DB credentials & isolated DB |
| Push branch / create PR | Denied by default | Human-reviewed explicit authorization only | Scoped GitHub token + separate reviewer |
| Merge / deploy / change branch protection | Denied | Denied | GitHub RBAC/branch protection; human release |
| Edit D1 policies or S10 accepted status | Denied | Denied | File review rules; decision change record |
| Invoke real AI provider | Denied | Denied until signed rights and source scope | Egress restrictions + consent + provider approval |

## Modes and least privilege
- Preferred when starting controlled tasks: explicit plan/read-only settings with no edits or network; human action needed to grant task-scoped changes. Check current Claude version's default **auto** vs **manual** behavior rather than assuming it is safe.
- Disable bypass/no-permission paths for protected work. If implementing local team-managed rules, ensure project settings cannot silently weaken managed hard-deny; verify effective configuration and hooks.
- Test isolation from real dev credentials. Run synthetic fixtures only; no live production database connections.
- Agent-produced PR comments may trigger automation on some repositories; inspect workflows and issue-comment triggers before connecting GitHub AutoFix/CI agents.

## Hooks and settings warning
Claude Code supports `.claude/settings.json`, permission rules, sandboxing and hooks; **not equivalent to guaranteed policy enforcement**. Hook commands themselves execute, may have arbitrary side-effects, and require trust and testing. No executable hook is installed by this package. Prefer a CI check for hard invariants plus OS/GitHub restrictions for final protection. Any proposed hook must be tested in a disposable test repo (including failure behavior, symlinks, path traversal, compound shell commands, Windows/POSIX differences) before enabling. Never rely on string matching only for security-critical Bash blocking.

## Supply chain and logs
Pin approved dependencies/actions, review licenses and provenance, scan for secrets and vulns; avoid dangerous one-liners from dependency docs. Redact raw documents, tokens, personal data from traces/PR attachments; record hashes and status metadata, not confidential contents. Restrict agent permission to repo and sandbox with external network off by default, including MCP tools and plugin access.
