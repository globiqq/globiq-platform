# 04 — Opportunities, Competitors, Value & Market Economics

## 4.1 Opportunity map and research tracks

| ID | Opportunity | Primary value hypothesis | Segments | Research status |
|---|---|---|---|---|
| O-01 | Document Assurance & Human Confirmation | تقليل إعادة العمل والالتباس وتحسين كشف اختلافات مؤثرة مع عدم الإيهام بتأكيد البضاعة | S-02/03/04/05 | High *priority to study*, outcome not proven |
| O-02 | Trade Workflow Coordination | وضوح المهمة والحالة والمالك يقلل follow-ups والانتظار القابل للتجنب | S-02/03/04/05 | High priority, economic baseline absent |
| O-03 | Supplier/Buyer Discovery & Trust | الوصول إلى خيارات مؤهلة مع مصدر واضح للادعاءات | S-01/04 | High priority, live supplier dataset unavailable |
| O-04 | Offer and landed-cost intelligence | مقارنة بنود شاملة بدل السعر المنفرد | S-01/02/04 | Medium–high, pricing coverage unproven |
| O-05 | Order/shipment fulfillment visibility | ربط PO والإنتاج والفحص والشحن والاستلام والاستثناء | S-02/03/04 | High priority, relevant live events may be unavailable |
| O-06 | Compliance/risk guidance | تقليل الحيرة والإحالة للمصدر الصحيح عند الإجراءات المتغيرة | S-01/02/04/05 | Medium priority, high legal/reliability risk |

**Track A:** O-03/O-04 وبعض O-06. **Track B:** O-01/O-02/O-05 وبعض O-06. البدائل تختلف؛ دمجها في منتج واحد **فرضية مركبة** لا ميزة معتمدة. Track B له شواهد تشغيلية أكثر تحديدًا، لكن لا اختيار نهائي لأول Segment أو MVP.

### 4.2 Candidate differentiation (must be benchmarked)

- **DG-01:** outcome-linked document+inspection+exception workflow أفضل من الجمع اليدوي الحالي/حل موجود.
- **DG-02:** independent-to-collaborative adoption يقلل cold-start/adoption friction.
- **DG-03:** cross-workflow decision support بين discovery/offer/docs/shipment يزيد منفعة يمكن قياسها.

**Counterclaims to test:** المنافس قد يدعم نفس الوظائف؛ تكرار البيانات قد يرفع كلفة التشغيل؛ أدوات قائمة قد تكون أكثر موثوقية؛ طلب managed service قد لا ينتقل لمنصة SaaS؛ بعض العملاء لا يرغبون مشاركة بيانات الأسعار أو الصفقات.

## 4.3 Existing alternatives & competitor capability map

| Name / group | Adjacent advertised or observed function | No unsupported claim |
|---|---|---|
| Alibaba.com, Tradewheel, Tridge | B2B discovery / supplier exposure / agriculture or trade intelligence | Quality of trust checks and conversion not tested |
| Freightos | Freight comparison, booking, data, tracking according to vendor | Coverage, pricing and lanes vary; no global quote guarantee |
| IncoDocs | Export document creation and management / paid plans | Not proof document AI customer WTP in our segments |
| ImportGenius | Historical shipment/trade intelligence subscriptions | Trade records are not live inventory or supplier commitment |
| CargoWise | Order/shipping/customs/document workflow ecosystem | Existing integrated competitor; Globiq not first by default |
| KlearNow.AI, Digicust, Traydstream | Document AI, customs workflows or trade-finance document checks | Check applicability, accuracy, regional support hands-on |
| Nafeza & other official single-window systems | Official filing and workflow in covered regimes | Globiq complementary; not substitute or unlicensed conduit |
| Internal ERP/TMS, Excel, email, WhatsApp | Existing process and habits | Cost-of-change; baseline comparator, not 'no solution' |
| Brokers, inspectors, managed service firms | Human expert validation, sourcing, shipping | May be competitors/partners or alternatives |

Vendor descriptions are **public claims** not benchmark results. No positive uniqueness statement is authorized from this table.

