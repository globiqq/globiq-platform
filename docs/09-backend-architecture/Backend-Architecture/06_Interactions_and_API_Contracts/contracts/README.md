# Stage6 JSON Schemas & Synthetic Fixtures

- `schemas/*.schema.json`: Draft 2020-12 candidate validation and DTO field allowlists, **not frozen APIs**.
- `examples/*.synthetic.json`: manually authored fake fixtures; not real invoice OCR, not real supplier/derived catalog data.
- Same basename connects fixture and schema.
- Cross-field constraints reject UNAVAILABLE evidence with invented page/snippet and UNKNOWN origin with a claimed origin country.
- Shape checks do **not** establish human authority, rights to process/disclose, authenticity, race safety, or live API tests.
- Viewer allowlist rejects added outcome, counts, values, supplier, evidence and source IDs without explicit update.
- AI response strict unknown-field behavior rejects extra `approved`/`verified` payloads.
- Internal/logical operations with no schema here still have semantics in docs and operation register; these require contract schemas prior to final contract freeze.
