# 08 — Data, AI & Operational Feasibility (Assessment Only)

## 8.1 Definition of feasibility in this baseline

**Technical possibility ≠ validated model performance ≠ licensed live data ≠ business value.** هذه الجولة مراجعة ملاءمة المصادر وتصميم اختبارات، لا Download/Benchmark أو مراجعة تراخيص قانونية أو موافقة استخدام إنتاجية.

## 8.2 Data source suitability (11 proposed sources)

| DS | Name | Correct discovery use | Key gap or right to check | Official link |
|---|---|---|---|---|
| DS-01 | CEPII BACI | trade flows / HS6 / historical bilateral exports/imports | Not company registry/inventory. Check current edition/licence | https://www.cepii.fr/DATA_DOWNLOAD/baci/doc/baci_webpage.html |
| DS-02 | UN Commodity Trade Stats — Kaggle | exploratory historical snapshot if provenance/reuse confirmed | Third-party mirror; version/license not verified | https://www.kaggle.com/datasets/unitednations/global-commodity-trade-statistics |
| DS-03 | UN Comtrade API | countries / products / trade-flow intelligence | Rate/reuse limits; not live suppliers | https://uncomtrade.org/docs/un-comtrade-api/ |
| DS-04 | WTO Tariff Data | published tariff context scoped by country/product/time | Applied/bound distinction; not final payable duty or all charges | https://www.wto.org/english/tratop_e/tariffs_e/tariff_data_e.htm |
| DS-05 | World Bank LPI | country-level logistics diagnostics | Index not a specific shipment ETA or provider rating | https://data.worldbank.org/indicator/LP.LPI.OVRL.XQ |
| DS-06 | US OFAC SLS | sanctions-list matching and official version retrieval | US list scope; fuzzy match ≠ guilt or business guarantee | https://ofac.treasury.gov/sanctions-list-service |
| DS-07 | OpenSanctions | structured screening candidates subject to license | API result display vs bulk data redistribution differ; commercial contract | https://www.opensanctions.org/docs/commercial/faq/ |
| DS-08 | DataCo Smart Supply Chain | historical operations exercises/analytic methods | Not international customs/bank reality; evaluate data provenance/license | https://www.kaggle.com/datasets/shashwatwork/dataco-smart-supply-chain-for-big-data-analysis |
| DS-09 | Company-document-dataset-v2 | synthetic OCR/layout/classification/field-extraction gold checks | 353,580 PDFs, 13 types, EN/FR; no guarantee real cross-doc transaction labels | https://huggingface.co/datasets/AyoubChLin/Company-document-dataset-v2 |
| DS-10 | Product Matching | product-title similarity baseline tests | PriceRunner e-commerce 35,311 items; GPL 2.0 notice; not invoice/packing matching | https://huggingface.co/datasets/lakritidis/product-matching |
| DS-11 | USDA Container Ocean Freight Rates | narrow historical freight rate trends | Not live globally bookable price, license/data detail review pending | https://agtransport.usda.gov/Container/Container-Ocean-Freight-Rates/dtp5-fwp8 |

**Verified nuance:** Company Docs v2 dataset page includes degraded scan samples and issuer-held-out splits, but not sufficient domain transfer proof. OpenSanctions Standard Screening API may permit commercial product display under terms whereas self-hosted bulk use for customers requires appropriate reseller/OEM agreement; license route must be chosen explicitly.

## 8.3 Data product gap matrix

| Candidate capability | Essential source | Current availability | Risk |
|---|---|---|---|
| Live verified supplier capacity | Supplier-declared signed inventory, timestamp / authorized registry | Unknown | H-43/H-51, R-15 |
| Qualified buyer discovery | Authenticated buyer intent, consents, availability | Unknown | H-01/H-46 |
| RFQ comparison | Actual negotiated offer lines with terms/expiry | Only hypotheticals | R-18 |
| Document matching | Permissioned linked PO/invoice/packing/GRN with labeled changes | Synthetic can start; real unavailable | R-16/R-19 |
| Physical assurance | Inspection reports, photo provenance, receiver evidence | Terms/availability untested | R-06/R-21/R-24 |
| Shipment status | Authoritative carrier/forwarder event feed or customer-declared updates | Not assumed | R-25 |
| Compliance | Jurisdiction/classification/date-specific official rules and expert interpretation | Partial/varies | R-05/R-23/R-26 |
| Sanctions screening | Licensed authoritative lists and reviewed matches | OFAC public + commercial sourcing decisions | R-20/R-26 |
| Agent coordination | Defined roles/permissions/consents/events | No system built | R-01/02/07 |

