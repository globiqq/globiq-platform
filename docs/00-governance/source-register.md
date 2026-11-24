# Globiq source register — migration status (updated 2026-11-24; intake 2026-11-02)

**Scope for documentation migration:** Product Discovery, Business Analysis, System Design, AI Architecture and MVP Implementation. All five areas are imported into the draft foundation pull-request branch `chore/repository-foundation-v0.2` and are **not merged into `main`**.

| Source | Source version and authority | SHA-256 outer ZIP | Git source-file migration |
| --- | --- | --- | --- |
| Globiq Discovery | v0.1.1-RC; provisional desk discovery, DQ-012 conditional BA handoff; formal signoff pending | `4ca686fd6c57af4a379faabd483325db7bf077ac5ea312f17ac4588d6e173acb` | **Committed and pushed to PR branch (stages 01–04); not merged** |
| Globiq Business Analysis | BA00 Draft, BA01–08 conditional; BA09 conditional analytical handoff | `87c37c1e7d540abc3fb63869068f6230e75e18f5106776340959ba03ba33a6ef` | **Committed and pushed to PR branch (stages 05–10); not merged** |
| Globiq System Design | SD00–SD09 exploratory design, SD06 v0.1.1 patch; not build-ready | `71832fad0f12f96b7b29bbd17332022cf35b34066fc37720e3bf75b07b9df47d` | **Committed and pushed to PR branch (stages 11–16); not merged** |
| Globiq AI Architecture (`Ai docs.zip`) | Functional baseline **candidate for review**; implementation plan not executed; NLP evaluation on generated/template-labeled data; not production-approved | `515c6790fb18d734d78eb048e4a74d2950eae314d99ec96a1f6354c3cb86b771` | **Committed and pushed to PR branch (stages 17–20); not merged** |
| Globiq MVP Implementation Roadmap v1.0 | Working implementation plan (2026-11-06); not a frozen contract, executed test report or release approval | `63b6aaf6428039e6974cdc11f641922f06bb6176a1d061f03ebd66cda5c23c0c` | **Committed and pushed to PR branch (stages 21–23); not merged** |

**AI Architecture deferral history:** the 2026-11-02 intake and 2026-11-23 closeout recorded the founder's deferral of the then-unfinished standalone AI Architecture. The later `Ai docs.zip` upload was provided as a distinct documentation intake and imported in stages 17–20. Importing it does not approve the architecture.

## Duplicates and source fidelity

- `Globiq_Discovery(1).zip` and `Globiq_Discovery.zip` have the same SHA-256.
- System Design includes an embedded BA ZIP with the exact same SHA-256 as canonical `Globiq_Business_Analysis.zip`; its duplicate is not a second source of truth.
- Original source manifests: Discovery 15/15, BA 64/64, SD 11/11, AI documentation 30/30 and MVP 13/13 SHA-256 checks passed.
- Post-migration evidence (2026-11-23): 865 / 865 Discovery/BA/SD files verified by SHA-256 against the migration manifest. One recorded path deviation (Discovery `supporting/`). See [Migration Closeout](source-migration-closeout-2026-11-23.md).
- AI/MVP evidence (2026-11-24): 76 / 76 committed files (71 original source members and 5 generated navigation/status pages) verified by SHA-256 against the commit-pack manifest. The AI package keeps 5 byte-identical duplicate pairs as delivered. See [Post-Push Verification](documentation-post-push-verification-2026-11-24.md).
- The AI package is documentation only. Links in `ragab_nlp_docs/README.md` to NLP code and configuration point outside the export; they are not evidence of lost documentation files.

See [Intake Audit](source-intake-audit-2026-11-02.md), [Migration Closeout](source-migration-closeout-2026-11-23.md), [Post-Push Verification](documentation-post-push-verification-2026-11-24.md), [Discovery migration status](../01-product-discovery/MIGRATION_STATUS.md), [BA migration status](../02-business-analysis/MIGRATION_STATUS.md), [SD migration status](../03-system-design/MIGRATION_STATUS.md), [AI migration status](../04-ai-architecture/MIGRATION_STATUS.md) and [MVP migration status](../08-mvp-implementation/MIGRATION_STATUS.md).

## Change/authority policy

Preserve historical original baselines with their exact version and status. November 1–2 founder scope direction broadened planned document-processing scope and included a limited search slice. The MVP Implementation Roadmap v1.0 (2026-11-06) is the latest documented founder direction for the current MVP:

- Document Intelligence / Document Agent, starting with Commercial Invoice and Packing List review and comparison.
- Progressive qualification of additional document families.
- A Browse-Only Marketplace of synthetic catalog records derived from permitted trade-data analysis.
- No Search, chatbot or autonomous Agentic Workflow in the current MVP plan.

Later direction does **not** retroactively rewrite October BA/SD baselines, the November AI sources or the earlier search decisions; those remain traceable as historical records. Documented direction is not validated, implemented or production-ready functionality.

No imported document, integrity check or commit automatically grants customer-data rights, external-provider access, build authorization or production release.

## Publication and release gates

Review confidentiality, copyright/license, metadata, duplicate source copies and private repository membership before any visibility change. Original restricted evidence binaries referenced but not bundled in Discovery remain outside Git. Record omitted artifacts and reasons explicitly. Open AI/MVP publication items are listed in the [post-push verification record](documentation-post-push-verification-2026-11-24.md#open-gates-preserved).

Require explicit founder/team approval before merging the existing draft foundation PR.
