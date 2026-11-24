# 11 — Source Registry, Glossary & Change Log

## 11.1 Primary provided files (historical and current)

| SRC | Source | Use / limitations |
|---|---|---|
| SRC-P01 | `Globiq-Story.md` | Author's fictional end-to-end narrative and target vision; not interviews, sales, capabilities or proof of implementation |
| SRC-P02 | `Globiq_proposal.pdf` | Historical project proposal/market/technical assumptions under an old internal name. Current project name is Globiq. Its geographic start, prices, architecture, roadmap are **not approved** |
| SRC-P03 | `BainTrade_تقرير_مشكلات_الشحن_في_مصر.pdf` | Egypt-focused secondary logistics/customs research; not global estimates and may contain unverified news/data claims |
| SRC-P04 | `BainTrade_Facebook_Research.pdf` | Round-one small community study: around four posts/pages, two complaint-like signals, limited access |
| SRC-P05 | `Globiq_Discovery_Round2.pdf` | Round-two analysis: ~40 results screened, 6 logged posts, limited group browsing, no customer interviews |
| SRC-P06 | User-provided images `1000507990.jpg` … `1000507995.jpg` | Six community screenshots E-09…E-14; user observed recently but actual publication dates vary; no links or independent incident verification |
| SRC-P07 | `Product-Discovery-Skill.md` | Operating discovery discipline: evidence integrity, adaptive inquiry, conditional handoff, traceability |
| SRC-I01 | Founder-relayed informal relative discussion | Reported process in Kuwait perfume importer, China/Italy/Kuwait supply chain; confidential company records not authorized |
| SRC-P08 | `تخطيط تطوير المشروع.txt` | Historical collaboration/process preferences; not external market evidence |

## 11.2 Official, dataset and methodology web references (reviewed 21 Oct 2026 where noted)

The URLs below document **available information and scope**; future licensing/regulatory decisions require rechecking the effective edition at the moment of use.

| SRC | Name | URL |
|---|---|---|
| SRC-W01 | ICC Digital Standards Initiative | https://dsi.iccwbo.org/ |
| SRC-W02 | ICC DSI October 2026 announcement | https://iccwbo.org/news-publications/news/icc-digital-standards-initiative-announces-next-phase-of-operations/ |
| SRC-W03 | UNCITRAL/UNECE MLETR background | https://unece.org/trade/documents/2023/09/white-paper-transfer-model-law-electronic-transferable-records-compliant |
| SRC-W04 | OFAC Sanctions List Service | https://ofac.treasury.gov/sanctions-list-service |
| SRC-W05 | OpenSanctions commercial FAQ | https://www.opensanctions.org/docs/commercial/faq/ |
| SRC-W06 | Company Documents v2 (synthetic) | https://huggingface.co/datasets/AyoubChLin/Company-document-dataset-v2 |
| SRC-W07 | Product Matching dataset | https://huggingface.co/datasets/lakritidis/product-matching |
| SRC-W08 | Freightos vendor marketplace | https://www.freightos.com/compare-book-manage-freight/ |
| SRC-W09 | CEPII BACI | https://www.cepii.fr/DATA_DOWNLOAD/baci/doc/baci_webpage.html |
| SRC-W10 | UN Comtrade API | https://uncomtrade.org/docs/un-comtrade-api/ |
| SRC-W11 | WTO tariff data | https://www.wto.org/english/tratop_e/tariffs_e/tariff_data_e.htm |
| SRC-W12 | World Bank LPI indicator | https://data.worldbank.org/indicator/LP.LPI.OVRL.XQ |
| SRC-W13 | GS1 EPCIS standards | https://www.gs1.org/standards/epcis |
| SRC-W14 | NIST AI Risk Management Framework | https://www.nist.gov/itl/ai-risk-management-framework |
| SRC-W15 | OWASP GenAI LLM Top 10 | https://genai.owasp.org/llm-top-10/ |
| SRC-W16 | OpenSanctions API docs | https://www.opensanctions.org/docs/api/ |
| SRC-W17 | QIMA inspection services | https://www.qima.com/ |
| SRC-W18 | SGS testing/inspection services | https://www.sgs.com/ |
| SRC-W19 | OECD TEC | https://www.oecd.org/en/data/datasets/trade-by-enterprise-characteristics-tec.html |
| SRC-W20 | Eurostat TEC | https://ec.europa.eu/eurostat/web/international-trade-in-goods/database |
| SRC-W21 | US Census profile of trading companies | https://www.census.gov/foreign-trade/Press-Release/edb/ |

**Review limits:** not every competitor was hands-on tested, and all current prices/terms/regulations must be reconfirmed. Source URLs are bibliographic pointers, not evidence that Globiq has a contract with any named vendor.

## 11.3 Terms and careful definitions

| Term | Meaning in this dossier |
|---|---|
| Product Discovery | Investigation of problem, people, alternatives, outcomes, constraints and defensible next decision |
| Desk Discovery | Investigation based on literature/public evidence and concept analysis; incomplete field validation |
| Field Validation | Authorized interviews, observations, tests/paid trials on target customers |
| Evidence vs hypothesis | Record of concrete source vs proposition still needing falsifiable check |
| RJ | Reference Journey used for BA context, not a final feature list or signed contractual workflow |
| RFQ | Request for Quotation, may precede shipment documentation |
| MOQ | Minimum Order Quantity |
| Incoterms | ICC commercial delivery terms; not universal quality guarantee or full legal contract |
| Landed Cost | Cost estimate with inclusions, exclusions and assumptions, not necessarily a binding all-in offer |
| Document Passed | Only no discrepancy detected in executed checks over available readable inputs |
| Document Authenticity | Evidence document actually originated from alleged issuer; separate from upload |
| Inspection Scope | What units/lot/sample/location/time were physically checked, and by whom |
| Physical Confirmation | Human/report attestation of condition at a specified moment; never inferred from matching PDFs |
| External Acceptance | Explicit authority/bank/partner confirmation, not assumption based on platform state |
| Agentic AI | Proposed assisted automation bounded by policy, rights and human oversight; not a particular multi-agent stack |
| Economic Buyer | Decision-making budget owner, may differ from day-to-day user |
| Independent Value | Potential benefit to one company without requiring partner accounts; hypothesis, not proven economics |
| Collaborative Value | Potential incremental benefit from parties sharing permitted states/evidence; hypothesis |
| Provisional Baseline | Versioned analysis available for downstream work without claiming full validation |
| Conditional Handoff | Proceed to BA under known assumptions and review gates; no guarantee for market/MVP/production readiness |

## 11.4 Release notes (v0.1.1-RC)

- Consolidates agreed DQ-004…DQ-012 decisions, contextual DQ-001…DQ-003, H-01…H-74 and R-01…R-29.
- Corrects row-specific supporting evidence in H-01…H-74, clarifying where public signals cannot establish the particular hypothesis.
- Clarifies that DQ-012 did not itself accept the post-drafting documentation quality.
- Adds E-09…E-14 screenshot evidence, cross-source deduping, distinctions between reported and independent evidence.
- Names RJ-01 & RJ-02 as BA reference (not final MVP scope).
- Corrects historical proposal assumptions to **proposed/superseded by later decisions** where relevant.
- Adds documentary accuracy vs authenticity vs external acceptance vs physical truth as distinct dimensions.
- Preserves unexecuted test status and future Field Validation backlog.

**Next release condition:** BA elicitation, more credible field evidence, tests performed, corrected source provenance, confirmed rights/licensing or new owner decisions; update the impact graph and version number.
