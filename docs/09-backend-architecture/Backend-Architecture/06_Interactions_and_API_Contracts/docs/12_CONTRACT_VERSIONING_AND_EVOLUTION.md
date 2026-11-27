# 12 — Contract Versioning, Compatibility & Schema Evolution

## Version dimensions
1. **Interface contract version:** shape and semantics of the FE/BE or BE/AI request/response.
2. **Domain policy version:** Maker–Checker, rights/authorization or rule qualification policy used at decision time.
3. **DocumentVersion:** immutable original bytes + content digest and provenance.
4. **DocumentFamilyProfile revision:** per-family field applicability and subtype (Receipt subtype explicitly distinguished).
5. **Extraction pipeline version:** OCR/model/normalizer output producer; does NOT confer truth.
6. **Comparison RuleVersion:** which rule was qualified and applied to exact versions/scope.
7. **Catalog release/version:** dataset provenance and transformation version separate from fictitious card IDs.

## Compatibility policy proposal
- Every candidate schema has `$schema`, `$id`, `title`, `additionalProperties=false` on sensitive projections. To add a Viewer field requires explicit disclosure policy and contract/test update; adding to detailed DTO never implies Viewer inheritance.
- Known optional/additive fields and new `value_state` codes must be negotiated with AI and FE; unknown critical enum values must be shown as UNKNOWN or rejected safely, not coerced to success.
- Incompatible rename/removal/meaning changes require new contract major version or explicit migration; old deployed consumers cannot be silently broken.
- Preserve ability to read historical decision references under policy version recorded at original action while evaluating **current** access/reliance on reads.
- Synthetic demo examples are fixtures, not licensed trade-flow-derived production results.

## Candidate release sequence
1. Freeze semantic contract vocabulary + error meanings for a named synthetic vertical slice.
2. Generate/verify example fixtures against JSON Schema; review FE/UI states and AI integration response.
3. Record contract revision, diff and owner approvals.
4. Implement explicit consumer/provider tests and protect against accidental field additions.
5. Observe runtime failures and revise via ADR and traceable change.

**Open:** actual API transport (REST/GraphQL/gRPC/internal) Stage7; route/HTTP status map Stage11; retention and real data processing scope competent owner; compatibility support window without users/usage evidence.
