# Package 1.1.2

SynQ PR #14 merged `6e2c073ff24d57ede8c8aa345e40d26eeadd9642` as `fb165ad48b73c05ebe951755f144eeb0708d5b25`. The source trees match. The preceding archive has SHA-256 `919ae48b7f61cc60a10b22871efd57a7f8102065456ff2aed225de9367f81dae`.

The package version is 1.1.2. The context operation still belongs to IC-EP03-CONTEXT v1.1.0. This corrects the OpenAPI extension and the endpoint table in the guide. SynQ exports the canonical JSON files separately. No changes were made to the source, wire behavior, examples, acceptance scope or product gates.

## Historical release record

### Change register: 1.1.0 to 1.1.1

Source: 6e2c073ff24d57ede8c8aa345e40d26eeadd9642 (local sanitized release branch). Prior package SHA-256: 5ec983ea617edd5b9d283cb31970efd1f538a3764f12924d0aaeb2ad0380e60d. Prior package unchanged.

- D3 receiving owners confirmed by the product owner on 2026-12-31; original criterion ID, wording and two QA scenarios preserved, state TRANSFERRED_UNFULFILLED. 188 traceable / 187 active / 1 transferred.
- D1/D2: exact neutral error codes, authentication precedence and no selector/service lookup.
- D4: US-054 reactivation blocked; US-055 suspended removal unresolved. Ordinary removal requires another ACTIVE non-admin target.
- D6: checked exact ten-operation runtime guard and matching call sites; operation-bound scope is distinct from transaction-local tenant proof. No new authority.
- Three QA scenarios clarified; every runtime status remains NOT_RUN. No change to any canonical contract, registry, example or HTTP operation. OpenAPI metadata updated only.
- Subsequent Frontend CI evidence recorded without conflating it with the pinned Backend closure or claiming product QA.
