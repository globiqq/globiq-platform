# Globiq — AI Architecture Foundation v0.1

## قرار توسيع نطاق المستندات — 2 نوفمبر 2026

قرر صاحب المشروع أن نطاق معالجة المستندات في أول تسليم يشمل **كل أنواع المستندات المذكورة في الدليل المرفوع**، بدل الحصر السابق في الفاتورة التجارية وقائمة التعبئة. المصدر: «دليل مستندات التجارة الدولية وهندسة المنصة الذكية(1).pdf» (صفحتان). وتشمل الأنواع المذكورة:

1. أمر الشراء (PO) والفاتورة الأولية أو البروفورما (PI).
2. الفاتورة التجارية (Commercial Invoice).
3. الاعتماد المستندي (L/C) وسندات التحصيل.
4. بوليصة الشحن البحري (B/L) وبوليصة الشحن الجوي (AWB).
5. كشف التعبئة (Packing List).
6. شهادة المنشأ (Certificate of Origin).
7. شهادات الفحص والمطابقة، مع الأمثلة المذكورة في الدليل SASO / CE.
8. الشهادات الصحية والزراعية.
9. البيان الجمركي والتصاريح، بما فيها ما يتعلق برقم ACID حسب انطباقه.

تشمل الرؤية في أول تسليم معالجة هذه الأنواع ضمن مسار المستندات الذي قرره صاحب المشروع؛ التفاصيل العملية والحقول والقواعد وحالات المقارنة لكل نوع تُستخرج من الدليل وتُفصّل مع المختص وتُختبر لاحقًا. الحقول الـ12 السابقة بداية مشتركة وليست سقفًا لباقي المستندات. لا يعني إدراج نوع أن كل معاملة يجب أن تتضمنه أو أنه متاح بالفعل في البيانات.

ذكر الدليل لاقتراحات مثل ربط البنك، إطلاق المدفوعات، التتبع الحي، الحسابات الجمركية، توليد العقود والإخطار الخارجي لا يحسم وحده اعتماد كل إجراء آلي أو تكامل. تُسجل كاقتراحات تحتاج قرار صاحب المشروع وتصميمًا وصلاحيات مناسبة؛ مراجعة مستند اعتماد لا تعني اعتماد منع التقديم تلقائيًا أو إصدار حكم قانوني. هذا التوسيع يعدّل نطاق التسليم المخطط؛ لا يثبت التنفيذ أو الدقة أو الجاهزية، ولا يغير تلقائيًا اعتماد BA التاريخي. الإنجليزية وPDF وWord والصور الممسوحة بشكل مبدئي، والصلاحيات، وOCR/NLP البسيط، وجزء البحث الصغير تظل وفق القرارات السابقة.


## تحديث قرار صاحب المشروع — 2026-11-01

**الأولوية الأولى:** تنفيذ معالجة المستندات بشكل كامل في أول تسليم، بدل القرار السابق باستهداف نصف عمليات المستندات. المقصود المبدئي في التصميم هو مسار متكامل من رفع المستندات المسموح بها وربطها بالمعاملة حتى الاستخراج والمراجعة والتصحيح والمقارنة وعرض النتائج والمتابعة وتسجيل الأدلة. تفاصيل العمليات التي يقصدها صاحب المشروع بكلمة «كامل» تُستكمل معه عند مراجعة ملف العمليات؛ لا نفترض استبعاد عمليات أو اعتماد عمليات إضافية من تلقاء أنفسنا.

**الأولوية الثانية:** جزء صغير من Intelligent Search Engine للمنتجات والموردين؛ نحتفظ باتجاه عرض نتائج تجريبية مع توضيح أنها تجريبية، بينما التفاصيل الدقيقة للجزء الصغير يحددها صاحب المشروع. مقارنة العروض تظل اختيارية إذا سمح الوقت وفق قراره السابق.

