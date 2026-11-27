# Risks, open decisions and STOP conditions

| Risk / open item | Impact | Safe default / next decision |
|---|---|---|
| `main` observed `protected:false`, CODEOWNERS routing not enforcement | Unsafe merge by an agent or one author | Manual human merge control now; investigate plan-limited branch rules before M0-02 |
| Backend Architecture Stage04–11 source packages not yet in GitHub main | Agents may see old context or invent policy | M0-01 source import with SHA/authority ledger; missing source BLOCK |
| Docs migration statements may not match actual branch tree | False claims about what was merged | Verify git history/tree for both branches and update navigation through reviewed PR |
| Django/DRF vs FastAPI open | Expensive rewrite if early choice | Same-oracle M1 A/B, no untested winner |
| PostgreSQL SQL, RLS, tenant guards not product-tested | Cross-org data exposure and concurrency race | Real PostgreSQL M2 integration, not SQLite proof |
| `D1.31` triage mechanics only recommended | Unauthorized hold automation | Default-deny affected actions; seek qualified founder policy when needed |
| Real files/OCR provider rights unknown | Unauthorized data egress | Synthetic only, no outside processing |
| Finding closure / trade rule publication authority open | Impermissible commercial outcome claims | Disable mutations/publish; test fixtures cannot grant authority |
| Recovery last admin requires independent humans | Emergency privilege escalation | No live recovery until persons and procedure qualified |
| Catalog data license and derivative publication unknown | Misrepresentation and rights exposure | Clearly labeled manually authored synthetic sample only until proven rights |
| Real pilot reviewer confidentiality gate open | Excessive document disclosure | No real-customer pilot |
| Load, cost, RTO/RPO/SLO not measured | False commitments or unsustainable infrastructure | TBD until real measurements and founder targets |
| No independently eligible reviewer assigned | Self-review of protected changes | Block acceptance; AI review supplementary only |
| Only Docs integrity CI currently known | False green for API/security | Implement actual backend CI in M0 before protected work |

See `registers/FINAL_GATES_AND_APPROVALS.csv` and original `02_Work_Breakdown/06_POLICY_GATED_BACKLOG.md` for authority/NO-GO mapping. These are planning risks, not resolved incidents.
