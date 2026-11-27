# 20 — Stage4 Invariants Preservation Gate

All **32** Stage4 invariants are mapped to a logical enforcing owner and at least one Stage5 candidate test or an explicitly indicated follow-up. `COVERED` means *traceably mapped*, not passed.

| Invariant | Description | Responsible module(s) | Candidate test(s) |
|---|---|---|---|
| `S4-I01` | One ACTIVE organization per User (MVP) | `BE-M01` | C03 |
| `S4-I02` | REMOVED membership terminal | `BE-M01` | C08 |
| `S4-I03` | Admin grant distinct from operational role | `BE-M01/BE-M02` | C04 |
| `S4-I04` | At least one protected Admin path | `BE-M01` | C03+C04 (add race test Stage6) |
| `S4-I05` | Org/resource/action/rights gates | `BE-M02` | C06+C37 |
| `S4-I06` | Original DocumentVersion immutable | `BE-M04` | C07 |
| `S4-I07` | Source version provenance traceable | `BE-M04` | C08 |
| `S4-I08` | AI output never equals approved field | `BE-M05/BE-M06` | C01+C09 |
| `S4-I09` | Review scoped to exact version and independent human | `BE-M06` | C11+C12 |
| `S4-I10` | Link exact two versions + scoped relationship | `BE-M07` | C14+C16 |
| `S4-I11` | Same Case/PO not sufficient for link | `BE-M07` | C15 |
| `S4-I12` | Comparisons explicit and rule/input qualified | `BE-M08` | C17+C18 |
| `S4-I13` | New version never inherits review/link | `BE-M04/BE-M06/BE-M07` | C13+C20 |
| `S4-I14` | Comparison Outcome vs Freshness vs Reliance distinct | `BE-M08/BE-M10` | C26 |
| `S4-I15` | Finding disposition cannot modify comparison outcome | `BE-M09` | C21 |
| `S4-I16` | Viewer summary lifecycle only if rights qualify | `BE-M02` | C05 |
| `S4-I17` | Rights are action/derivative/purpose-scoped | `BE-M02` | C37+C38 |
| `S4-I18` | Evidence amendments append not overwrite | `BE-M04` | C23+C08 |
| `S4-I19` | Protective hold limited and authoritative | `BE-M10` | C23+C24 |
| `S4-I20` | Hold propagation is dependency-aware | `BE-M10` | C25 |
| `S4-I21` | Evidence locator UNAVAILABLE is first-class | `BE-M05/BE-M04` | C10 |
| `S4-I22` | No permission of source implies derived rights | `BE-M02` | C37 |
| `S4-I23` | Catalog never treated as real offer | `BE-M11` | C29 |
| `S4-I24` | Catalog source claim separated from fictional scenario values | `BE-M11/EXT-AI-DATA` | C29+C30 |
| `S4-I25` | No Search/Chatbot/Autonomous action in MVP | `MVP SCOPE / all modules` | C28+C35 |
| `S4-I26` | Receipt subtype explicit | `BE-M05` | C40 |
| `S4-I27` | All 15 families targets not all released | `BE-M05 / founder release policy` | C40 (more family tests in Stage6) |
| `S4-I28` | Audit and decision coupled when consequential | `BE-M12 + affected owner` | C31 |
| `S4-I29` | Identity challenge not based only on membership ID | `BE-M01/BE-M06` | C08 |
| `S4-I30` | Source and record retention not invented | `BE-M04/BE-M02 / rights owner` | C39 (retention policy remains OPEN) |
| `S4-I31` | No unauthorized cross-case or cross-tenant evidence dereference | `BE-M02/BE-M04` | C06+C37 |
| `S4-I32` | No automatic external acceptance inference | `BE-M08/BE-M09` | C18+C21 |

## Special uncovered operational conditions despite design mapping
- Genuine source rights, independent recovery humans and exact confidentiality policy cannot be proved through synthetic tests.
- Rule qualification and Finding closure have not been approved by named competent authority; any test for them is a negative/default-deny check until policies are frozen.
- Stage4 invariants do not establish measured workloads or acceptable economics. Those need separate acceptance evidence.