يشمل النطاق الآن كل أنواع المستندات في الدليل، وتظل القرارات السابقة بشأن الإنجليزية وPDF وWord والصور الممسوحة، والأشخاص المصرح لهم، وOCR وNLP البسيط سارية ما لم يغيرها صاحب المشروع. لا يعني «كامل» إثبات دقة كاملة أو جاهزية كل أنواع المستندات أو كل التكاملات أو التشغيل الذاتي. الجدوى والأدوات والتكلفة والاختبارات في مرحلة التقييم، وأي تغيير في نطاق التسليم يقرره صاحب المشروع. هذا القرار يحدّث النطاق الحالي، ولا يعيد كتابة الاعتمادات التاريخية المشروطة في BA.


**Date:** 2026-10-31 | **Status:** FOUNDATION COMPLETE — documented baseline with open decisions and deferred experiments; not an approved architecture, production release, or implementation plan.

## 1. Purpose and evidence discipline
Translate existing product/BA decisions into bounded architectural inputs for the first pilot and preserve a path to the wider vision. This is foundation work, not a redo of BA, a completed feasibility study, or evidence of actual implementation. Labels: **D** founder direction recorded in a source; **P** proposal; **O** open; **V** validated by an actual test. No item in this document claims a V result.

## 2. Source inventory and precedence
- [S1] Globiq Discovery v0.1.1-RC, README and conditional handoff: provisional desk discovery, field validation pending; DQ-012 conditional BA handoff, not a final MVP or production architecture.
- [S2] BA-04 v0.1.0 Conditional Baseline, README: founder-approved analytical model, not enacted customer policy; G-03 process/rules open. Separate claim/evidence, action/disclosure, approval/execution.
- [S3] BA-05 v0.1.0 Conditional Baseline, README and section 16: analytical baseline, requirements and acceptance scenarios remain candidates; implementation needs applicable scope, permissions, accepted test oracles and readiness decisions.
- [S4] Globiq ICEALEX Decision Log, current version 60, 2026-10-31, IDs BP-03-01, 02, 03, 12; BP-07-03, 04, 11. Later decisions govern the pilot planning context without silently rewriting S1–S3.
- [S5] Five diagrams #23, #32, #54, #60, #65 discussed in this conversation: design illustrations for bounded review, human routing, messaging, inter-agent exchange and security monitoring; not evidence of implemented features or approved technical choices.
- [S6] The two trade-documents / TradingDocs.ai guidance files described by the founder were not supplied for this review. Their contents are unknown; integrate with citations once obtained. The additional 28 diagrams and 68-name index have not been reviewed in this foundation and are not approved architecture by mere existence.
- Prior conversation identified search and document intelligence as MVP interests; S4 BP-03-02 subsequently approves a bounded initial pilot and places the broader marketplace and large-scale matching outside that pilot. A later founder decision includes a small search slice in the first delivery; its precise functions and relation to any controlled pilot remain open.

## 3. Current product and pilot boundaries
**D / BP-03-01–02:** initial controlled pilot direction is human-reviewed trade-document consistency plus exception coordination. Six groups: trade case workspace, scoped invoice/packing-list extraction and comparison, discrepancy review, authorized exception coordination, evidence/audit, pilot measurement. The founder has since selected twelve target fields, English and intended PDF/Word/scan support; detailed operations, variants, permissions and acceptance criteria remain open. Later, on 2 November, the founder included all guide-listed document types, including PO, B/L, certificate of origin and L/C, in first-delivery processing; precise regulatory checks and controlled-pilot release remain to be defined. Supplier discovery remains product direction; a small search slice is in first delivery by later founder decision, with precise functions and controlled-pilot inclusion to be clarified.

**D:** free, consented pilot is an intended experiment, not a signed customer commitment. Company accounts to be agreed per pilot. Founder reports some frontend/backend exist, while AI and coordinated workflow are incomplete; actual system capability has not been inspected [S4 BP-03-03]. Samples exist by founder report; sample rights, suitability and consumption are unverified [S4 BP-07-04]. No assumption of production readiness, measured accuracy, customer outcome or validated willingness to pay.

