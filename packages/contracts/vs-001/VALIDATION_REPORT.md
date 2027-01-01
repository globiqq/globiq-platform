# VS-001 package validation v1.1.2

**Package checks passed. Product QA remains NOT_RUN.**

The source is [SynQ PR #14](https://github.com/globiqq/globiq-synq/pull/14). The audited revision `6e2c073ff24d57ede8c8aa345e40d26eeadd9642` and merged main revision `fb165ad48b73c05ebe951755f144eeb0708d5b25` share Git tree `60bc153e8142b30b977373f8ca5e4e0acd634f34`.

The SynQ exporter writes canonical JSON. The package assembly introduced an incorrect context label. Both the OpenAPI operation extension and the endpoint guide now identify IC-EP03-CONTEXT v1.1.0. The OpenAPI document differs from the v1.0.2 platform baseline only in the package version and source revision.

## Checks for this release

- 23 canonical files equal SynQ source blobs and the platform baseline
- Five OpenAPI operations unchanged including their contract extensions
- 13 Draft 2020-12 schemas and local references
- HTTP and internal examples against published schemas
- 929 invalid examples rejected by SynQ runtime schemas
- 11 stories, 188 criteria, 187 in scope, one transferred and unfulfilled
- 315 scenarios, 211 pending product gates and six historical design gates
- Repository secret scan and private path indicators

The acceptance checks and scenarios remain NOT_RUN. AC-EP04-063-16 stays transferred and unfulfilled. No product verification, independent human review or risk acceptance is recorded by this release.

The previous audit remains in the unchanged v1.1.1 archive. Its test totals are historical and are not counted here. The manifest covers all other files including this report.
