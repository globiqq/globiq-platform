# Globiq source register — migration status (updated 2026-11-23; intake 2026-11-02)

**Scope for documentation migration:** Product Discovery, Business Analysis, and System Design **only**. The founder has explicitly deferred migration of the unfinished standalone AI Architecture until the AI engineer finalizes its documentation.

| Source | Source version and authority | SHA-256 outer ZIP | Git source-file migration |
| --- | --- | --- | --- |
| Globiq Discovery | v0.1.1-RC; provisional desk discovery, DQ-012 conditional BA handoff; formal signoff pending | `4ca686fd6c57af4a379faabd483325db7bf077ac5ea312f17ac4588d6e173acb` | **Committed and pushed to PR branch (stages 01–04); not merged** |
| Globiq Business Analysis | BA00 Draft, BA01–08 conditional; BA09 conditional analytical handoff | `87c37c1e7d540abc3fb63869068f6230e75e18f5106776340959ba03ba33a6ef` | **Committed on PR branch (stages 05–10); push/merge pending** |
| Globiq System Design | SD00–SD09 exploratory design, SD06 v0.1.1 patch; not build-ready | `71832fad0f12f96b7b29bbd17332022cf35b34066fc37720e3bf75b07b9df47d` | **Committed on PR branch (stages 11–16); push/merge pending** |
| Globiq AI Architecture | Unfinished standalone phase | N/A | **Deferred by founder — do not import** |

## Duplicates and source fidelity

- `Globiq_Discovery(1).zip` and `Globiq_Discovery.zip` have the same SHA-256.
- System Design includes an embedded BA ZIP with the exact same SHA-256 as canonical `Globiq_Business_Analysis.zip`; its duplicate is not a second source of truth.
- Original source manifests: Discovery 15/15, BA 64/64, SD 11/11 SHA-256 checks passed.
- The prepared local payload preserves original member bytes and includes a complete per-file SHA-256 inventory.
- Source member copies and index files **are not represented as already present on GitHub** until their import commits are actually pushed and verified.
- Post-migration evidence (2026-11-23): 865 / 865 staged files verified by SHA-256 against the migration manifest. One recorded path deviation (Discovery `supporting/`). See [Migration Closeout](source-migration-closeout-2026-11-23.md).

See [Intake Audit](source-intake-audit-2026-11-02.md), [Migration Closeout](source-migration-closeout-2026-11-23.md), [Discovery migration status](../01-product-discovery/MIGRATION_STATUS.md), [BA migration status](../02-business-analysis/MIGRATION_STATUS.md) and [SD migration status](../03-system-design/MIGRATION_STATUS.md).

## Change/authority policy

Preserve historical original baselines with their exact version and status. November 1–2 founder scope direction broadens planned document-processing scope and includes a limited search slice; it does **not** retroactively rewrite October BA/SD baselines.

No imported document, integrity check or commit automatically grants customer-data rights, external-provider access, build authorization or production release.

## Publication and release gates

Review confidentiality, copyright/license, metadata, duplicate source copies and private repository membership before pushing any original binary/text records. Original restricted evidence binaries referenced but not bundled in Discovery remain outside Git. Record omitted artifacts and reasons explicitly.

After uploading each phase in a separate commit, verify file navigation and hashes against the local inventory. Require explicit founder/team approval before merging the existing draft foundation PR.
