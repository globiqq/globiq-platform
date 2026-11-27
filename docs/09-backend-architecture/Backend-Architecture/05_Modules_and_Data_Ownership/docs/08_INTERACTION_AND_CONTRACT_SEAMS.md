# 08 — Interaction Seams (Stage6 Inputs, NOT frozen APIs)

Each seam is classified as command/query/decision/fact/proposal without selecting REST, message bus or in-process calls. Stage6 must define schema, error, authorization, contract owner, retries, versioning and timeouts.

| ID | Initiator | Counterpart | Meaning | Kind | Failure / guard |
|---|---|---|---|---|---|
| S01 | `BE-M03` | `BE-M01/BE-M02` | CreateCase eligibility | COMMAND+DECISION | Denied/no cross-tenant case leak |
| S02 | `BE-M04` | `BE-M03/BE-M02` | Upload exact version into authorized case | COMMAND+DECISION | No original overwrite; no uploaded file meaning authenticity |
| S03 | `BE-M05` | `BE-M04/BE-M02` | Request extraction for allowed version | COMMAND | No external processing on unknown rights; attempt failed/unknown |
| S04 | `EXT-AI-DATA` | `BE-M05` | Return extraction candidates and evidence states | DATA PROPOSAL | Reject stale/mismatched/unsafe payload |
| S05 | `BE-M06` | `BE-M04/BE-M05/BE-M02/BE-M10` | Approve reviewed field scope | COMMAND+DECISION | HOLD or DENY, never silent inherited approval |
| S06 | `BE-M07` | `BE-M06/BE-M04/BE-M10` | Confirm exact version+scope link | COMMAND+DECISION | No confirmed link on shared PO alone |
| S07 | `BE-M08` | `BE-M07/BE-M06/BE-M02/BE-M10` | Request/run qualified comparison | COMMAND+DECISION | NOT_RUN/INCONCLUSIVE vs MATCHED; idempotent retry |
| S08 | `BE-M09` | `BE-M08` | Capture qualified run findings | FACT+STATE TRANSITION | No False Finding/Run mutation |
| S09 | `BE-M09` | `BE-M02/BE-M12` | Close finding with reason | COMMAND+DECISION | Never rewrite comparison outcome |
| S10 | `BE-M04` | `BE-M10` | Submit maker amendment and request triage | FACT+ASSESSMENT REQUEST | Abuse/cross tenant denied |
| S11 | `BE-M10` | `BE-M06/BE-M07/BE-M08` | Hold impact & reliance check | DECISION+REFERENCE | No reliance during delayed projection |
| S12 | `BE-M11` | `EXT-AI-DATA/BE-M02` | Import permitted versioned synthetic release | DATA PROPOSAL+DECISION | Synthetic/real data contamination => reject |
| S13 | `EXT-FE` | `BE-M02 + data owner` | Fetch role & rights filtered projections | QUERY | Prevent detail/ID/enumeration leaks |
| S14 | `All protected module commands` | `BE-M12` | Required decision audit | FACT | Fail protected commit on required audit failure |
| S15 | `BE-M01` | `BE-M12/BE-M02` | Admin recovery authorization | COMMAND+DECISION | No universal admin bypass |
| S16 | `BE-M04` | `BE-M08/BE-M10` | New version affects prior comparisons | FACT+DERIVATION | No auto recheck; no false CURRENT |

## Stage6 fields to include for *every* protected seam
- **Who initiates and who owns?** Authorized actor/system identity, tenant, resource, purpose; no trusting client role/org claims.
- **Inputs:** typed reference, exact document/rule/scope revision, evidence provenance, rights qualification and policy version.
- **Output semantics:** positive/denied/unknown, error taxonomy, body projection, request/correlation ID, supported/unsupported field states.
- **Ordering and idempotency:** explicit retry key vs fresh user intent, concurrent revision guards, effect-time revalidation, unknown timeout recovery.
- **Security & disclosure:** source/derivative rights, recipient/purpose checks, safe Viewer summary allowlist; evidence download independently guarded.
- **Observability:** minimal safe audit with no raw invoice leakage; redacted logs/traces.
- **Compatibility:** evolution plan for AI payload, per-family profiles, catalog release and client DTOs.

## Contract release gates
**Open** until contract review: exact rule qualification authority, Finding disposition role/policy, pre-real-data rights, confidential case role scope, identity assurance during emergency recovery. No interface contract may silently decide them.
