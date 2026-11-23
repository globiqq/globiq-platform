# Globiq — MVP vs Target Boundaries v0.1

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


Date: 2026-11-01 | Status: Stage 2 previously reviewed by founder; revised scope decision recorded 2026-11-01, with operation details open. Feasibility and release readiness unverified.

## 1. Sources and status
- AI Architecture Foundation v0.1, current Library item libfile_120b13b1cc088191a112a3738e4d1a1d: foundation complete as documented; open scope, evidence, roles and experiments remain.
- Founder answers in this conversation, 2026-11-01: document and limited search MVP capabilities, document types, formats, English, proposed fields, correction, replacement, sourcing search and non-goals below. User intends four priorities by end of month; delivery date interpreted as a target only; 30 Nov 2026 remains unconfirmed.
- Uploaded `دليل مستندات التجارة الدولية وهندسة المنصة الذكية.pdf`, libfile_284d85b21ef48191897bc936013e0643, 2 pages: p1 commercial invoice, purchase order, packing list and extracted attributes; p2 agent/automation proposals. It is a broad aspirational reference, not authoritative proof of legal/commercial practice, tested capability or release commitment. Source examples of automatic customs, bank, payment, L/C and messaging are NOT approved for initial scope. Use no claims of guarantee.
- User-provided sourcing UI `Globiq AI sourcing for Egyptian oranges-3.png`, libfile_a092a58ea7988191a744f6b1444012a3: visual proposal, illustrative suppliers, quantities and badges; no live data verified.
- `explore_dataset.ipynb`, libfile_bdcfa31ea0fc8191a79f5f1dcc9b83fa: prior static review only, saved outputs not rerun, pretrained labels do not establish OCR accuracy; invoice–packing slip pairs are tentative links, not verified independent trade cases. Dataset rights, splits and real trade representativeness open.

## 2. Objective and boundaries
Deliver an MVP prioritizing a complete document-processing workflow and a small product/supplier search slice. Founder wants all four priorities: product/supplier search, document extraction, simple comparison, and discrepancy follow-up/notifications. These are intended goals for first delivery, subject to execution constraints, not a measured commitment or completed work. No item is demoted or removed without the founder deciding. MVP vs independently consented pilot are separate milestones: public demo uses synthetic results, while controlled pilot may use consenting organizations' real documents under confirmed rights and data protection. No pilot consent, implementation, performance or schedule verified.

## 3. Document intelligence — first delivery
- Scope: all document types explicitly listed in the uploaded guide, including invoice and packing list, as the founder-directed first-delivery target; see the 2 November decision above. English first. PDF, Word, scanned images intended, with simple scan support; DOC/DOCX exact support, page limits, image quality and mixed PDF handling OPEN to design/testing.
- Only authorized persons may invoke processing and review; role names and detailed access decisions to be designed after exercise with founder's trade-experienced relative, team and backend, without assuming all company employees have access.
- Case workspace groups related versions; linking by reference alone is insufficient. Review candidate relationships against available context; ambiguities go to authorized review. Linking does not prove shipment reality.
- Founder now prioritizes complete document processing instead of the prior approximately half-operations direction. The end-to-end workflow is described below; the exact operations meant by complete require founder review of the operations file. No coverage percentage is asserted.
- Multi-stage sequential processing: permitted intake, text extraction / OCR as needed, simple NLP/rules/other tools, normalization and source-linked extracted values, scope-aware comparison, present review results; exact implementation and sequencing remain subject to founder decisions. No initial requirement for LLM, paid API, independent multi-agent platform or specific stack. Preserve interfaces for future change.
- Human review direction: clearly mark uncertain/unreadable fields, allow authorized inline corrections and record manual provenance, allow new replacement document version within same case. Re-evaluation after edits is desired; exact rules for triggering/rerunning comparisons and the first-delivery scope require design; invalidate/flag stale results rather than present them as current. Preserve version history subject to retention policy.
- Show missing values / possible discrepancies and context; findings are provisional, unsupported comparisons not conclusive. Users do not receive bank, customs, fraud, physical shipment or regulatory compliance guarantees.

## 4. Twelve candidate fields and comparability
Founder identified these as initial shared target fields; guide-listed document-specific fields also require design, not proof of presence or equal semantics on both document types. '90% coverage' and 'high accuracy guaranteed' are unvalidated claims; no dataset or performance benchmark establishes them. Dataset may lack fields: do not invent values, represent missing/unknown/not applicable distinctly. All twelve fields are founder-selected targets for the initial version. Actual source documents and dataset may omit fields; mark unavailable rather than invent values. No field is removed from the target without the founder deciding; exact extraction and comparison behavior and expert review remain open.

| # | Field | Extraction and comparison boundary |
|---|---|---|
| 1 | Supplier | Candidate party name/identifier; same legal entity/role needs context and reviewer. |
| 2 | Buyer | Candidate party; consignee or notify party is not automatically buyer. |
| 3 | Invoice number | Extract invoice identifier; compare only if packing list actually references the same invoice. |
| 4 | PO number | Capture reference when present; no independent PO verification without permitted PO document. |
| 5 | Total value | Extract where present; not generally assume packing list contains commercial total; preserve currency and amount semantics. |
| 6 | Currency | Extract where stated; compare only comparable monetary fields. |
| 7 | Incoterms | Capture if present including named place/version if shown; no automatic compliance verdict. |
| 8 | Item description | Candidate line-level association; ambiguous text association requires human review. |
| 9 | Quantity | Compare like items and shipment scope; partial delivery and split lines considered. |
| 10 | Unit of measure | Preserve original and normalized units; convert only with known reliable conversion factor and context. |
| 11 | Net weight | Capture value/unit/scope; compare only same basis, version and goods. |
| 12 | Gross weight | Capture value/unit/scope; compare only same basis and packaging scope. |