**Outside initial pilot per BP-03-02:** broad marketplace/large-scale matching, real-time freight tracking, automated regulatory decisions, transaction payments and autonomous deal execution. Separately, external official integrations, issuer authenticity verification, complete regulatory compliance and autonomous commercial decisions are not established and must not be represented as included.

## 4. Product boundaries: business, AI, human, security
| Boundary | Responsibility | Provisional interface / unresolved point |
|---|---|---|
| Business domain | transaction context, document versions, permitted comparison, case state, company-defined policy | Rules are versioned and explicitly approved by the relevant owner; do not promote BA candidate rules into universal policies. |
| AI processing | extract candidate values, locate supporting evidence, represent ambiguity; assist search only within its decided scope | Results are claims, not verified facts. Separate providers through replaceable adapters; compatibility and quality require retesting. |
| Validation and review | check value types, units, comparability and evidence; surface missing/conflicting/uncertain data | Model confidence ≠ evidence sufficiency ≠ decision authority; no invented threshold. |
| Human owner | review consequential findings and authorize permitted follow-up | Exact roles and approvals depend on customer/company rights and must be decided. |
| Access and security | isolate organizations, authorize purpose/action/disclosure, minimize retained data | Policy gates enforce authorization; a monitor such as SentinelX observes/alerts, not sole authorization. Design and failure handling are open. |
| Coordination | route bounded tasks and record sources, decisions and permitted actions | No commitment to autonomous agents, service count or external messaging in first release. |

## 5. Proposed logical flow (P; not a service/deployment decision)
Authorized user + trade context → intake/version evidence → rights checks → extract candidate fields → structural validation and source linkage → policy-approved comparison → review missing/conflict/uncertainty → human-controlled disposition / authorized follow-up → record evidence and measurement.

A proposed provider adapter takes a versioned request (organization/context reference, document version, permitted task, allowed content and settings) and returns candidate fields with raw/normalized value, unit when relevant, source document/version/page/locator when obtainable, uncertainty and missing/error state, plus processing versions. This is an illustrative contract to design and test, not an approved schema. Never assert source location when unavailable. Avoid automatic commercial acceptance. Prevent untrusted document instructions from authorizing operations.

Search target architecture is a separate branch: permitted source and freshness → user query → retrieval/filter/ranking → results with source and limits → feedback. A small search slice is in first delivery; precise functions and pilot inclusion remain open.

## 6. MVP versus later direction
| Capability | Initial pilot status | Later option, not commitment |
|---|---|---|
| Guide-listed documents including invoice and packing list | Founder-directed first-delivery processing target; per-type fields and comparisons open | More languages and specialized rules after evidence and rights. |
| Human review & exception coordination | Approved direction; concrete action permissions open | Richer collaboration/integrations subject to authority. |
| Evidence and audit | Approved direction; actual retention, access, log fields open | Expanded lineage and reporting if required. |
| Intelligent search | Small search slice included in first delivery; details and controlled-pilot inclusion open | Supplier/product matching after data rights, validation and scope decision. |
| Chatbot, multi-agent orchestration, SentinelX | Independent products, full functionality and implementation not approved for first pilot; basic necessary protections remain required | Expanded capabilities only if requirements and feasibility justify them. |
| L/C, UCP/ISBP, customs submissions | Not established for this pilot; no regulatory verdict claim | Domain/jurisdiction-specific design and qualified expert validation first. |

## 7. Risk and failure handling requirements for design
- Unreadable/missing field: mark unknown; retry only within rights and limits; request human input where needed. Do not invent content.
- Incomparable fields, units, versions or uncertain source: no definitive match/discrepancy until context is resolved; keep both sources and limits.
- Permission failure or uncertain cross-company sharing: stop affected access/transfer; preserve user-visible safe status; never imply consent from membership.
- Unsupported external action: do not send, approve, alter commercial terms or submit externally without explicit authorized path.
- Model/provider/monitor unavailability: record failure and determine safe retry/hold; fail-open vs fail-closed is an OPEN design decision, with sensitive access/action blocked unless policy explicitly permits otherwise.
- Logs: record identifiers, source references, decision/processing versions, outcome and timing as appropriate, while minimizing sensitive content; retention/access/deletion and third-party transfer subject to explicit decisions.
- Harmful document instructions: treat document content as untrusted data; evaluate authorization independently.

