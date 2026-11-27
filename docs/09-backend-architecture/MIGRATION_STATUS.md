# Backend Architecture — migration status

**Imported:** 2026-11-27 on branch `chore/repository-foundation-v0.2`. The migration is complete, and it was **merged into `main` through PR #2** (merge commit `020bee7`) with its 16 commits preserved. Merging records the files; it approves nothing.

**Source:** folder `Backend-Architecture` — consolidated review edition v0.1 (2026-11-27). It has 459 original files, 1,741,576 bytes, and no archives or symlinks. The package's own [master manifest](Backend-Architecture/00_GOVERNANCE/FILE_MANIFEST_SHA256.csv) verifies 458 of 458 entries.

**Committed:** **459 of 459** original files; none are missing. They went in through 11 stage commits and one evidence-log commit, plus one `.gitattributes` commit adding a `-text` rule for this tree. Every committed blob matches the source by SHA-256. Names, internal paths, line endings (108 CRLF files), BOMs and whitespace are unchanged.

**Evidence logs:** three original evidence logs are matched by the repository `.gitignore` rule `*.log`. With explicit founder approval (Option A), they were force-added for these exact paths only in `docs(backend): preserve architecture validation evidence logs`, and `.gitignore` is unchanged. They are now tracked and protected by the source integrity inventory. Their content is pytest and static-QA summaries only: reference and contract results, not product runtime validation.

- `Backend-Architecture/09_Architecture_Validation_Evidence/evidence/pytest_run.log`
- `Backend-Architecture/10_ADRs_and_Conditional_Baseline/evidence/STAGE9_ORIGINAL_PYTEST_RUN.log`
- `Backend-Architecture/11_Detailed_Backend_Design/evidence/static_qa_execution.log`

**Integrity CI (verified locally at import):**

- All 459 originals are in `scripts/docs_integrity/baseline/source-inventory.sha256`. The whole-repository inventory protects **1,391** original files.
- The package's 13 verifiable embedded manifests are configured in `embedded-manifests.tsv` and all fully verify. The master manifest verifies **458 of 458**, with nothing outside coverage. The upstream stage-ZIP register is skipped because those ZIPs are not stored in Git.
- Whole-repository embedded manifests: **1,850** verified entries and 0 mismatches. The only 3 outside-coverage references are the earlier documented System Design ones. Two are references to the excluded duplicate BA package ZIP, in the SD bundle manifest and the SD05 upstream snapshot. The third is the SD05 upstream `_sd05_ba06.zip`. None of the three is stored in Git.
- The 49 historical broken-link occurrences are unchanged. The package adds no broken links, and the credential scan found nothing.

**Authority:** `CONSOLIDATED / CONDITIONAL / NOT PRODUCTION VALIDATED`. This is not an approval, an implementation, a validated architecture or a production release. See the [overview](README.md).
