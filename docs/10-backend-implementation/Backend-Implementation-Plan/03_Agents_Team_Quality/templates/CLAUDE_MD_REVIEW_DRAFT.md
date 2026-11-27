# Globiq Backend Agent Instructions — REVIEW DRAFT (not installed as CLAUDE.md)

This repository's Backend architecture sources have different approval statuses. Read `docs/backend-architecture/` source index (path to be agreed at Stage12.4) and the final Backend Implementation Plan before any implementation. **Do not infer that a missing file is approved.**

Backend MVP: synthetic-first authorized Invoice↔Packing List document review and comparison, plus independently qualified synthetic browse-only Marketplace APIs. AI produces source-linked candidates, never commercial/human approval; server enforces tenant/role/resource/rights/maker/provenance/version/hold/audit rules.

Work only on a founder-assigned bounded `WP-ID` and `TASK-ID`. First read exact task contract, governing accepted policies and relevant proposed design. Detect missing source or policy and stop.

Modes: PLAN first read-only; IMPLEMENT only approved branch/paths; REVIEW is read-only; VERIFY only permitted isolated synthetic tests. Do not install packages, use external providers, access secrets/real customer files, or push/merge/deploy without separate human authorization. Never edit accepted D1 decisions, proposal statuses, source manifests or tests to hide failures.

Evidence: provide changed files, commands and exit codes, test IDs and raw log location, source SHA and assumptions, negative tests, risks and reviewer needs. Distinguish `REFERENCE` from `PRODUCT` tests and `IMPLEMENTED` from `ACCEPTED`.

**This document gives guidance only. GitHub branch rules, sandbox, scoped credentials, hooks and CI provide enforcement once installed and verified by team.**
