# Backend Architecture — migration status

**Imported:** 2026-11-27 on branch `chore/repository-foundation-v0.2`. **Not pushed or merged at the time of writing**; verify the remote state before relying on it.

**Source:** folder `Backend-Architecture` — consolidated review edition v0.1 (2026-11-27). It has 459 original files, 1,741,576 bytes, and no archives or symlinks. The package's own [master manifest](Backend-Architecture/00_GOVERNANCE/FILE_MANIFEST_SHA256.csv) verifies 458 of 458 entries.

**Committed:** 456 original files in 11 stage commits, plus one `.gitattributes` commit adding a `-text` rule for this tree. Every committed blob matches the source by SHA-256. Names, internal paths, line endings (108 CRLF files), BOMs and whitespace are unchanged.

**Held — not committed (founder decision required):** three original evidence logs that the repository `.gitignore` rule `*.log` excludes. Forced adds were not used. Each is listed in the master manifest; each is small, with no local paths or e-mail addresses found.

- `Backend-Architecture/09_Architecture_Validation_Evidence/evidence/pytest_run.log`
- `Backend-Architecture/10_ADRs_and_Conditional_Baseline/evidence/STAGE9_ORIGINAL_PYTEST_RUN.log`
- `Backend-Architecture/11_Detailed_Backend_Design/evidence/static_qa_execution.log`

Until they are added, the integrity checks report them as `outside_coverage`: 3 entries in the master manifest and 1 in each of the Stage 09, 10 and 11 manifests.

**Integrity CI:** the 456 committed originals are in `scripts/docs_integrity/baseline/source-inventory.sha256`. The package's 13 verifiable embedded manifests are configured in `embedded-manifests.tsv`. The upstream stage-ZIP register is skipped because those ZIPs are not stored in Git. No new broken links were found in the package.

**Authority:** `CONSOLIDATED / CONDITIONAL / NOT PRODUCTION VALIDATED`. This is not an approval, an implementation, a validated architecture or a production release. See the [overview](README.md).
