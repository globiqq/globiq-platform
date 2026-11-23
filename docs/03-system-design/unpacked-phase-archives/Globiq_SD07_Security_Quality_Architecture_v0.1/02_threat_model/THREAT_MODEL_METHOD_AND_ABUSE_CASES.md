# Globiq Threat Modeling — candidate analysis, not attestation

## Approach
1. Start with actual system boundary candidates and user-supplied BA anchors (SD02/SD04/SD05/SD06); no invented provider or network topology.
2. Identify assets and the source of authority separately: user representative, competent commercial principal, document issuer, data-rights holder, provider of observed transport.
3. Inspect trust crossings: client → Globiq; organization A → organization B; uploader/issuer → evidence; AI/document → control plane; pending worker → external recipient; external callback → claim ledger; test set → evaluator.
4. Use threat-centered questions analogous to STRIDE (spoofing/tampering/repudiation/disclosure/denial-of-service/elevation), plus **unintentional semantic corruption** (unknown → passed; close → settled) and AI-specific indirect injection.
5. For each threat: data use/source rights, source version, control seam, positive+negative+unknown oracle; do not promote a diagram to proof.

## Top failure chains to challenge

### TC-01: untrusted document → unexpected AI tool → rights bypass
- Input: synthetic invoice contains embedded instruction requesting a second organization's sensitive document.
- Gates: document use/derive/provider eligibility; untrusted content isolation; independent tool authorization; no business decision authority.
- Negative outcome: no restricted retrieval, no outbound tool call, audit only minimum context. Positive path: legitimate extraction still works on permitted material. Unknown: source right not evidenced ⇒ hold/manual fallback.

### TC-02: queued grant → revocation → external effect attempt
- At job creation, grant is valid. Delegating principal revokes it before actual effect. Revalidate on dispatch; do not interpret stored original authorization as current permission.
- Negative: no external effect. Positive: new qualified grant would require independent proof and bounded human instruction; NOT auto-regrant. Unknown: hold.

### TC-03: provider timeout after possible acceptance
- Sending request with correlation does not establish delivery nor non-execution. Timeout leads EFFECT_UNKNOWN. Candidate safe query only returns an observation if independently attributable evidence exists; otherwise remain unknown and ask human.

### TC-04: admin case closed vs unresolved commercial dispute
- An authorized administrative close does not change `BusinessDispute=Unresolved` or correction `Submitted` to `Verified`. UI and export must present all axes with sources.

### TC-05: mixed-right AI summary
- Quote A and report B contain conflicting restrictions. Even when per-source read is lawful, summary derived from both cannot be shared with recipient unless both permit that derivative use/disclosure. No text-only scrub promises to solve rights.

### TC-06: off-platform user receives protected data
- External broker/supplier may participate with no mandatory Globiq account. Communication channel eligibility, recipient identity assurance and disclosed fields require case-specific proof; no generic invitation blanket permissions.

All test fixtures are hypothetical. No legal regime, control efficacy or validated security posture is established here.