Use matched / potential discrepancy / insufficient or ambiguous / not applicable outcomes as conceptual proposals, not finalized state machine. Save actual evidence reference and locator only when available; no guarantee bounding boxes for every Word/PDF/image. Whether company and product lists exist in the dataset must be checked. Amounts not specified in a packing list are missing/not applicable, not automatic discrepancies.

## 5. Search — first delivery and target
Founder chooses products and suppliers; natural-language sourcing image represents desired experience. First demo displays suitable-looking candidate results using synthetic sample records. Explain that records are fictional/demo; no verified supplier, price, availability, certificate, delivery or ranking performance claim. Supplier profiles, offers, comparison, budget/certificate controls are not confirmed first-delivery commitments; compare offers is optional if time allows. Founder says 'results only', so full query understanding and result rationale seen in the image are proposed and not assumed implemented. Scope for filters, extraction of query attributes, source attribution, empty/error state and ranking logic remains OPEN for detailed design. No real-world supplier access implied.

Future target: validated rights-respecting supplier/product data, richer matching, user explanation, supplier profile, comparisons, availability and certificate checks with sources/timestamps, buyer/seller workflow and authorized communications as separate future decisions; no commitments to automatic verification or guaranteed outcomes.

## 6. Scope/status matrix
| Capability | First delivery | Target product / defer |
|---|---|---|
| Case workspace + intake | Founder priority for all guide-listed document types | Broader organization workflows |
| English extraction + simple OCR/NLP | Founder direction, PDF/Word/scan intended, detail/test open | Improved languages, poor scans, alternative model adapters |
| Inline correction + new document version + uncertain marking | Founder-desired review experience; feasibility not measured | Richer workflow, deeper versions and assistance |
| Cross-document comparison | Founder desires among four priorities; specific rules/mandatory threshold and timing OPEN | Broader deeper matching and expert-reviewed checks |
| Exception follow-up/notifications | Founder-selected target among the four; exact workflow, minimum and feasibility OPEN | Advanced workflow, external communication with authorization |
| Product/supplier search | Simple demo results, synthetic records | Broader verified sourcing subject to rights and testing |
| Offer comparison | Optional if time allows, unconfirmed | Enhanced comparison, permitted offer sources |
| Chatbot / full agent orchestration / SentinelX | Deferred as full standalone components; minimum authorization, isolation, audit and safe workflow remain necessary | Capability and implementation subject to later design |
| PO, PI, B/L, AWB, Certificate of Origin, L/C, collection and other guide-listed certificates and declarations | Included as document-processing targets by founder; fields, comparisons and rules for each require design and testing | Expanded coverage and integrations per founder decisions; sensitive L/C rules require qualified review |
| Customs submission, tracking, automatic trade/financial decisions | Not approved for initial delivery | Requires separate business, rights and technical decision |

## 7. Quality, safety and handoffs
- Distinguish document claim vs physical facts, and supplier claims vs verification. Unknown/error/low certainty must not become a confident claim. Review with provenance and version.
- Actual access rules, retention/deletion, audit semantics and notification recipients require later decisions; minimum safeguards cannot be omitted for real-user use. A demo is not permission to process client data.
- ML/data measures (field accuracy against independently reviewed labels, false alarms and missed differences, latency and processing costs) and search relevance and user feedback are evaluation-phase tasks; no numerical goals or "90% of discrepancies" asserted. Sample data may omit selected fields; missingness is part of the test.
- Founder wants usability, document review usefulness and search relevance all included in feedback. Team roles per foundation; decision ownership and practical time availability unconfirmed.

## 8. Outstanding decisions and milestones
B01 Confirm exact delivery date and capacity; founder's four priorities are desired, no confirmed schedule or scope reduction.
B02 Specify first-delivery comparison behavior for the founder-selected fields; any prioritization or scope reduction is the founder’s decision. Offer comparison is optional if time permits, as the founder stated.
B03 Founder selected English first, PDF, Word and scanned images with basic scan support; define exact file extensions and operational limits in detailed design.
B04 Specify editable fields and correction/version/reprocess behavior; preserve originals and mark outputs stale as needed.
B05 Specify exactly search inputs and ranking/reason features; results only is committed direction, not all pictured controls.
B06 Define role/authority through relative + team exercise; validate actual client permissions separately before pilot.
B07 Agree treatment of real customer documents, vendors, retention and consent before any real-data pilot; public demo uses synthetic results.
B08 Review commercial rule semantics and use independent domain expert for adjudication; estimates/tests occur in evaluation phase.
B09 Review second TradingDocs-inspired reference when provided; current guide is an illustrative reference only.

Stage 2 was reviewed by the founder; the new priority is recorded here, and exact operations and the small search slice carry into design without blocking discussion. Stage 3 creates architecture draft; stage 4 feasibility/evaluation; stage 5 architecture baseline; stage 6 implementation plan. The revised detailed scope is not yet fully specified; founder approval of this change does not imply feasibility or release approval.


## 9. Founder decision authority and correction — 2026-11-01
The founder determines MVP inclusion, priorities, additions and deferrals. Assistant guidance, risk assessments and feasibility concerns are proposals, not product decisions. If time or implementation evidence threatens any of the founder's four targets or twelve selected fields, identify the trade-offs and ask the founder rather than silently cutting scope. Compare-offers functionality is conditional if time permits, explicitly per the founder. Where documents do not contain a field, represent missing/not applicable without treating it as an automatic discrepancy; this does not remove the field from scope. This clarification does not amend previously recorded conditional baseline approvals; detailed implications of the new decision remain to be specified with the founder.
