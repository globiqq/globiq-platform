# BA-02.11 — Validation Plan, Falsification & Readiness Gates

## 1. Three kinds of readiness

**Analytical verification:** terminology, decision boundaries and traceability consistent (document QA possible now).  
**Stakeholder confirmation / legal-policy validation:** an actual competent party agrees this describes **their** roles, rights and rules (not done).  
**Security/field/business validation:** real or authorized simulated pilot confirms enforcement, cost and value (not done).

## 2. Operational and safety validation portfolio

| Plan | Decision uncertainty | Trial/evidence requested | Failure / redirect |
|---|---|---|---|
| VA-01 (V-01) | Real actor, buyer and authority paths | Redacted recent importer cases; actual permission/purchase chain; conflicting roles | Title-based model does not match real roles → update ST/OD |
| VA-02 (V-04) | Issuer vs uploader and report coverage | Sample permitted inspection records with scope/authenticity verification | Verifier cannot establish issuer or lot → restrict assurance claims |
| VA-03 (V-05) | One-firm value | Matched cases existing workflow vs Globiq-assisted solo; active minutes incl transcription/training | Net effort rises/no reliable benefit → revisit D01 adoption hypothesis |
| VA-04 (V-06) | Incremental collaboration | Approved partner counterpart workflow vs offline/solo; permission cost and delays | Added friction exceeds benefit → keep optional or narrow feature |
| VA-05 (V-09) | Cross-org privacy/agent control | Threat model, wrong-org access, revoked grant, prompt-injection, data derivative, approval bypass tests | Leak/unauthorized action → do not process live data or grant tool action |
| VA-06 (V-07) | Economic buyer | Real last purchase and authorized budget/signature signal | Unfunded interest → buyer/offer hypothesis still open |
| VA-07 (V-08) | Feasible unit economics | Actual compute, storage, support, approval/review time, license and security cost | Marginal unit cost exceeds realizable receipts → simplify scope |
| VA-08 (V-10) | Context validity | Jurisdiction, commodity, trade lane and licensing review for accessible buyers | Unsupported live rules/data → restrict market/lane or hold launch |

No samples, legal opinions, budgets, fixed thresholds or controlled trials are represented as completed. Before field test agree data permission, denial expectations, risk owner, stop rule and evidence quality bar. Synthetic scenarios don't validate actual buying or legally authorized action.

## 3. Gating matrix (carry-forward BA-01 IDs)

| Gate | BA-02 closure state | What would support future approval |
|---|---|---|
| G-01 — BA-01 baseline | Approved conditional analysis | Prior founder signoff and immutable package; not scope validation |
| G-02 — Authority model | **Conditional conceptual, client-specific authorities open** | Real role/agency/policy map verified by competent owners |
| G-03 — Process + rules | **Open**, BA-03/04 needed | True AS-IS, state and dispute branches, competent rule signoff |
| G-04 — Market + WTP | **Unvalidated** | Real buyer, comparable cases, paid/budget intent evidence |
| G-05 — Data rights + security | **Open; live-data/external-disclosure blocking** | Rights, retention, identity, tested access isolation and revocation controls |
| G-06 — AI/technical evidence | **Unvalidated** | Verified model quality, injection tests, cost and allowed actions |
| G-07 — MVP selection | **Not decided** | Separate founder scope decision under value/legal/technical evidence |
| G-08 — Launch readiness | **Not decided** | Country/commodity/lane and operational/legal clearance |

**Documentation Gate:** may pass, because D01..04 and open boundaries are recorded. **Detailed requirements gate:** partial only, dependent on BA-03/04 plus owner input. **Live-data or consequential action gate:** blocked where rights and authorization are unknown, independent of documentation status.

## 4. Cost and falsification guardrails

`Net effort` includes added approvals, reviews, evidence preparation, account invitations, delayed responses, support and duplicate entry; positive documentation isn't equal to customer savings. `Time to authorized action` differs from elapsed third-party delay and `time to confirmed business resolution`. Report unresolved cases without survivorship bias. Test false sharing **and** false rejections caused by excessive bureaucracy. A data policy too cumbersome may fail H-64/65 even if access control is strong.

## 5. Specific unresolved decision owners

`OD-01/03/04/09`: client principal/competent policy and commercial owners; `OD-02/06/07`: relevant rights/legal/data owners; `OD-05/10`: security and authentic actor principal; `OD-08`: process owner; `OD-11/12`: Founder/Product and real economic buyer. Owners are *proposed* until confirmed. Trigger re-analysis after a failed control trial, mismatched policy, partner rejection, new jurisdiction, regulator-status claim, revised buy signal or altered technical data/license scope.
