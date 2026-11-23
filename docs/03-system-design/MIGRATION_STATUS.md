# System Design — migration status

**Canonical source:** `Globiq_System_Design.zip`  
**SHA-256:** `71832fad0f12f96b7b29bbd17332022cf35b34066fc37720e3bf75b07b9df47d`

**As of 2026-11-23:** source files committed on `chore/repository-foundation-v0.2` in migration stages 11–16 (426 files: `unpacked-phase-archives/`, `source-archives/` with 10 original SD ZIPs, `source-bundle/`, [`BA_SOURCE_REFERENCE.md`](BA_SOURCE_REFERENCE.md) and [`SOURCE_INDEX.md`](SOURCE_INDEX.md)). All bytes were verified against the manifest SHA-256. SD06 is the v0.1.1 Review Patch only. SD diagrams are editable `.puml`/`.mmd` sources; no rendered SD images were supplied. Push and PR #1 merge approval are pending. Evidence: [migration closeout](../00-governance/source-migration-closeout-2026-11-23.md).

**Intake record (2026-11-02, historical):** 424 original member copies staged locally (12 non-duplicate outer members plus 402 expanded phase members); **original source members not yet committed to GitHub**.

The original bundle is **SD00–SD09**, dated 2026-10-25. SD06 **v0.1.1 Review Patch** is the supplied corrected source and must not be replaced by v0.1. Its editable diagram files and explanations are kept, but source existence does not establish independent render, semantic signoff or business approval.

SD03 O2 is an exploratory modular-monolith baseline, SD04 LM modules are logical responsibilities, and conditional O3 worker splitting is not an approved production microservices topology. SD09 classifies the engineering handoff **research-ready, not build-ready**.

The embedded BA archive is SHA-identical to the separately supplied BA package and is excluded from the normalized SD Git layout; provenance is recorded in the audit.

Planned locations: `source-bundle/`, `source-archives/`, and `unpacked-phase-archives/`, plus `BA_SOURCE_REFERENCE.md` and `SOURCE_INDEX.md`.

Intake evidence: [2026-11-02 audit](../00-governance/source-intake-audit-2026-11-02.md).

**Note:** SD05's AI integration boundary research belongs to this original System Design. The separate unfinished AI Architecture phase is **deferred**.
