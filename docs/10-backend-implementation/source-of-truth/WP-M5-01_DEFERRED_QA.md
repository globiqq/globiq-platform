# WP-M5-01 — Deferred Backend QA handoff

**Delivery boundary** · `PARTIAL_ENGINEERING_SLICE` · Human QA `NOT_PERFORMED`. The Founder owns the later Backend handoff. Full WP-M5-01 and M5 acceptance remain pending.

| Pending decision and owner | Evidence and acceptance checks |
|---|---|
| Storage provider and operational custody — Founder to appoint security and operations reviewers | Qualify provider, private access, tenant isolation, service identities, credential rotation, permissions and physical custody. Verify same-byte replacement, object identity, unavailable/corrupt objects and protected-source exposure under the selected architecture. |
| Source rights and original evidence — qualified rights owner and assessor, unassigned | Qualify exact versions, permitted operation, purpose, recipient and effective revocation. Verify real original locators against source bytes without exposing foreign evidence, raw paths or unrelated content. |
| Delivery and revocation — Founder to appoint security reviewer | Confirm denial before access, while work waits and before handoff. Test any future delivery handle on the actual architecture before claiming it is immediately revocable. |
| Retention, deletion and legal hold — competent policy authority, unassigned | Define criteria for protected retention, legal holds and eligible orphan disposal. Prove unresolved items do not publish or disappear. |
| Recovery and independent verification — Founder owns handoff | Verify interrupted stage/seal, unknown database commits, missing or replaced committed bodies and mismatch after restore. Check authoritative receipts, held history, tenant separation, least privilege, concurrent operations and audit rollback. |

The bounded technical result covers the L-018 synthetic sources IV-01, IV-02 and PV-01 in disposable Linux custody. It leaves provider integration, public O15, original PDF/image evidence, legal retention and real-data operations `NOT_RUN`. S4-I07, S4-I17, S4-I30 and S4-I31 govern these checks. ADR-06 remains `RECOMMENDED_UNVALIDATED`. [Canonical packet](../Backend-Implementation-Plan/04_Final_Handoff/task_packets/WP-M5-01.md) · [Source pins](SOURCE_PINS.csv)

Baseline `9ae70d8e547c68fd5cd283b2a8bf8334a60d62f9` passed 16 checks. The delivery PR records its final-head commands, fixture hashes, Linux and PostgreSQL evidence, and residual risks. [Baseline Backend CI](https://github.com/globiqq/globiq-platform/actions/runs/46580202862)
