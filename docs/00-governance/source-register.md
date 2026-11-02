# Source register — intake stage

**Status:** provisional inventory as of 2026-11-02. Source content has not yet been imported into this Git repository. Exact archive member names, approved distributability, canonical SHA-256 hashes and source-of-truth files must be verified during migration.

| Source group | Known scope | Source status / caution | Git migration |
| --- | --- | --- | --- |
| Globiq Product Discovery | Discovery evidence, decision status and RJ-01/RJ-02 journey framing | Provisional/conditional; external validation outstanding | **Pending** |
| Globiq Business Analysis | BA-00 to BA-09 history, conditional baselines and candidate requirements | Preserve source-specific versions/status; do not infer build approval | **Pending** |
| Globiq System Design | SD-00 to SD-09 exploration and readiness gates | Research-ready / not build-ready; corrected revisions must be identified | **Pending** |
| Globiq AI Architecture Foundation v0.1 | AI boundaries, experimental/open questions and foundation closure | Foundation complete as documented design input; not production signoff | **Pending** |
| Founder direction, 2026-11-01/02 | End-to-end processing scope for guide-listed document types; limited search slice | Later scope direction; per-type rules and pilot gate unresolved | **Record as change with impact**, not overwrite |
| Trade-document operational guide | Candidate document types/fields/checks and proposed automations | Guide proposals are not automatically binding regulatory rules or authorized integrations | **Review rights and applicability** |

## Migration procedure (per source)
1. Confirm the authoritative source document and version from the uploaded ZIP/archive; inventory members and duplicates.
2. Record date, owner, original filename, source path, source status, SHA-256, any corrections/supersession and downstream references.
3. Check customer confidentiality, commercial sensitivity, licenses, personally identifying content and permission to share in a private team repository.
4. Preserve source bytes or link to a controlled system; write a small status/index page. Avoid duplicated blobs and unreviewed archive uploads.
5. Link evidence → requirement → design/ADR → contract → executable test/observed result.
6. Changes in a newer founder direction require explicit impact analysis and do not rewrite historical decisions.

**Do not infer approval or independently verified data from an archive title.**
