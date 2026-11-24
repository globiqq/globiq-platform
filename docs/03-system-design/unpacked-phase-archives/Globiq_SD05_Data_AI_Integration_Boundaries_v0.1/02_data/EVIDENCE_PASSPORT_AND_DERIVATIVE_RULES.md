# Evidence Passport candidate & lineage

**BA06 DA03 distinguishes three separate contracts**: (1) Shared Evidence Passport; (2) decision-scoped information applicability; (3) independent operation-specific rights. They cannot be compressed into a Boolean `is_verified`.

Required **conceptual** observations (illustrative, not final field list): evidence ID; attributed issuer, uploader and custodian **separately**; right-holder claim; source type and captured timestamp; content fingerprint and revision reference; lot/shipment/PO/stage applicability; effective and superseded intervals; verification method, assessor and *coverage*; source-rights decision reference; transformation/derivation ancestry; limitations and unknowns.

## Source / derivation example
`Invoice revision R2` and `Packing list revision P1` are claims for a particular lot. An extractor's `quantity=20000 kg` references R2's exact page/field and engine/config version; a comparison `500 kg mismatch` references *both versions plus type of quantity*. A later R3 does not rewrite the historical assessment; it creates a new comparison candidate after applicability/rights requalification.

### Forbidden inferences
- `uploaded=true` ⇒ authentic; `check_passed=true` ⇒ legally accepted; latest revision ⇒ effective revision.
- `summary_created=true` ⇒ disclosure unrestricted; `model_confidence=0.9` ⇒ legally reliable.
- `transport_ack=true` ⇒ recipient read/approved; `admin_closed=true` ⇒ commercial settlement.
- `source in same cloud region` ⇒ lawful rights or adequate source competence.

**Open:** actual signature/attestation requirements, schema standards for trade documents, acceptable time source, canonical ID mapping and retention legality.
