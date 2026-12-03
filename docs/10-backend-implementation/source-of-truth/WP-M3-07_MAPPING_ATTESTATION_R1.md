# WP-M3-07 Founder mapping attestation, revision 1

**Decision:** `FOUNDER_MAPPING_ATTESTATION_APPROVED_FOR_SYNTHETIC_TEST_ONLY`
**Attestation reference:** `syn-m307-mapping-attestation-r1`
**Mapping reference and revision:** `syn-m307-mapping-a`, revision `1`
**Issuer:** Mohamed Ayman, Founder / Backend Lead and accountable first-party synthetic evidence authority
**Decision date:** 2026-12-03 (Africa/Cairo)
**Repository baseline:** `globiqq/globiq-platform@3323096b31abae9a3acbba8a9dbb59d33f8cb9ee`, A2 v1.2

Evidence is the Founder's explicit instruction in the 2026-12-03 conversation, **WP-M3-07 — Founder Mapping Attestation & Scoped Recording Authorization**. This record transcribes that decision for local retention under L-042. L-041 separately records the fixture qualification and test policy. Neither this record nor an artifact hash represents a cryptographic signature or independent external shipment verification. No delegated issuer was designated in the instruction. [Approval Ledger](APPROVAL_LEDGER.md)

## Exact evidence and relationship

- Qualified mapping fixture: `fixtures/shipment_line_mapping.json`, ID `wp-m3-07-shipment-line-mapping-v1`, raw SHA-256 `4664f7fade681e241f2f2df82208c45923b3dc2837eeeca87cbc098fd1bae572`.
- Reviewed local draft: `WP-M3-07-B1-MAPPING-ATTESTATION-DRAFT.md`, raw SHA-256 `0528e431d145c8e5abd7d2bc3d0f259ae3ad4ebf99d24b8da2eb96d1c0e9bdb2`.
- Fictional shipment `SYN-SHIP-M307-01` and lot `LOT-SYN-A`: one explicit relationship between the following two exact source versions and assigned test line labels.

| Endpoint | Exact L-018 source and canonical raw SHA-256 | Assigned test line |
|---|---|---|
| Invoice | [IV-01.content.json](../../../tests/fixtures/synthetic/invoice_pl/IV-01.content.json), fixture `IV-01-content`, version `dv-syn-iv-01`, number `1`. SHA-256 `1302f028f0fca6467d082422ae2e7e13f390b2227548bc1017059da438e87b26`. | `SYN-INV-LINE-01` |
| Packing List | [PV-01.content.json](../../../tests/fixtures/synthetic/invoice_pl/PV-01.content.json), fixture `PV-01-content`, version `dv-syn-pv-01`, number `1`. SHA-256 `f40e5d173f197f84f920a21594bd2815756b2a6229561cde8cb9fefb7538f6da`. | `SYN-PL-LINE-01` |

On **each** endpoint the approved structured source selectors are `/fields/item_description`, `/fields/quantity` and `/fields/uom`. The line labels are assigned test constructs. This deliberately authored relationship is independent of shared PO, Trade Case, lot label, party name or quantity equality.

## Validity and failure behavior

- Scope: `WP-M3-07_DISPOSABLE_POSTGRESQL_TEST_ONLY`. Bind the attestation to the exact fixture bytes, exact source versions and digests, approved selectors and current qualified authority in each controlled disposable run.
- Validity window: `[run_epoch - 60 seconds, run_epoch + 900 seconds)`. Missing, expired, superseded, revoked, conflicting or mismatched evidence fails closed.
- Future revocation and supersession require distinct append-only evidence. Retain prior attestations, the original draft, frozen fixtures, and existing ledger rows unchanged.

This attestation supplies first-party fictional mapping evidence only. It certifies no real shipment, commercial compliance, extracted-data accuracy, quantity equality or customer transaction. BE-M06 and O22 each still need explicit implementation authorization. Live review, mapping and O35 authority remain uncommissioned. Human QA is `NOT_PERFORMED`; WP-M3-07 product tests are `NOT_RUN`.
