# 07 — Provenance, rights & authority model

## Independence of five dimensions (source SD02/SD05 + accepted D1)
| Dimension | Core question | Do not infer |
|---|---|---|
| Principal and representation | Who is user and who are they acting for? | Active Membership => commercial authority |
| Operational competence | Can reviewer/action performer do this action now? | Admin => Reviewer or competent customs agent |
| Evidence provenance | Which exact issuer/uploader/preparer/source, version/lot/period? | Uploader => issuer/authenticity |
| Evidence qualification | Are attribution/method/coverage enough for this bounded decision? | Model confidence => verified |
| Data-operation rights | May read, extract, cache, index, train, disclose, export with this party/purpose? | Read => all derivatives or third-party processing |

## Evidence passport candidate (not final schema)
`evidence_ref`, `source_type`, `claimed_issuer`, `observed_uploader_user_ref`, `custodian_claim`, `rights_holder_claim`, `source_version_ref`, `content_fingerprint`, `captured_at`, `effective_period_claim`, `shipment/lot/line applicability`, `locator_or_UNAVAILABLE`, `verification_method`, `assessor`, `coverage`, `unknowns`, `restrictions`, `per_operation_rights_refs`, `transformation_lineage`. Any unknown must stay explicitly unknown, not auto-populated.

## Maker set
- Observed in-platform uploader is maker for D1.21 regardless of operational role at the review date.
- Known material in-scope preparers are also makers; source external employee identity not automatically necessary (D1.26).
- Identity continuity across removed/rejoined memberships, and known same human across multiple accounts, is essential; where uncertain use HOLD.
- Correction to FieldCandidate by independent Reviewer is a **review decision**, not source preparation; modifying source creates a new DocumentVersion and new maker attribution.
- Provenance amendment is append-only claim and needs qualified assessment, not direct overwrite; confirmed late conflict generates qualified Hold and graph impact.

## Rights qualification matrix (all default unknown without rights evidence)
| Data operation | Distinct qualification necessary? | Example risk |
|---|---|---|
| Source file upload/store | Yes | Party has no permission to retain client file |
| Read/display to user | Yes | Cross-org disclosure |
| OCR/extraction/normalization | Yes | Document permitted to view only |
| External AI/OCR processor access | Yes | Vendor/data-transfer limitations |
| Cache/embeddings/index | Yes | Derived copies outlive license |
| Human annotation/review | Yes | Reviewer access broader than client agreement |
| Comparison and derived findings | Yes | Outcome reveals protected input |
| Viewer lifecycle summary | Yes | Even existence/state can disclose sensitive relationship |
| Export/notification/external sharing | Separate explicit right | Recipient/territory restrictions |
| Model training/evaluation using client data | Separate explicit right | No automatic training permission |
| Deletion/retention and legal hold | Independent competent policy | Invalid fixed global TTL |

## RightsDecision is NOT universal permission token
Each decision should refer to resource/derivative, action, purpose, actor/represented party, permitted recipient/processor, time validity, policy/source revision, qualification evidence and explicit unknowns. Revalidate before effect, particularly after revocation. Neither source ownership nor internal state ownership confers commercial rights.

## Synthetic-only safe baseline
- Synthetic Invoice and Packing List: only *explicitly permitted synthetic fixture* in test environment; keep clearly labeled.
- Synthetic catalog: trade data source license must still be checked before using even aggregated data or publishing derived measures; fictional attributes separated from source-derived observations.
- Real customer materials and external provider processing remain independent gates. No approvals are claimed in this package.
