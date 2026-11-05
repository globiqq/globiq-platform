# 03 — Evidence Ledger & Integrity Notes

## 3.1 Evidence vocabulary and independence

**Confirmed source fact:** وصف ما تقوله وثيقة منشورة أو معيار/صفحة رسمية ضمن سياقها؛ ليس إثبات تطبيقه على صفقة بعينها. **Reported incident:** ادعاء حالة في مقابلة/منشور لم يُراجع من خلال سجلات الشحن. **Professional/market signal:** طلب وظيفة أو خدمة؛ لا يمثل incidence rate أو SaaS demand. **Narrative:** قصة Globiq تخيلية بالكامل. **Interpretation:** استنتاج بحثي له بدائل تفسيرية.

**Source IDs:** `SRC-P01` story؛ `SRC-P02` legacy proposal؛ `SRC-P03` Egyptian logistics report؛ `SRC-P04` community first research؛ `SRC-P05` community second research؛ `SRC-P06` six user-supplied screenshots؛ `SRC-P07` Product-Discovery-Skill؛ `SRC-I01` informal relative discussion؛ `SRC-Wxx` public references. Individual user identities/email addresses are deliberately excluded.

### 3.2 Informal first-hand stakeholder testimony

| ID | Source | Descriptive record | Support | What it cannot prove | Follow-up |
|---|---|---|---|---|---|
| INT-01 | Informal discussion relayed by founder; relative employed in Kuwait importing perfume-related goods; direct company records unavailable | Procurement/operations involving China supplies -> Italy production -> Kuwait receiving; invoice/packing/PO review; lead-times, contractual concern, shortages/damage reported; integrated platform and WhatsApp alerts viewed favorably, docs-only purchase viewed unfavorably | Shows plausible operational complexity; suggests document≠physical reality and interest in coordination | Not an authorized corporate interview; no quantified loss, repeat count, WTP, generalizability or contract proof | With permission, later obtain anonymized role/process chronology and economic buyer interview; do not ask for confidential docs |

### 3.3 Community post ledger (unique reports / archived screenshots)

| ID | Source reference | Substance | Class | Confidence/limit | Related H |
|---|---|---|---|---|---|
| E-01 | SRC-P04 / SRC-P05 | Trade/shipping setbacks and returns alleged by public commercial page, 15 Oct 2026 | Reported public commentary | Low; no independent operational records; marketing/business page | H-22/H-28 |
| E-02 | SRC-P04/P05 | Broker claims delays often due to missing document/procedure | Practitioner assertion | Low; interested service provider; no rates | H-13/H-16/H-23 |
| E-03 | SRC-P04/P05 | Road blockage/exports to Sudan narrative, AI-labelled content | Unreliable contextual mention | Very low; excluded from priority signals | H-28 |
| E-04 | SRC-P05 | Importer states broker uploaded blank document instead of Form 4 in Nafeza; shipment release affected | Single reported incident | Medium for existence of a *report* of operational failure; details and fault unverified; simple validation might detect blank attachment | H-13/H-16/H-22/H-25 |
| E-05 | SRC-P05 | User seeks experienced customs broker for office furniture imported from China | Service request | Low–medium demand signal; not SaaS purchase | H-06/H-39 |
| E-06 | SRC-P05 | Person asks how to avoid fraud when sourcing from China | Inquiry | Low; trust concern, no confirmed fraud | H-04 |
| E-07 | SRC-P05 | Customs/logistics specialist recruitment | Job advertisement | Background role context only; not skills shortage proof | H-24 |
| E-08 | SRC-P05 | Another logistics employee recruitment | Job advertisement | Context only | H-24 |
| E-09 | SRC-P06 / image 1000507990.jpg | Large factories request Logistics & Operations Officer skilled in docs, shipping, customs and coordination | Job advertisement | Job duties only; not evidence of process failure | H-24 |
| E-10 | SRC-P06 / image 1000507991.jpg | Importer reports Chinese goods at port; CargoX/Nafeza documents issue, demurrage/ground charges increasing; screenshot shows green validation indicators | Reported single incident with UI screenshot | Cannot prove which system step failed, any party's fault, total charge or successful E2E submission | H-15/H-22/H-25/H-27 |
| E-11 | SRC-P06 / image 1000507992.jpg | Buyer seeks full-service company covering sourcing, manufacturer vetting, samples, inspection, freight, customs and delivery | Explicit managed-service request | Stronger signal of interest in managed service; NOT evidence of SaaS demand | H-04/H-06/H-08/H-41 |
| E-12 | SRC-P06 / image 1000507993.jpg | Logistics professional seeking a position, lists docs, schedules, clearances and customer communication | Job-seeking description | Maps roles, does not show issue rate | H-24 |
| E-13 | SRC-P06 / image 1000507994.jpg | Food importer explores irrevocable LC, 20/80 payment idea and SGS certificate to reduce quality risk | Pre-transaction risk inquiry | No actual loss or banking guarantee established; individual conditions need expert review | H-19/H-36/H-60 |
| E-14 | SRC-P06 / image 1000507995.jpg | Seeks customs broker for hibiscus shipment Nigeria->Alexandria; requests clarity on costs and specialist service | Explicit service demand | No direct proof of demand for marketplace subscription; 'document rental' wording needs legal scrutiny | H-06/H-11/H-39 |

**Dating caution:** Founder viewed the posts recently; screenshots show differing post dates (some month/day without year, E-14 Dec 2025). Date first *observed* cannot be silently replaced with original posting date. Public links, poster identities and documentary proof not archived; do not quote personal contact details. **Deduplication:** E-01…E-03 from round-one source are also summarized in round-two; they are **same evidence**, not independent examples.

### 3.4 External source types

| Category | Role in evidence | Limitation |
|---|---|---|
| Regulations/customs official sources | Document specific legal/procedural requirements for given lane/version | Not generalizable to other jurisdiction; requires legal review |
| ICC DSI, trade standards, NIST/OWASP | Establish vocabulary/risk/interoperability patterns | Not proof Globiq implements them or is differentiated |
| OECD/WTO/ICC surveys | Research context and adoption barriers in stated populations | Not representative of Globiq's initial target by default |
| Competitor official sites | Vendor-stated capability/pricing/marketing | No hands-on verified benchmark; changing terms |
| Data repository cards | Dataset purpose, examples, licensing statements | Claims require sample inspection and counsel before commercial integration |
| Historical original proposal | Hypotheses and conceptual designs | Its old Egypt agriculture launch, pricing and architecture are *not adopted* by later decisions |

### 3.5 Sourcing rules for BA/Design

- Add **Evidence ID** and **epistemic label** to every important factual assertion.
- Keep `reported loss` separate from `observed bank/customs system status` and from root-cause diagnosis.
- Never treat `E-09/E-12` recruitment as evidence of shortage or prospective license income.
- For reports about dangerous/illegal shortcuts or services, preserve as reported context only; do not convert into supported workflow.
- Respect privacy: never embed contact information from anonymous community screenshots or identifiable employer data of the interview relative.
- Recheck public source edition, dates and terms when using data in actual product.