## 8. Data, quality and evaluation foundation
**O:** distinguish public demonstration data, development/test samples and pilot company data; ownership, consent, permitted transfer/provider use, retention and deletion need separate decisions. Synthetic samples support debugging, not proof of performance on real trade documents. Sample diversity, languages, quality, versions and ground truth require inventory. No named specialist is committed; obtain qualified review before consequential rule or test-oracle signoff.

**Evaluation design (P):** per-field extraction accuracy and traceable source, discrepancy precision/recall with material misses and false alarms, missing/uncertain handling, review effort and elapsed time, search relevance if in scope, tenant authorization and prompt-injection tests, human acceptance, data deletion, reliability, and end-to-end cost per case including retries and human work. Define datasets, denominators, independent ground truth, reviewer, partitions, reporting by document quality/language and confidence intervals where appropriate. Numeric targets, capacity, user counts and budget are OPEN; decide stop/hold thresholds with business owners before pilot. No claims of established accuracy.

## 9. Decisions and dependencies for rapid next review
| ID | Question | Impact / proposed accountable role | Status |
|---|---|---|---|
| F01 | Which sample documents are permitted in development, demos and pilot; may any be sent to an external processor? | Privacy, evaluations; founders/data owner | OPEN |
| F02 | Which functions, users and data comprise the small first-delivery search slice, and is it included in the controlled pilot? | Resolves prior two-component direction versus BP-03-02; founders | OPEN |
| F03 | Invoice/packing-list first fields, supported formats/languages and comparison cases? | Interfaces and evaluation; product + domain reviewer | OPEN |
| F04 | Who reviews, can assign/follow up, and what can be shared with whom? | Authority and user experience; pilot company + founders | OPEN |
| F05 | Available sample corpus size, rights, reference answers, and independent domain review? | Feasibility; AI + testing | OPEN |
| F06 | Can any paid external API/billing card be used, or is zero cash/no card mandatory? What compute is available? | Evaluate alternatives; founders + AI | OPEN. Free-first preference is not proof of no cost. |
| F07 | Existing frontend/backend actual features and integration constraints? | Integration; backend/full-stack team | OPEN |
| F08 | Policy for retention/deletion, tenant separation and sensitive data logging? | Security and pilot readiness | OPEN |
| F09 | Named evaluation owner, thresholds/stop criteria, pilot start and capacity? | Feasibility and pilot gate | OPEN |
| F10 | Two reference guides and latest full diagram sources: available, provenance and applicability? | Source review; founder | OPEN |

## 10. Team responsibilities and next handoff
Proposed working roles: Mohamed Ragab—AI architecture/evaluation; Mohamed Aymen—system/backend interfaces and security coordination; Mostafa Mohamed—web/integration; Aya Nassar—test scenarios, reference answers and reporting. These are team role-based proposals, not commitments or estimates. Founders jointly decide scope; an authorized trade-domain reviewer is not yet committed.

Next: proceed with design drafts using the bounded assumptions and explicit open decisions below. F01–F03, sample inventory and existing-system review inform subsequent design and experiments; they do not block closing this foundation. Document-intelligence and search designs can proceed provisionally while scope is resolved. Compare local versus external providers under BP-07-03; no vendor selected. Adapt the diagrams only after traceability review, and keep future target diagrams explicitly labelled.

## 11. Foundation review gate
Ready to begin the design draft with stated assumptions: updated first-delivery direction recorded; major boundaries and prohibitions recorded; accountable owners and data rights pending; candidate failure handling and evaluation plan outlined; sources and missing guides identified. **This does not authorize live customer data processing, customer pilot release, implementation of unapproved rules, or claim the foundation is formally signed off.** Revisit the open questions as evidence arrives.