## 4.4 Customer value and metric design

**Need**: job, pain and consequence. **Value**: measurable improvement over best realistic current alternative. **WTP**: decision-maker's commitment, not applause or survey enthusiasm.

- Document review: compare elapsed time, expert-labelled substantive error precision/recall, false alert burden, time to resolve exception, and user effort including review of AI suggestions.
- Supplier discovery: compare qualified counterparties and reasoning, response rate, time-to-useful-quote, supplier data freshness and rate of unverifiable claims.
- Workflow: measure wait times, follow-ups, lost handoffs, incomplete cases, escalations, labor-hours *net of* onboarding and new confirmations.
- Shipment assurance: measure discovery timing of material discrepancy, type/quality of evidence, inspection/claim process burden, not alleged automatic recovery.
- Offer/cost: compare total included/excluded estimated line items, quote expiry, all-Incoterms comparability, misses and false certainty.

**No numerical KPI targets exist** until baseline and domain owners agree. Better click count does not imply a better trading outcome.

## 4.5 Business Model Candidate Matrix

| BM | Possible payer & unit | Advantage | Unproven or disconfirming possibility |
|---|---|---|---|
| BM-01 Subscription / Hybrid SaaS | Importer/exporter/operations; company/seat/cap + usage | Independent value and recurring use | Sparse demand, migration/training, support cost, churn |
| BM-02 Usage fee | Per package / documented job / shipment review | Tracks workload | Variable inference cost, overage friction, low-value tasks |
| BM-03 Qualified lead / referral | Supplier/service provider per qualified lead | Fits discovery | Attribution, gaming, lead quality, transparency |
| BM-04 Transaction fee | A bookable/tracked service or trade transaction | Captures event-linked value | Off-platform deal, legal role, split responsibility |
| BM-05 Premium Intelligence | Subscription to authorized market insight | Data-based value | License, age, bias, reproducibility |
| BM-06 Sponsored Listings | Explicitly marked promoted opportunities | Revenue potential | Trust and ranking conflict; never masquerade as objective recommendation |

**No pricing approved.** Historical proposal EGP prices are abandoned hypotheses; current vendor prices change and are not a suggested Globiq fee. H-69/H-70 investigate independent/network monetization.

### 4.6 Unit economics model (no invented inputs)

- Revenue_per_customer = subscriptions + actual usage + trackable qualified paid events (avoid double-counting).
- Variable_delivery_cost = OCR/LLM calls + data licenses allocated + storage/bandwidth + support + human review + payment/commission/refund costs.
- Contribution = revenue - variable_delivery_cost. Net value additionally depends on fixed costs, CAC, churn, obligations and privacy/security overhead.
- Customer value = credible time savings + avoidable *causally linked* losses + attributable incremental commercial value - new operating effort/cost.
- Baseline/time/value cases and assumptions must be tested separately by segment/region/volume.

## 4.7 TAM / SAM / SOM without false precision

**Method:** choose segment/lane/country/sector first; obtain enterprise counts and eliminate overlap importers/exporters; filter for actual reachable workflows/regulatory/tech conditions; estimate segment-specific spend from evidence; estimate acquisition based on channels and conversion. Official datasets e.g. OECD Trade by Enterprise Characteristics, Eurostat TEC, US Census identified importing/exporting companies can support counts in their coverage. UN Comtrade/BACI support trade-flow and segment context, not buyers count; 1 USD in trade does not equal product revenue.

TAM = eligible firms with relevant need × defensible spend, SAM = supported geography/product/language/constraints subset, SOM = genuinely attainable paying adoption within horizon. **Current state: market-sizing methodology ready, values not validated, no global TAM published.**

## 4.8 Preliminary commercial recommendation

Research both Track A and Track B; permit BA on RJ-01/RJ-02, with higher process detail for incident-rich Track B as **documentation convenience, not irrevocable commercial ranking**. Before an actual MVP commitment, compare smallest demonstrable outcomes and allowed data access, then bring proposal for owner approval. Field WTP and pilot evidence required to justify pricing and GTM claims.
