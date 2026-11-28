# Documentation integrity checks

Dependency-free Python 3 (standard library only) checks run by
[`.github/workflows/docs-integrity.yml`](../../.github/workflows/docs-integrity.yml)
as the `docs-integrity` job. Every check reads **committed blobs from the Git
index**, not the working tree, so local line-ending conversion cannot affect the
result. No archived research script is executed. The external NLP code is not
required.

| Check | Script | Fails when |
| --- | --- | --- |
| Source inventory | `check_source_inventory.py` | Any of the 1,552 inventoried original source files changes or disappears (932 from stages 01–23, 459 from the Backend Architecture package, 161 from the Backend Implementation Plan v1.0). Also fails when an unlisted file appears in a protected source tree, or `.gitattributes` stops disabling line-ending conversion for a source file. |
| Embedded manifests | `check_embedded_manifests.py` | A SHA-256 recorded inside an original package manifest no longer matches the stored file, or a verified count changes. Also fails when a new manifest-like file is not configured. |
| Source pins | `check_source_pins.py` | A pin in [`docs/10-backend-implementation/source-of-truth/`](../../docs/10-backend-implementation/source-of-truth/README.md) no longer matches the stored originals (WP-M0-01). This covers: a missing pinned file; a manifest SHA-256 mismatch; an upstream ZIP hash that a listed register contradicts or does not record; a decision status that differs from its original register; a D1 or S10 decision without a pin; a required source key (`d1`, `s04`, `s06`, `s10`, `s11`) that is absent; and an evidence-only pin that records an approving status. |
| Links | `check_links.py` | A relative Markdown link is newly broken, or a known break's occurrence count changes. Also fails when a baseline entry no longer occurs. |
| Credentials | `check_secrets.py` | Credential patterns are found in tracked text or in ZIP/Office members, unless covered by an exact reviewed exception. Matched values are never printed. |
| Files | `check_files.py` | A file exceeds 5 MiB, or an archive is added, unless it is an inventoried historical artifact with the exact SHA-256. |

Run everything locally from the repository root:

```sh
python3 -m unittest discover -s scripts/docs_integrity/tests -v
python3 scripts/docs_integrity/check_source_inventory.py
python3 scripts/docs_integrity/check_embedded_manifests.py
python3 scripts/docs_integrity/check_source_pins.py
python3 scripts/docs_integrity/check_links.py
python3 scripts/docs_integrity/check_secrets.py
python3 scripts/docs_integrity/check_files.py
```

## Baseline files (`baseline/`)

- `source-inventory.sha256` — 932 original source files (stages 01–23) with SHA-256 and size. Its header records its provenance: it was derived from the two migration manifests, whose own SHA-256 values are listed. Every entry was checked against its committed blob before the file was created. Package-generated navigation pages at area roots are excluded because they are operational and editable. The recorded Discovery `supporting/` path deviation is mapped to the actual path.

  A second section (added 2026-11-27) lists all 459 Backend Architecture originals. They were hashed from the supplied folder, cross-checked against the package's own `00_GOVERNANCE/FILE_MANIFEST_SHA256.csv`, and verified against their committed blobs. Three of them are original `.log` evidence files matched by the `.gitignore` rule `*.log`. They were force-added for those exact paths with founder approval, and `.gitignore` is unchanged.

  A third section (added 2026-11-27) lists all 161 Backend Implementation Plan v1.0 originals. They were hashed from the supplied folder, which is identical member-by-member to the recorded `Backend-Implementation-Plan.zip`. They were cross-checked against the package's root `FILE_MANIFEST_SHA256.csv` (160 of 160) and verified against their committed blobs. Nothing was excluded.
- `embedded-manifests.tsv` — each manifest-like file under `docs/`, marked `verify` (with base directory and expected verified count) or `skip` (with a reason).
- `known-broken-links.tsv` — 37 exact entries, 49 occurrences, of pre-existing broken links in original sources:
  - 24 occurrences are BA compiled-document image references;
  - 25 are links in `ragab_nlp_docs/README.md` to NLP code that is not part of the documentation-only export.

  These are known external references, **not lost documentation files**.
- `secret-scan-exceptions.tsv` — exact `rule / path / fingerprint` exceptions with a reason. There are currently none.

## Coverage boundaries

- The inventory proves the committed files still match the migration manifests. It does **not** independently re-verify the original external ZIP uploads, beyond the archived copies stored here.
- Manifest entries for files intentionally not stored in Git are reported as `outside_coverage`, not as passes. These include restricted evidence, the excluded duplicate BA ZIP and upstream packages.
- Links: only relative file and directory targets are checked; anchors and external URLs are not.
- Credentials: PDF and image content is not inspected. This is a pattern scan, not a guarantee.
- Passing checks show byte preservation and hygiene only. They do not show approval, licensing clearance or production readiness.

## Changing a protected source

Original sources should not be edited. If an approved governance decision requires a change, update the file and its `source-inventory.sha256` entry in the same reviewed pull request, and record the decision in `docs/00-governance/`.