## 12. Progress update and notebook review — 2026-11-01
**Historical status at notebook review: PARTIALLY COMPLETED** (superseded by the closure note in section 13). This records a review of the attached `explore_dataset.ipynb` (source attachment, library file `libfile_bdcfa31ea0fc8191a79f5f1dcc9b83fa`). Review covered code and stored outputs, not independent re-execution; referenced external dataset, cached parquet and exported CSVs were not supplied and dataset revision, license, rights and representativeness have not been verified. Dataset ID recorded in notebook: `AyoubChLin/Company-document-dataset-v2`.

### Founder clarifications recorded for architecture
- Only specifically authorized people can request document processing; exact permissions/roles remain open pending role exercise with founder's trade contact, four-person team and backend review. The exercise yields practitioner input, not validated company authorization.
- Initial direction is a simple sequential document workflow using OCR, NLP and appropriate tools, with no dependence on LLMs or complex external APIs initially; exact tools, reliability, cost and implementation open. Intended formats include PDFs, Word and scanned images, with initially limited scan support; exact DOC/DOCX, languages and limits open.
- A trade case and processing of all guide-listed document types are current priorities; cross-document discrepancy comparison is a founder-selected part of the document workflow; detailed rules remain open. Preserve source/evidence and human review as intended requirements; basic coordination and measurement remain priorities; their precise behavior requires definition without silently cutting scope.
- Documentary consistency does not establish physical condition, authenticity, bank acceptance or customs release. Physical inspection support is future/candidate only; no guaranteed result.
- The AI Search image (`libfile_a092a58ea7988191a744f6b1444012a3`) is a user-provided UI proposal showing natural-language sourcing requirements and candidate supplier results. Its mock names, quantities, verification badges and availability are not established real data; first-delivery search is included in a small slice; controlled-pilot inclusion and data provenance remain open.

### Notebook findings (stored notebook outputs; not verified performance)
- 50 cells. Last summary reports 353,580 documents across 13 types and split counts 259,497 / 47,114 / 46,969; metadata-based report, not independently reproduced. First 200 train rows per type sampled for schema, not randomly sampled.
- Cells 13, 24, 25, 32 parse existing `extracted_data` JSON and lightweight metadata, rather than run OCR/extraction from PDFs. Pair candidates use references (`order_id`, `po_reference`, `original_invoice`) and within-split joins; party agreement requires exact company and counterparty strings. Item comparisons sort exact textual `(description, quantity)` pairs; units, commercial context and semantic equivalence are not verified. Empty/missing item lists can compare equal; inspect coverage and missingness. Joins count rows, not necessarily independent transactions without uniqueness tests for every pair.
- Invoice → packing_slip: within-split key matches train 12,635, validation 437, test 399. Party-equal counts 1,117 + 228 + 184 = 1,529 candidate join rows. Party-and-item exact-equal counts 747 + 133 + 118 = 998. Remaining 531 are not proven defects, wrong links or physical mismatches. Packing slip is a proxy; representativeness of international commercial invoice/packing list is not established.
- Cross-split joins report 9,912 invoice–packing key matches and zero exact party-consistent rows; this does not prove absence of leakage: shared source/generator, layouts, templates and logical transactions can cross splits and need group-level audit. Counts may include many-to-many joins. Audit per-pair cardinality and missing keys, party aliases and entity roles.
- Correction to prior conversation: notebook does compare items and dates in specific cases (cells 24–31, 37; GRN/PO and invoice/shipping); it does not establish full invoice/packing-list date or commercial validation. Per-source issuer mismatch and suffix normalization can merge distinct entities (cells 42–45). Same order ID + exact party equality is candidate evidence, not a verified business transaction.
- The summary notes no explicit defect ground-truth labels found and ordinary business records, not full customs/trade documentary coverage. Assertions that all pairs are naturally consistent, fine-tuning sufficiency or cross-split leakage absence are not established. Synthetic altered examples must be labelled, designed with commercial context, isolated from originals across splits, and independently reviewed.