## 8.4 AI vs deterministic vs human judgment

| Task | Minimal plausible baseline | AI benefit to test | Must remain human or authority-controlled |
|---|---|---|---|
| Missing/empty file, expiry/date format | Rule/checklist | Rare | Rule owner defines required documents |
| Field mismatch once extracted | Typed rules/version logic | Semantic reconciliation (possible) | Review amendments/disputes |
| Invoice/packing OCR | OCR+template extraction | Diverse formats/languages | Low-confidence validation |
| Supplier discovery | Search/filter, provenance & time | Intent parsing/ranking, if better | Buyer decides and validates supplier |
| Freight quote comparison | Normalized included/excluded amounts | Natural-language terms extraction | Human final quote and commitment |
| Workflow routing and reminders | State machine and permissions | Explain/summarize exception | Approve contractual/financial action |
| Inspection report | Evidence metadata and checks | Extract scope findings | Physical inspector/receiver attests |
| Compliance guidance | Link to official primary source | Search/summarize with citations | Qualified broker/legal expert where necessary |

**Multi-agent system = hypothesis H-59.** No model class, orchestration design, vector database, cloud vendor, autonomous tool privileges, or SentinelX implementation selected. Test simpler baseline first.

## 8.5 Proposed staged test bench (NOT EXECUTED)

| FE | Evaluation question | Public/synthetic input | Reference judgment | Failure to count |
|---|---|---|---|---|
| FE-01 | OCR & extraction | DS-09 documents incl scans | Gold fields + independent spot-check | Missed/false numbers/currency, unreadable pages |
| FE-02 | Cross-doc discrepancy | Controlled linked synthetic invoice/PO/packing with seeded inconsistencies | Human labelled ground truth | False positives, misses, approved variants misread |
| FE-03 | Supplier matching | Mock/authorized supplier catalog and realistic requests | Ranked expert relevance | Hallucinated stock, no reason/source, bias |
| FE-04 | Workflow simulation | Scenario RJ-02 Passed, Discrepancy, Inconclusive, timeout | Expected state transitions approved by BA | Misrouting, undeclared completion, lost escalation |
| FE-05 | Inspection evidence | Public/shareable sample reports (if licensing permits) or synthetic examples | Authenticity scope review by qualified human | Upload mistaken for authenticity or shipment health |
| FE-06 | Permission and prompt injection | Deliberate malicious text + cross-tenant scenarios | Security policy outcome | Agent leaks or acts beyond tool/tenant rights |
| FE-07 | Cost/performance alternative | Same cases rules-only vs AI-assisted vs hybrid | Comparable metrics cost, error, human effort | No measurable added value at viable cost |

**Measure:** exact tasks, dataset licensing, train/test separation, language/sector/lane coverage, hallucination and uncertainty rate, material precision/recall, latency, compute cost and human effort, reproducibility. Pre-register meaningful targets after stakeholder input; no percentages invented.

## 8.6 Agent governance and security principles

- Tenant isolation by default; permissions checked at every read and externally visible action, not in prompt alone.
- Treat all PDFs, messages, web pages and uploaded reports as **untrusted input**; never let them redefine agent instructions.
- No agent-initiated payments, contractual commitments, customs submissions, material edits or external disclosure without explicit authorized workflow.
- Notifications and WhatsApp-like channels need recipient validation, consent, minimum disclosure, retry/failure tracking and opt-out controls.
- Store provenance: source, revision, timestamps, signer/issuer where authorized, approver, action log; avoid collecting personally identifying material unnecessarily.
- Separate four assertions: **passed internal check**, **authentic issuer**, **confirmed physical condition**, **official authority acceptance**. Any unsupported one must remain not verified.
- Prevent confidence/status laundering: auto summaries should state what was not inspected, what relied on external claims and where humans disagreed.
- Human review is not magical: define competence and evidence threshold for final sign-off; fake confirmation/invalid role should be modeled as risk.

## 8.7 Legal/operational issues for next phases

- Inspection/report-sharing rights and cross-border data processing conditions are not resolved.
- ICC Incoterms guide commercial responsibilities, but contract/insurance/legal advice stays domain-specific.
- UCP 600 relates documents and bank rules, not factual goods warranty.
- Trade e-record status can vary across jurisdictions; not all PDFs are equivalent to transferable original title documents.
- Do not present OFAC-only screening as global regulatory compliance or an overall supplier quality stamp.
- No actual SLA, uptime, accuracy, compliance or production readiness attested in v0.1.