### Next steps / outstanding
1. Request permission and availability of dataset source/version/license, actual PDFs/labels and generated exports; do not upload customer data to external providers without explicit authorization.
2. Review representative source/label pairs, join cardinality, non-empty line-item coverage, parties and unit/date semantics with a domain reviewer. Design independent labeled positive/negative/ambiguous cases; split by source/customer/template/case and report limitations. Test OCR separately on permitted PDF, DOCX and scanned inputs.
3. Await full notebook/data as applicable (notebook review complete; data files and permissions pending), detailed search MVP scope, first-delivery comparison rules, F01–F10 as applicable, domain/role exercise and two referenced guides. No numeric completion percentage, model choice or accuracy asserted.
4. Founder/team review and release authorization remain distinct from closure of this foundation; this update does not approve BA rules, final technical architecture or a live pilot.


## 13. Foundation closure — 2026-11-01
**Status: FOUNDATION COMPLETE as a documented design foundation, with open decisions and experiments deferred.** The founder requested completing this stage now: architecture work may proceed without waiting for OCR benchmarks, dataset reruns, domain role workshops, provider selections or customer validation. Closure is not a claim of measured performance, approval of every draft decision, readiness to process real customer data or completion of the detailed architecture.

### Design directions established from founder conversation
- Maintain a clear boundary between domain rules/authorization, replaceable AI extraction, human review and evidence; model outputs do not grant approvals. Authorized named roles only may request document processing; specific role assignments and UI/backend enforcement design are deferred to the team/relative workshop.
- Initial document pipeline preference: sequential, simple OCR + NLP and suitable tools; no complex LLM/API dependency intended at the outset. Select and test tools later. PDF, Word and scanned images are intended inputs, initially simple scan support; exact formats/languages remain open.
- Maintain trade-case context and source/version references. Documentary consistency is not physical verification, certificate authenticity, bank acceptance or customs approval.
- Historical BP-03-02 pilot focus was trade-case workspace and scoped invoice/packing-list processing; the founder has since expanded the first-delivery target to all guide-listed types; comparison and exception follow-up are first-delivery priorities; exact behavior requires clarification. Intelligent Search Engine remains an MVP direction and the sourcing image is a proposed user experience; a small search slice is included in first delivery; exact features, controlled-pilot scope and supplier-data source remain open. Full marketplace/large-scale matching are outside the first controlled pilot per BP-03-02; this does not exclude all search.
- Five reviewed diagrams and the notebook are inputs, not evidence that the system or model is implemented or validated. The search UI is a mockup; sample supplier claims are not verified data.

### Explicit carry-forward, not foundation blockers
- **Detailed design:** F02 precise small search slice, F03 detailed document operations, formats and comparison rules, F04 role mapping, current backend interfaces and evidence contract. Document assumptions and resolve with founder/team as relevant; do not represent unresolved choices as approved.
- **Experiments:** dataset rights and sample evaluation, group-level split/leakage checks, OCR and NLP quality, source references, accuracy, false positives/negatives, latency/cost, provider choice and numeric thresholds. Notebook counts are unverified saved outputs; no validation result is implied.
- **Before any actual pilot or customer-data processing:** authorized data rights, privacy/security, appropriate evaluation and explicit release decision. These are downstream release concerns, not conditions for recording the foundation as complete.
- **References pending:** the two trade/TradingDocs guidance files, existing-system detail and remaining diagrams. Add them through controlled review when available.

### Handoff
Proceed to AI architecture detailed draft for Document Intelligence and Intelligent Search as separately scoped workstreams, explicitly marking MVP/target/open choices and keeping business rules independent from AI adapters. Draft user-visible failure and human-review paths and proposed contracts; do not create an implementation plan or assert that experiments passed at this stage. Founder review of this foundation is welcome and does not prevent preparing the next-stage draft.
