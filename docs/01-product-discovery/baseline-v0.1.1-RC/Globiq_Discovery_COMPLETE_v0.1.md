# Globiq — Product Discovery Documentation v0.1

**Desk Discovery Baseline · 21 October 2026 · Conditional Handoff approved · Field Validation pending**

> **Document control:** This dossier records research and decisions, not a market-validated MVP or production architecture.

## Contents

1. 01 — Executive Discovery Synthesis & Decision Basis (`01_DISCOVERY_SYNTHESIS.md`)
2. 02 — Customer Segmentation, Stakeholders & Reference Journeys (`02_CUSTOMERS_JOURNEYS.md`)
3. 03 — Evidence Ledger & Integrity Notes (`03_EVIDENCE_LEDGER.md`)
4. 04 — Opportunities, Competitors, Value & Market Economics (`04_OPPORTUNITIES_MARKET.md`)
5. 05 — Discovery Decision & Inquiry Log (DQ-001…DQ-012) (`05_DECISION_LOG.md`)
6. 06 — Assumption Register (H-01 … H-74) (`06_ASSUMPTION_REGISTER.md`)
7. 07 — Consolidated Risk Register (R-01 … R-29) (`07_RISK_REGISTER.md`)
8. 08 — Data, AI & Operational Feasibility (Assessment Only) (`08_FEASIBILITY_DATA_AI.md`)
9. 09 — Validation Backlog, Interviews & Experiments (`09_VALIDATION_BACKLOG.md`)
10. 10 — Conditional Handoff to Business Analysis / Design (`10_CONDITIONAL_HANDOFF.md`)
11. 11 — Source Registry, Glossary & Change Log (`11_SOURCES_GLOSSARY.md`)

---

# 01 — Executive Discovery Synthesis & Decision Basis

## 1.1 الملخص التنفيذي

**Globiq** تصور لمنصة عالمية معتمدة على الذكاء الاصطناعي لتسهيل **فهم التجارة الدولية، واكتشاف الشركاء والعروض، وتنسيق عمليات التجارة الموثقة، ومعالجة الاستثناءات مع إشراف الإنسان**. يستهدف التصور المستوردين والمصدرين والشركات ذات سلاسل توريد دولية، ويبحث أيضًا أدوار شركات الشحن والتخليص والخبراء ومقدمي الفحص. الرؤية قابلة للتوسع دوليًا، بينما بلد الإطلاق الأول، ونوع الصناعة، والنطاق التجاري الأول ليست مقررة.

### توصية DR-001 المعتمدة في DQ-012

**Proceed to Business Analysis under Controlled Assumptions** عبر رحلتين مرجعيتين: RJ-01 (علاقة تجارية جديدة) وRJ-02 (تشغيل علاقة قائمة). يتم التوثيق الآن دون انتظار المقابلات؛ وتظل Field Validation وWillingness to Pay وTechnical Feasibility Results وMVP Scope **مفتوحة**. يمكن إعداد System Design وDiagrams على مستوى *Proposed/Conditional*، ولا يجوز تقديمها كقرارات إنتاجية مُختبرة.

## 1.2 سياق المشكلة

تتوزع معاملات التجارة الدولية عبر أطراف وأنظمة ورسائل ومستندات مختلفة؛ تتأثر القرارات بثقة المورد، واختلاف عروض الأسعار، والمسؤوليات، والمواعيد، ونسخ المستندات وحالة الإرسال والقبول، وبالأدلة المادية عند الاستلام. تشمل الممارسات البديلة وسطاء وخبراء ومستندات إلكترونية/ورقية وأنظمة ERP/TMS وبوابات رسمية ومنصات تجارة وشحن وأدوات تواصل. وجود تحديات عامة معروف في المصادر الدولية، لكن **شدة كل مشكلة لدى عميل Globiq وسعر الحل المناسب لم تُثبت**.

### أربعة Problem Clusters

- **P-01 — Partner discovery & trust:** العثور على أطراف مناسبة والتحقق من الادعاءات ومواكبة صلاحية البيانات.
- **P-02 — Commercial decision complexity:** مقارنة عرض الشراء والشحن والتكاليف والنطاق والمسؤوليات بدون تضليل.
- **P-03 — Document & shipment assurance:** فحص اكتمال المستندات وتعارضها وأصالتها ونطاقها، وربطها بالأدلة المادية عند الحاجة.
- **P-04 — Multi-party coordination:** معرفة المهمة والمسؤول والحالة والمستند المطلوب والاستثناء التالي عبر أطراف متعددة.

هذه مجموعات مشكلات مترابطة لكنها **ليست Features منفذة ولا مستويات استخدام مثبتة**.

## 1.3 Product Vision Boundaries (approved as founder intent)

- **A = Trade Intelligence & Coordination**: مساعدة ومعلومات وتنسيق ومقارنة وتنبيهات ضمن التفويض؛ المنصة ليست طرفًا تلقائيًا في البيع أو البنك أو التخليص أو الفحص ولا تضمن جودة الشحنة.
- **B/C** (Managed Services / transactional/financial guarantees) ليست ضمن المسؤوليات الحالية، وتظل اتجاهات مستقبلية غير ملتزم بها.
- الدراسة **International-First, geography neutral**؛ لا تعني إمكانية إطلاق قانوني عالمي أو تشغيل متكامل في جميع الدول.
- القيمة قد تكون **independent** لشركة واحدة، وقد تتعزز **collaboratively** بمشاركة الأطراف الأخرى؛ الدرجتان فرضيتا قيمة غير مثبتتين اقتصاديًا.
- دراسة علاقة جديدة **RJ-01** وعلاقة تجارية قائمة **RJ-02**؛ لا يلزم اكتشاف مورد عبر المنصة قبل استخدام وظائف تخص عمليات قائمة.
- **Stage-based documented trade:** البحث/التعارف/RFQ لا يستلزم وجود مستندات شحنة، وفي مراحل الاتفاق والتنفيذ ندرس الإثباتات المناسبة وفق طبيعة الإجراء والولاية والاتفاق.
- **Risk-based inspection:** تقرير فحص مستقل قد يكون مطلوبًا قانونيًا/تعاقديًا/باتفاق مناسب للمخاطر، وليس فرضًا عامًا لكل شحنة. يمكن للمستورد/المصدر تقديم تقرير من جهة فحص بدون اشتراط عضويتها؛ لكن **Upload ≠ Authenticity Verification**.
- **Pre-shipment / Post-arrival confirmation**: تُدرس حسب السياق، ولا ينطبق الفحصان على جميع الحالات بالضرورة.
- **Check Passed** يعني عدم اكتشاف تعارض ضمن الفحوص والحقول المقروءة؛ **لا يثبت** حالة البضاعة أو أصالة المصدر أو القبول الجمركي أو السلامة القانونية الشاملة.
- المساعد قد ينبه المستخدم عند **Passed / Discrepancy / Unable to Verify** ويطلب التأكيد المناسب؛ **هذه سلوكيات مستهدفة للبحث والتحليل** لا نتائج وظائف مكتملة.
- human authorization and least-privilege agent actions: لا اعتماد ذاتي لتغييرات تجارية أو تجاوز للصلاحيات. مشروع الأمن SentinelX ورد كتصور، وليس تكاملًا معتمدًا.

## 1.4 Research state and evidence ceiling

الدراسة تتضمن: قصة افتراضية، Proposal تاريخيًا سبق القرارات الأخيرة، تقريرًا أوليًا عن مشاكل الشحن في مصر، جولتين محدودتين من أبحاث Facebook، 6 صور Community Posts لاحقة، رواية شفوية من قريب يعمل بشركة عطور مستوردة في الكويت، مصادر عامة ومواقع منافسين، ومراجعة مصادر بيانات. لا توجد مقابلات كمية/ميدانية ممثلة، أو قياس كافٍ للتكرار والخسائر، أو Pilot مدفوع، أو تجربة نماذج بقياسات فعلية، أو تحقق مباشر من أسعار حية لمورّدين/شحن شاملين. **لا TAM/SAM/SOM مالي معتمد ولا PMF مثبت.**

### Evidence hierarchy

1. قرارات المؤسس لا تُعامل كأدلة سوق.
2. المصادر الحكومية والمعيارية تصلح لإثبات الإجراءات/المعايير ضمن الولاية والإصدار المحددين فقط.
3. أقوال مورد خدمة عن فائدته لا تعادل benchmark محايدًا.
4. Community posts أمثلة محددة؛ الإعلان الوظيفي يُعرف الوظيفة ولا يُثبت مشكلة شائعة.
5. Demo/Synthetic narrative لا يثبت وقوع حادثة فعلية.

## 1.5 Two research tracks and opportunity decision

**Track A — Trade Discovery & Trust**: Supplier/buyer discovery، التحقق المقيّد بالأدلة، طلبات عروض وتكاليف. أخطر قيد: بيانات الموردين الحية وملاءمة الترشيحات وحجم التبادل.  
**Track B — Trade Execution & Assurance**: مستندات وحالات ومتابعة وتأكيدات وفحص/استلام واستثناءات. شواهد أكثر تحديدًا نسبيًا؛ أخطر قيد: زيادة الفعالية مقارنة بالبدائل وتكلفة المراجعة والسلوك البشري.

كلاهما يدخل BA كـ**reference analysis tracks**، لا كحزمة MVP نهائية. ترجيح Track B في مستوى تفصيل BA بناءً على الأدلة التشغيلية المتاحة **لا يعني إلغاء Track A**. أي دراسة سوق لاحقة قد تعيد ترتيب الأولويات.

## 1.6 Non-goals / non-claims

لا ندّعي: إن AI يضمن عدم الأخطاء؛ إن التقرير المرفوع أصيل تلقائيًا؛ إن المورد Verified لمجرد تطابق اسمه مع قائمة؛ إن المنصة تتولى التخليص أو تمنح ضمان دفع؛ إن الأسعار حية دون مصدر وزمن صالح؛ إن جميع الدول متشابهة؛ إن 74 فرضية تحقق منها؛ إن 29 خطرًا عولجت؛ إن نماذج تسعير المقترح القديم اعتمدت؛ أو إن الرسم التصميمي يثبت سلامة التحقق.

## 1.7 Handoff conditions and decision gates

**Gate 1 BA:** مشروط لكنه مفتوح الآن لإعداد Business Processes/Rules/Use Cases اعتمادًا على حدود معلنة.  
**Gate 2 Design:** يجوز رسم Proposed Architecture/Activity/Sequence/State مع تمييز الغموض.  
**Gate 3 MVP selection:** غير معتمد؛ يحتاج opportunity trade-offs وfeasibility evidence وقيود الميزانية/التسليم.  
**Gate 4 Real Data & Operations:** يتطلب حقوق بيانات، حماية، موافقات ومراجعة مخاطر قبل اختبار إنتاجي.  
**Gate 5 Demand / WTP:** Field validation مؤجل ويُتابع كبند مستقل.

## 1.8 What would reverse this recommendation?

- مقابلات تثبت أن المشكلة الأساسية ضعيفة أو أن البدائل تلبيها بتكلفة أقل بكثير.
- عدم إمكانية الوصول بشكل مشروع إلى البيانات الجوهرية بسعر معقول.
- فشل مستمر لاختبارات الدقة/الإنذارات أو بروز مخاطر أمان لا يمكن معالجتها عمليًا.
- انخفاض الاستخدام بحيث تصبح تكلفة التغيير والتدريب أعلى من المنفعة.
- تعقيدات قانونية أو تعاقدية تجعل افتراضات المسؤولية أو تقاسم البيانات غير قابلة للتطبيق في شريحة/ولاية مختارة.

**Decision owner:** صاحب المشروع DQ-012. **Review trigger:** نتائج مقابلات/بيانات جديدة، اختبار Feasibility، تغيّر لوائح أو تراخيص، أو اعتماد MVP نطاقه محدد.

---

# 02 — Customer Segmentation, Stakeholders & Reference Journeys

## 2.1 Research segmentation (not a selected target market)

| Segment | Job-to-be-Done | User role candidate | Economic buyer candidate | Evidence and gap |
|---|---|---|---|---|
| S-01 — Importers seeking new suppliers | البحث والتحقق والمقارنة واختيار جهة توريد | Procurement / sourcing | مدير المشتريات أو المالك | E-11/E-13، مع غياب قرارات شراء رقمية |
| S-02 — Active importers / regular shipments | متابعة المستندات والشحنات والإجراءات والاستثناءات | Import / Operations officer | مدير العمليات/الاستيراد | E-04/E-10، بدون تكرار أو تكلفة مقاسة |
| S-03 — Complex existing supply chains | متابعة PO والتصنيع والتوريد والنسخ والكمية والاستلام | Procurement / supply chain | مدير سلسلة الإمداد | INT-01 (رواية كويت/صين/إيطاليا)، غير قابلة للتعميم |
| S-04 — Exporters seeking buyers | فرص بيع وعروض وتنفيذ الالتزامات | Export sales / export ops | مدير التصدير / الشركة | قصة مرجعية وأبحاث عامة؛ حالات مباشرة أقل |
| S-05 — Freight/customs service providers | استلام الطلبات والتنسيق والمستندات والتخليص | Operations / broker | مدير العمليات / مالك المكتب | E-09/E-12 إعلانات مهنة وE-14 طلب خدمة، لا إثبات WTP |

### Relevant ecosystem roles ≠ mandatory platform users

Suppliers/manufacturers؛ carriers and road transport؛ freight forwarders؛ customs brokers؛ inspection bodies (SGS/QIMA examples)؛ buyers/importers؛ banks/finance؛ insurers؛ customs authorities/official single-window systems؛ executive approvers. وجود الدور في workflow لا يعني توفير حساب أو API أو إسناد مسؤولية قانونية له.

### Economic buyer vs user vs affected stakeholder

على BA الفصل بين صاحب الاستخدام والمتضرر المالي ومن يوافق على التمويل. في الشركات الصغيرة قد تتجمع الأدوار؛ في الشركات الكبيرة قد يملك Procurement قرار اختيار الأداة بينما Legal/IT/Finance/Security يملكون حق اعتراض. لا نفترض عملية Procurement موحدة عالميًا.

## 2.2 Customer Job clusters and desired outcomes

| Job | Desired result (not feature) | Key uncertainty | Baseline to capture |
|---|---|---|---|
| Find new counterparties | خيارات مؤهلة للطلب في الوقت المناسب | صدق القوائم وحداثة المعلومات | أيام البحث؛ qualified leads؛ نوع البدائل |
| Compare trade offers | مقارنة متكافئة للتكلفة والمواصفات والمخاطر | ما الذي يمكن تأكيده في landed cost | النطاق والرسوم والتقديرات |
| Prepare/reconcile docs | معلومات متسقة وحدود أخطاء معروفة | دقة ومدة المراجعة | زمن مراجعة الحزمة وأنواع إعادة العمل |
| Coordinate obligations | وضوح المسؤول عن إجراء أو موافقة أو مستند | استعداد الأطراف للمشاركة | زمن انتظار الردود وعدد handoffs |
| Confirm physical goods | أدلة صادقة مرتبطة بنقطة فحص معينة | الأصالة، كلفة الفحص ودرجة التغطية | فروق الكميات/التلف ووقت الكشف |
| Manage exceptions | تقليل الغموض وتأخير معالجة الاستثناء | الفرق بين الإخطار والحل الفعلي | مدة الإغلاق ومن يحسم النزاع |

## 2.3 RJ-01 — New Trade Relationship (reference, hypothetical)

**Trigger:** importer/firm defines trade need; may enter supplier discovery from several channels. **Narrative origin:** Globiq-Story Adam/Yousef 20 tons of Egyptian oranges to Rotterdam; these actors/amounts are fictional.

1. **Define need:** سلعة ووحدة ومواصفات وكمية وموعد وشروط تسليم وموقع/وجهة؛ إذا نقصت معلومة، تظهر غير مكتملة ولا تُخترع.
2. **Discover:** البحث في مصادر/ملفات موردين متاحة بتصريح مناسب. مصدر كل claim وتاريخه وصلاحيته معلوم.
3. **Assess:** التمييز بين Registered / Identity checked / certification reviewed / live capacity confirmed؛ لا يوجد verified blanket badge.
4. **RFQ & reply:** قبل نشوء shipment documents يمكن إرسال طلب واستلام عرض؛ الردود موثقة بمرجع وتاريخ وحدود السعر والكمية والـIncoterm.
5. **Compare:** السعر، الكمية، MOQ، lead time، certificates، الشحن والرسوم مع تمييز known/estimated/missing، دون حكم محسوم بديلًا عن المشتري.
6. **Negotiate & human select:** الاتفاق خارج أو داخل قنوات مدعومة حسب النطاق المقرر؛ المسؤولية التجارية بين المتعاقدين.
7. **Optional handoff:** إذا بدأت معاملة تنفيذ، ترتبط بـRJ-02؛ لا يعني اكتشاف المورد اكتمال صفقة.

**Main exceptions:** معلومات مخزون قديمة؛ مورد غير نشط؛ عدم وجود Quotes؛ عروض بعملات/وحدات/Incoterms غير متكافئة؛ خدمة غير مغطاة؛ ملكية بيانات غير واضحة؛ تصنيف ثقة غير مؤكد؛ مزود مدفوع يؤثر على ترتيب نتائج؛ إلغاء RFQ؛ تعديلات بعد الاتفاق.

**Candidate success signals:** qualified options evaluated per request، lead qualification، time-to-comparable-quote، نسبة الطلبات التي ينتج عنها تقييم مفيد، user-perceived decision confidence؛ لا Targets رقمية معتمدة.

## 2.4 RJ-02 — Existing Trade Execution (reference, partially reported / partly hypothetical)

**Trigger:** شركة لديها علاقة/أمر شراء/اتفاق قائم قبل Globiq. **Origins:** INT-01 Kuwait perfume supply chain؛ community incidents؛ Globiq story. لا يلزم RJ-01.

1. **Register authorized deal context:** يحدد الطرف صاحب البيانات الأرقام المرجعية والجهات والمراحل وما لديه تفويض بمشاركته؛ لا يبدأ من فراغ ولا يفرض ERP integration.
2. **Stage-specific evidence:** PO/proforma/invoice/packing list/shipping or inspection evidence as applicable؛ تختلف حسب المنتج/الدولة/العقد/المرحلة، مع version/source ownership.
3. **Review and reconcile:** completeness، field extraction، semantic consistency، approved changes، duplicate/missing versions؛ failed extraction ≠ Passed.
4. **Status and notification:** Passed / discrepancy / inconclusive => بيان واضح للنتيجة والنطاق؛ إخطار الشخص المخول بدون كشف بيانات غير مصرح بها، وطلب مراجعة/تأكيد بحسب الحالة.
5. **Physical verification when needed:** قبل الشحن أو عند الوصول بحسب DQ-008/DQ-010؛ رفع تقرير مستقل عند الالتزام النظامي/العقدي/الاتفاق على المخاطر، وإلا بدائل إثبات متناسبة؛ امتلاك نسخة لا يثبت صحة إصدارها.
6. **Shipment & handoff context:** أي أحداث/مواعيد مستلمة من مصدر موثوق تُعرض كـreported/confirmed حسب المصدر؛ لا نعد بتتبع حي دون تكامل.
7. **Exception resolution:** owner، status، due date إن وجد، approved change، pending response، rejection/escalation، preserved audit trail.
8. **Receipt and reconciliation:** physical quantity/condition عند الاستلام وربط اختلافات المستند/الطلب/الفحص، دون إصدار حكم تلقائي بشأن المسؤولية أو التعويض.

**Main exceptions:** مورد لم يرد؛ تقرير فحص مزور؛ صور لا تربط بشحنة؛ تلف بعد PSI؛ شهادة منتهية؛ Invoice قديمة؛ partial shipment؛ اختلاف gross/net؛ صلاحيات سحبَت؛ اتصال انقطع بعد إرسال رسالة؛ أرفق مستند لعملية خاطئة؛ shipment split/merge؛ مرفق فارغ؛ نتيجة customs portal غير متاحة؛ قرار disputed؛ مستند إلكتروني يحتاج حكمًا قانونيًا عن authoritative original.

**Candidate success signals:** actual review time، material error recall & precision، false alerts، turnaround of exception، confirmed evidence quality، reduction in repeated follow-ups، total user effort including requests/reminders. No verified improvements claimed.

## 2.5 Boundary conditions for diagrams

- RJ-01 وRJ-02 عمليتان مستقلتان تربطهما handoff اختياري.
- **Document status** و**Physical verification status** و**Shipment event status** و**External submission status** و**Commercial approval status** حالات مستقلة، وليست Boolean واحدًا.
- الجهة التي ترسل تقريرًا قد لا تكون هي مُصدِره ولا الجهة التي فحصت؛ يجب تمييزها.
- نتيجة AI لا تنشئ مستندًا رسميًا ولا شهادة فحص ولا إفراجًا جمركيًا.
- التوقيع والموافقة والتفويض وحق الاطلاع أحداث مختلفة؛ موافقة مستخدم غير مخول لا تكفي.
- الأنشطة المتوازية والـrollback/timeout والإلغاء والنسخ تحتاج تغطية في BA وState/Activity diagrams، وليس مجرد happy path.

---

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

---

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

---

# 05 — Discovery Decision & Inquiry Log (DQ-001…DQ-012)

**Important:** IDs DQ-001…DQ-003 were *inquiries/evidence context*, not all final decisions. Never display all 12 as validated business outcomes.

| ID | Matter | Outcome / current record | Status | Revisit when |
|---|---|---|---|---|
| DQ-001 | Relayed Kuwait perfume-importer interview | Informal testimony about China→Italy→Kuwait workflow, docs, actual shortages/damage, interest in integrated approach & messaging; docs-only payment doubt | Research note, reported | Authorized broader interviews |
| DQ-002 | Real incidents vs theoretical example | Some physical quantity/condition incidents reported; no contract records/frequency/amounts | Partially answered | Sanctioned data / independently confirmed chronology |
| DQ-003 | Access to interview participants | Direct personal source is relative; other companies/brokers future | Access constraint | Recruiting field interviews |
| DQ-004 | Research geography | International-first, geography-neutral Discovery | Approved founder research direction | Supported market/lane launch decision |
| DQ-005 | Commercial responsibility model | Trade Intelligence & Coordination (A); not automatically managed services/financial guarantor; B/C future hypotheses | Approved product boundary | Explicit legal/business model reassessment |
| DQ-006 | New vs existing relationships | Study both; no MVP scope adopted | Approved research coverage | Validated demand or strategic scope decision |
| DQ-007 | Independent plus network value | Study standalone value and incremental collaborative value | Approved research direction | Tests show one pathway impractical |
| DQ-008 | Physical verification | Study pre-shipment and post-arrival human confirmation according to transaction | Approved research direction | Role/contract/country risk evidence |
| DQ-009 | Stage-specific docs | Search/RFQ may start without shipment documents; require suitable stage evidence at deal/fulfilment | Approved principle | Per-lane document rule analysis |
| DQ-010 | Independent inspection evidence | Require independent report when law/contract/agreement based on risk calls for it; otherwise appropriate evidence; client-upload preferred research variant, not approved technical integration | Approved principle / candidate solution | Validity, licensed sharing, cost, expert guidance |
| DQ-011 | Progressive docs | Complete desk discovery and provisional docs; later field findings trigger revisions; conditional BA/design allowed | Approved delivery method | New material evidence or changed deadline |
| DQ-012 | Conditional handoff | Approve provisional Discovery Documentation v0.1 and RJ-01/RJ-02 for BA reference; NO final MVP | Approved gate | New evidence, prototype or first MVP approval |

## 5.1 Historical proposals superseded

- `Globiq_proposal.pdf` has historical internal title and Egypt-agriculture-first suggestions/prices/technical stack. Treat as **source-generated proposal and hypotheses**, superseded by DQ-004 and DQ-012 wherever inconsistent.
- `Globiq_Discovery_Round2.pdf` proposed a document-checking MVP. This suggestion is **not** an approved decision; DQ-012 expressly does **not** approve final MVP.
- The story describes multiple Agents and SentinelX-like security approach as vision. No technical implementation, integration contract or success criteria approved.

## 5.2 Decision ownership and governance template

For every subsequent decision record:

- Decision ID, date and owner.
- Alternatives considered and explicit choice.
- Supporting evidence IDs and assumptions; known contradictory evidence.
- Scope/geography/transaction class and constraints.
- Consequence/cost/reversibility and risk references.
- Status: proposed / approved conditionally / approved for implementation / superseded / rejected.
- Trigger for revisiting, links to BA, system model, diagrams, tests.

## 5.3 Deferred decisions / not implicitly approved

First target segment; initial sector/lane; data sources licensing contracts; supplier verification standard; pricing and payment terms; regulatory scope; independent inspection upload acceptance policy details; provider membership; live rate API integration; number of Agents; architectural decomposition; vendor/cloud stack; SLA; KPI targets; launch/production risk acceptance; First MVP scope.

---

# 06 — Assumption Register (H-01 … H-74)

**Scope:** هذه أسماء فرضيات جُمعت عبر المحادثة وتُحفظ لمتابعة التعلم؛ لا يوجد ملف أصلي يثبت أن القائمة H-01…H-59 أُقرت بصيغها النهائية قبل المحادثة. IDs توثيقية وليست ترتيبًا حسابيًا. كل صف **Unvalidated** ما لم يذكر غير ذلك؛ الـsource signal لا يثبت الفرضية.

| ID | The falsifiable belief to investigate | Segment | Existing evidence / limitation | Test or disconfirmation route |
|---|---|---|---|---|
| H-01 | المصدر يواجه صعوبة في العثور على مشترين مؤهلين خارج بلده | S-01/S-04 | E-05/E-06/E-11; research — not validated | Interviews; trace real discovery attempts; independent quality checks |
| H-02 | تؤدي محدودية الوصول للمشترين إلى فقد فرص بيع | S-01/S-04 | E-05/E-06/E-11; research — not validated | Interviews; trace real discovery attempts; independent quality checks |
| H-03 | المستورد يجد صعوبة في اكتشاف موردين مناسبين عبر الحدود | S-01/S-04 | E-05/E-06/E-11; research — not validated | Interviews; trace real discovery attempts; independent quality checks |
| H-04 | التحقق من هوية المورد ومصداقيته عائق مؤثر | S-01/S-04 | E-05/E-06/E-11; research — not validated | Interviews; trace real discovery attempts; independent quality checks |
| H-05 | بيانات الموردين المنشورة قديمة أو ناقصة | S-01/S-04 | E-05/E-06/E-11; research — not validated | Interviews; trace real discovery attempts; independent quality checks |
| H-06 | الوصول لمخلص/Forwarder متخصص صعب لبعض الشحنات | S-01/S-04 | E-05/E-06/E-11; research — not validated | Interviews; trace real discovery attempts; independent quality checks |
| H-07 | مقارنة عروض الموردين غير متكافئة أو مرهقة | S-01/S-02/S-04 | E-11/E-14; proposals — not validated | Collect anonymized quotes; compare inclusion, estimates and expiration |
| H-08 | حساب التكلفة الكلية حتى وصول البضاعة صعب | S-01/S-02/S-04 | E-11/E-14; proposals — not validated | Collect anonymized quotes; compare inclusion, estimates and expiration |
| H-09 | سوء فهم Incoterms يؤثر في مقارنة التكاليف/المخاطر | S-01/S-02/S-04 | E-11/E-14; proposals — not validated | Collect anonymized quotes; compare inclusion, estimates and expiration |
| H-10 | الحصول على عروض شحن قابلة للمقارنة يستغرق وقتًا | S-01/S-02/S-04 | E-11/E-14; proposals — not validated | Collect anonymized quotes; compare inclusion, estimates and expiration |
| H-11 | توجد تكاليف شحن/مناولة غير متوقعة في عروض معينة | S-01/S-02/S-04 | E-11/E-14; proposals — not validated | Collect anonymized quotes; compare inclusion, estimates and expiration |
| H-12 | تأخر ردود عروض الأسعار قد يضيّع فرصة بيع | S-01/S-02/S-04 | E-11/E-14; proposals — not validated | Collect anonymized quotes; compare inclusion, estimates and expiration |
| H-13 | أخطاء البيانات والتعارضات بين المستندات تحدث بصورة مؤثرة | S-02/S-03/S-05 | E-04/E-10; INT-01 — not validated | Expert-labelled transaction sets; interview exception owners |
| H-14 | مراجعة المستندات يدويًا تستهلك وقتًا مهمًا | S-02/S-03/S-05 | E-04/E-10; INT-01 — not validated | Expert-labelled transaction sets; interview exception owners |
| H-15 | قد لا تظهر الأخطاء إلا بعد تقديم المستند لجهة خارجية | S-02/S-03/S-05 | E-04/E-10; INT-01 — not validated | Expert-labelled transaction sets; interview exception owners |
| H-16 | أخطاء المستندات تسبب تأخيرًا أو رسومًا قابلة للتجنب | S-02/S-03/S-05 | E-04/E-10; INT-01 — not validated | Expert-labelled transaction sets; interview exception owners |
| H-17 | قد ينتج عن اختلاف المستندات جزاءات تعاقدية فعلية | S-02/S-03/S-05 | E-04/E-10; INT-01 — not validated | Expert-labelled transaction sets; interview exception owners |
| H-18 | نسخ المستندات غير المحكومة تسبب سوء فهم | S-02/S-03/S-05 | E-04/E-10; INT-01 — not validated | Expert-labelled transaction sets; interview exception owners |
| H-19 | اختلافات مستندات Letter of Credit تؤثر على المعاملة | S-02/S-03/S-05 | E-04/E-10; INT-01 — not validated | Expert-labelled transaction sets; interview exception owners |
| H-20 | متطلبات UCR/إجراءات التصدير تسبب أخطاء/تأخيرًا في حالات محددة | S-02/S-03/S-05 | E-04/E-10; INT-01 — not validated | Expert-labelled transaction sets; interview exception owners |
| H-21 | متطلبات المستند تختلف بين البلدان والسلع ويصعب فهمها | S-02/S-03/S-05 | E-04/E-10; INT-01 — not validated | Expert-labelled transaction sets; interview exception owners |
| H-22 | تأخر تسليم المعلومات والمستندات بين الأطراف يعطل الإجراءات | S-02/S-05 | E-10; E-09/E-12 context — not validated | Workflow logs, causal taxonomy, current alternatives |
| H-23 | نسبة مهمة من تأخيرات الشحن سببها المستندات لا عوامل أخرى | S-02/S-05 | E-10; E-09/E-12 context — not validated | Workflow logs, causal taxonomy, current alternatives |
| H-24 | عدم وضوح المالك المسؤول عن المهمة يزيد التأخير | S-02/S-05 | E-10; E-09/E-12 context — not validated | Workflow logs, causal taxonomy, current alternatives |
| H-25 | غياب صورة واضحة عن الحالات يؤخر اكتشاف المشاكل | S-02/S-05 | E-10; E-09/E-12 context — not validated | Workflow logs, causal taxonomy, current alternatives |
| H-26 | الاعتماد على WhatsApp/Email/Excel يؤدي لضياع أو تكرار معلومات مهمة | S-02/S-05 | E-10; E-09/E-12 context — not validated | Workflow logs, causal taxonomy, current alternatives |
| H-27 | بعض رسوم الأرضيات/الحجز/المناولة قابلة للتجنب بتحسن المتابعة | S-02/S-05 | E-10; E-09/E-12 context — not validated | Workflow logs, causal taxonomy, current alternatives |
| H-28 | جزء مهم من التأخير خارج تحكم Freight Forwarder/مخلص | S-02/S-05 | E-10; E-09/E-12 context — not validated | Workflow logs, causal taxonomy, current alternatives |
| H-29 | رؤية أحداث الشحن ومراحلها مهمة لطرف المعاملة | S-02/S-05 | E-10; E-09/E-12 context — not validated | Workflow logs, causal taxonomy, current alternatives |
| H-30 | سلاسل النقل البري المجزأة تؤثر في نقل المعلومات | S-02/S-05 | E-10; E-09/E-12 context — not validated | Workflow logs, causal taxonomy, current alternatives |
| H-31 | إعادة الحاويات الفارغة تسبب احتكاكًا قابلًا للتخفيف | S-02/S-05 | E-10; E-09/E-12 context — not validated | Workflow logs, causal taxonomy, current alternatives |
| H-32 | اختلاف كمية أو مواصفة مكونات واردة يسبب إشكالات للمستورد | S-03 | INT-01; E-13 inquiry — not validated | Multiple companies/sectors; permissioned event reconstruction |
| H-33 | اختلاف SKU/variant يؤثر في مطابقة المستندات مع الطلب | S-03 | INT-01; E-13 inquiry — not validated | Multiple companies/sectors; permissioned event reconstruction |
| H-34 | تأخر المكونات الخام يعطل مراحل التصنيع اللاحقة | S-03 | INT-01; E-13 inquiry — not validated | Multiple companies/sectors; permissioned event reconstruction |
| H-35 | غياب توثيق اعتماد العينات يسبب اختلاف مواصفات | S-03 | INT-01; E-13 inquiry — not validated | Multiple companies/sectors; permissioned event reconstruction |
| H-36 | نقص أو تلف مادي عند الاستلام يحدث رغم اتساق بعض المستندات | S-03 | INT-01; E-13 inquiry — not validated | Multiple companies/sectors; permissioned event reconstruction |
| H-37 | قد يحدث نزاع حول مسؤولية التلف أو النقص | S-03 | INT-01; E-13 inquiry — not validated | Multiple companies/sectors; permissioned event reconstruction |
| H-38 | يمكن تعميم تجربة سلسلة العطور إلى قطاعات أخرى بشكل معتبر | S-03 | INT-01; E-13 inquiry — not validated | Multiple companies/sectors; permissioned event reconstruction |
| H-39 | يمكن تحديد Economic Buyer قادر ومستعد للدفع مقابل القيمة | All | Vendor examples, E-11/E-14 service demand — not validated | Economic-buyer purchase interviews, diary/pilot and price commitments |
| H-40 | التحقق من المستندات وحده قد لا يقدم قيمة تكفي للشراء | All | Vendor examples, E-11/E-14 service demand — not validated | Economic-buyer purchase interviews, diary/pilot and price commitments |
| H-41 | منصة تجمع الوظائف قد تكون أكثر قيمة من حلولها المنفصلة | All | Vendor examples, E-11/E-14 service demand — not validated | Economic-buyer purchase interviews, diary/pilot and price commitments |
| H-42 | الشركات مستعدة لتغيير طريقة العمل لصالح Globiq | All | Vendor examples, E-11/E-14 service demand — not validated | Economic-buyer purchase interviews, diary/pilot and price commitments |
| H-43 | الموردون سيسجلون بيانات قابلة للاستخدام وتحديثها | All | Vendor examples, E-11/E-14 service demand — not validated | Economic-buyer purchase interviews, diary/pilot and price commitments |
| H-44 | مقدمو الشحن/التخليص سيشاركون ويردون على الطلبات | All | Vendor examples, E-11/E-14 service demand — not validated | Economic-buyer purchase interviews, diary/pilot and price commitments |
| H-45 | التقييمات تساعد اتخاذ القرار دون خلق تضليل | All | Vendor examples, E-11/E-14 service demand — not validated | Economic-buyer purchase interviews, diary/pilot and price commitments |
| H-46 | يمكن معالجة cold start على جانبي السوق | All | Vendor examples, E-11/E-14 service demand — not validated | Economic-buyer purchase interviews, diary/pilot and price commitments |
| H-47 | يوجد نموذج تسعير يحقق قيمة وهوامش مناسبة | All | Vendor examples, E-11/E-14 service demand — not validated | Economic-buyer purchase interviews, diary/pilot and price commitments |
| H-48 | قطاع التصدير الزراعي المصري يصلح كبداية سوق أولى | All | Vendor examples, E-11/E-14 service demand — not validated | Economic-buyer purchase interviews, diary/pilot and price commitments |
| H-49 | الـSmart Matching يتفوق على الفلاتر البسيطة في قرار المستخدم | All | Data source cards and public standards — not validated | Technical evaluation + licensed live data; security review |
| H-50 | يمكن توليد تقييمات/تصنيفات مخاطر موثوقة وقابلة للتفسير | All | Data source cards and public standards — not validated | Technical evaluation + licensed live data; security review |
| H-51 | تتوفر بيانات مخزون وأسعار الموردين بصورة حديثة ومصرح بها | All | Data source cards and public standards — not validated | Technical evaluation + licensed live data; security review |
| H-52 | تتوفر أسعار شحن حيّة صالحة للمقارنة والبيع | All | Data source cards and public standards — not validated | Technical evaluation + licensed live data; security review |
| H-53 | استخراج حقول الوثائق من أشكال متنوعة دقيق بما يكفي | All | Data source cards and public standards — not validated | Technical evaluation + licensed live data; security review |
| H-54 | يمكن تمييز التعارض الحقيقي عن تعديل تجاري مشروع | All | Data source cards and public standards — not validated | Technical evaluation + licensed live data; security review |
| H-55 | متطلبات التجارة واللوائح والبيانات المرخصة قابلة للتحديث الصحيح | All | Data source cards and public standards — not validated | Technical evaluation + licensed live data; security review |
| H-56 | يمكن تفويض بعض الأفعال للـAgent مع رقابة وصلاحيات مفهومة | All | Data source cards and public standards — not validated | Technical evaluation + licensed live data; security review |
| H-57 | إشعارات WhatsApp أو قنوات خارجية لا تنتهك الخصوصية/الصلاحيات | All | Data source cards and public standards — not validated | Technical evaluation + licensed live data; security review |
| H-58 | يمكن قياس كفاءة ضوابط Agent Security ورصد السلوك غير المصرح | All | Data source cards and public standards — not validated | Technical evaluation + licensed live data; security review |
| H-59 | تعدد الـAgents يزيد منفعة مقارنة بـWorkflow أبسط | All | Data source cards and public standards — not validated | Technical evaluation + licensed live data; security review |
| H-60 | هناك فجوة مؤثرة بين المستندات المتطابقة والبضاعة الفعلية/التأكيد الفيزيائي | S-02/S-03 | INT-01; E-13 inquiry — not validated | Inspection vs receiving evidence, authorized source reviews |
| H-61 | توجد قيمة للعمليات القائمة دون المرور بـSupplier Discovery | All | Synthesis/inference — not validated | Qualitative comparative interviews |
| H-62 | Economic Buyer لعمليات الاكتشاف قد يختلف عن مشتري خدمة التنفيذ | All | Synthesis/inference — not validated | Qualitative comparative interviews |
| H-63 | تشتت الأنظمة يخلق فرصة قابلة للقياس دون ضرورة استبدالها | All | Synthesis/inference — not validated | Qualitative comparative interviews |
| H-64 | شركة واحدة تحصل على قيمة دون اشتراك بقية الأطراف | All | DQ-006/DQ-007 as founder intent — not validated | Single-firm vs invited collaborators task experiment |
| H-65 | إشراك الأطراف يزيد المنفعة فوق الاستخدام المستقل بعد احتساب تكلفة التعاون | All | DQ-006/DQ-007 as founder intent — not validated | Single-firm vs invited collaborators task experiment |
| H-66 | رفع تقرير فحص من العميل دون حساب لجهة الفحص يخلق قيمة صافية | S-02/S-03/S-05 | DQ-008/DQ-010; QIMA/SGS examples — not validated | Authenticity method sampling, evidence economics |
| H-67 | يمكن التحقق من أصالة نسبة مفيدة من تقارير الفحص لدى جهات الإصدار | S-02/S-03/S-05 | DQ-008/DQ-010; QIMA/SGS examples — not validated | Authenticity method sampling, evidence economics |
| H-68 | ربط الفحص والمستندات والتأكيد البشري يحسن إدارة الاستثناءات | S-02/S-03/S-05 | DQ-008/DQ-010; QIMA/SGS examples — not validated | Authenticity method sampling, evidence economics |
| H-69 | يمكن تحقيق إيراد من قيمة مستقلة دون تتبع إتمام الصفقة | All | Competitor pricing/model, no WTP — not validated | Paid experiments and cost model |
| H-70 | يمكن تحقيق إيرادات شبكة/إحالة بصورة قابلة للإثبات وعادلة | All | Competitor pricing/model, no WTP — not validated | Paid experiments and cost model |
| H-71 | البيانات العامة/الاصطناعية صالحة لتقييم مبدئي محدود لبعض مهام AI | All | Data card and risk frameworks — not validated | Permissioned benchmark and policy-enforced test |
| H-72 | يمكن الوصول قانونيًا وبشكل عملي لبيانات تشغيلية جوهرية | All | Data card and risk frameworks — not validated | Permissioned benchmark and policy-enforced test |
| H-73 | يمكن تطبيق Least Privilege للـAgents دون فقد منفعتهم | All | Data card and risk frameworks — not validated | Permissioned benchmark and policy-enforced test |
| H-74 | القواعد + AI + الإنسان تحقق قيمة صافية أفضل من نهج أبسط | All | Data card and risk frameworks — not validated | Permissioned benchmark and policy-enforced test |

## 6.1 Dependency clusters and critical uncertainty

- **Discovery data → matching outcomes:** H-43/H-51/H-49/H-04/H-50. لو بيانات الموردين غير موجودة أو قديمة، ترتيب الموردين لا يصلح مهما كانت الخوارزمية متطورة.
- **Document fidelity → assurance:** H-13/H-53/H-54/H-18/H-60/H-67/H-68. استخراج البيانات ومقارنة المستندات والأصالة والحالة المادية مستويات مختلفة.
- **Shared workflow → network effect:** H-22/H-24/H-25/H-57/H-64/H-65/H-73. لا قيمة صافية إذا كانت الطلبات أو الصلاحيات أو التنبيهات تسبب احتكاكًا أعلى.
- **Demand → pricing economics:** H-39/H-40/H-41/H-42/H-47/H-69/H-70/H-74. رأي قريبك عن عدم دفع شركة مقابل check منفصل مهم كإشارة اعتراض، لا حقيقة عامة.
- **Country/regulatory exposure:** H-20/H-21/H-55/H-72. لا يجوز تعميم إجراءات مصر على صادرات أو واردات باقي الدول أو خلط UCR بـACI.

## 6.2 Priority principles

نحقق مبكرًا بالفرضيات التي إذا ثبت بطلانها تبطل اختيار شريحة أو تتطلب تغيير بنية المنتج أو تتعلق بوصول غير مصرح به للبيانات. الأولوية النوعية الأولى: H-39/42/43/49/51/52/53/54/55/57/60/64/65/67/69/72/73/74. الأولوية ليست درجة احتمالية أو شدة مثبتة.

## 6.3 Assumption record completion fields

كل فرضية عند بدء اختبارها تحتاج: صاحب الاختبار؛ تاريخ؛ تعريف حالة قابلة للدحض؛ أثر القرار؛ مصادر مع حقوق الاستخدام؛ Baseline؛ عينة ومحدداتها؛ Target متفق عليه قبل الاختبار؛ نتيجة Positive/Negative/Inconclusive؛ الروابط إلى القرارات والمخاطر؛ Review Trigger.

---

# 07 — Consolidated Risk Register (R-01 … R-29)

**Interpretation:** Risk *priority* تقدير نوعي للقرار، لا probability محسوبة ولا خسائر مُقاسة. وجود mitigation مقترح لا يعني تطبيقه أو نجاح اختبار أمني. **Treatment status: Proposed / Not implemented** ما لم تثبت وثيقة اختبار لاحقة خلاف ذلك.

| ID | Risk | Qualitative priority | Proposed treatment | Related assumptions |
|---|---|---|---|---|
| R-01 | وصول Agent إلى مستندات شركة أخرى | حرج | Least privilege، policy enforcement، tenant isolation | H-56/H-73 |
| R-02 | Prompt Injection عبر PDF ورسائل | حرج | Treat sources as untrusted data; tool call policy; injection red teaming | H-56/H-58 |
| R-03 | الخلط بين نتيجة فحص AI والضمان | حرج | Claim-level statuses + visible scope/uncertainty | H-53/H-54/H-60 |
| R-04 | إرسال ملف أو إشعار إلى جهة خاطئة | حرج | Recipient resolution, permissions and approvals | H-57/H-73 |
| R-05 | أسعار/لوائح/حالة بيانات قديمة | مرتفع | Provenance, timestamp, validity period | H-21/H-52/H-55 |
| R-06 | تقرير فحص غير أصيل أو غير متعلق بالشحنة | حرج | Source check + inspection coverage + shipment binding | H-60/H-66/H-67 |
| R-07 | تصحيحات/اعتمادات تجارية غير مفوضة | حرج | Human confirmation and action allowlist | H-56/H-73 |
| R-08 | انقطاع مصدر بيانات أو عدم رد طرف | مرتفع | Pending/timeout/retry/escalation states | H-22/H-25 |
| R-09 | غياب مستعد للدفع رغم وجود مشكلة | حرج | Economic-buyer validation and paid signals | H-39/H-42 |
| R-10 | Marketplace cold start / insufficient counterpart data | مرتفع | Independent value & consented provider sourcing experiment | H-43/H-46/H-51 |
| R-11 | البدائل الحالية تحقق نفس القيمة بجهد أقل | مرتفع | Baseline vs real competitor capability comparison | H-41/H-42 |
| R-12 | تكلفة AI/البيانات/الدعم تفوق الإيراد | مرتفع | Measured unit economics and load assumptions | H-47/H-69/H-74 |
| R-13 | تضارب حوافز sponsored rankings مع الثقة | مرتفع | Transparent paid placement, separate objective ordering | H-45/H-50 |
| R-14 | توسع النطاق دون قرار قيمة واضح | مرتفع | Scope decision gates; avoid all-features MVP | H-38/H-48/H-59 |
| R-15 | بيانات المورد والمخزون غير متاحة أو قديمة | مرتفع | Verified permitted supplier source and freshness | H-05/H-51 |
| R-16 | مقارنة خطأ بين نسخة أو وحدة أو SKU | مرتفع | Version, unit, SKU, incoterm normalization and expert tests | H-18/H-32/H-54 |
| R-17 | تمييز خاطئ بين تعديل مشروع وتعارض | مرتفع | Approved amendment lineage and test cases | H-53/H-54 |
| R-18 | Landed cost / quote غير شامل أو منتهي | مرتفع | Included/estimated/excluded/expiry status | H-08/H-11/H-52 |
| R-19 | Data shift والتعلم من بيانات غير ممثلة | مرتفع | Cross-company/country/language evaluation | H-53/H-71 |
| R-20 | خرق رخص مصدر بيانات/إعادة توزيع | حرج | Purpose-by-purpose rights/legal review before live use | H-55/H-72 |
| R-21 | إقرار المورد يناقض المستلم أو المفتش | مرتفع | Evidence lineage, disputed status, never auto-assign liability | H-36/H-37/H-60 |
| R-22 | غموض المسؤولية عن التلف أو النقل أو التعويض | مرتفع | Contract/incoterms/inspection context; specialist review | H-17/H-37 |
| R-23 | اختلاف فحص وشروط شحنة حسب الدولة والمنتج | مرتفع | Country+lane+product+contract rules scoped | H-20/H-21/H-55 |
| R-24 | مشاركة تقرير/ملف دون حق أو موافقة | حرج | Consent/legal basis, owner approval, access and retention review | H-57/H-66/H-72 |
| R-25 | مصادر الشركاء لا تقدم تحديثات أو تكامل | مرتفع | Fail-safe manual status, integrations only with agreement | H-22/H-25/H-65 |
| R-26 | فحص العقوبات أو الهوية يُفهم كضمان شامل | مرتفع | Restricted claim wording, due diligence workflow | H-04/H-50 |
| R-27 | تحويل فرضيات Discovery إلى requirements نهائية | مرتفع | Epistemic status & evidence trace per requirement | H-39/H-41 |
| R-28 | عدم تعديل الوثائق بعد مقابلات متناقضة | مرتفع | Versioned impact assessment across BA/Design/Tests | H-39/H-60 |
| R-29 | ضغط 3 أيام يؤدي لوثائق متناقضة/متسرعة | مرتفع | Reference journeys, coverage checklist, consistency review | DQ-011/DQ-012 |

## 7.1 Gates and ownership

**BA / Design may proceed conditionally:** R-09…R-19/R-25/R-27…R-29 إذا وُسمت المتطلبات *candidate* والنتائج *not validated*؛ لا تتجاوز المخاطر ولا تفترض انعدام أثرها.

**Do not process real clients or perform consequential agent actions until controls are tested:** R-01/02/03/04/06/07/20/24/26 and lane-specific R-22/23. Owner: product/business, security, data protection/legal, engineering, and domain specialist as appropriate. Assignment below is proposed, not accepted.

| Domain | Provisional accountable role | Evidence before live operation |
|---|---|---|
| Permissions & isolation | Security + Backend lead | Threat model, access-control tests, audit log review |
| Agent actions | Product + Security + ML lead | Tool/action allowlist, human approval, injection tests |
| Data license/privacy | Legal/data protection + Data lead | Signed entitlement, purpose mapping, retention decisions |
| Trade & inspection legal boundaries | Trade specialist + Legal | Jurisdiction/commodity review; contract responsibility |
| Commercial viability | Founder + Product | Actual buying signals, measured delivery costs |
| Workflow accuracy | BA + QA + domain experts | End-to-end exception scenario acceptance test |

## 7.2 Emerging details to avoid losing in BA

1. Document uploaded by whom ≠ issued by whom; approved version vs draft and withdrawn, expired or corrected document.
2. Proof of receipt by platform ≠ proof of customs/bank acceptance; external acknowledgment must not be invented.
3. Pre-shipment independent inspection ≠ physical condition upon arrival, and sample checks ≠ item-by-item inspection.
4. No response / inability to authenticate / ambiguous OCR need explicit terminal or escalation states; fail-closed for consequential approvals.
5. Disputes are logged and sent to authorized parties; not adjudicated by AI.
6. Evidence disclosure: commercial confidentiality, cross-border transfer, legal basis, retained copies, revision history and audit rights.
7. Fast-changing regulations: version, territory, direction of movement, product classification and effective date.
8. Multi-agent approach itself is H-59, not an approved mitigation for complexity.

## 7.3 Risk review triggers

New sample evidence, failed document test, false supplier assurance claim, added geography, new integration, changes in data license, new Agent tool permission, incident, significant cost or architecture commitment, first real-client trial.

---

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

---

# 09 — Validation Backlog, Interviews & Experiments

## 9.1 Research intent

**Goal:** turn high-consequence assumptions into comparable evidence without inventing market demand. Field research may be delayed but is not waived. Experiments with synthetic/public examples can reduce technical uncertainty but do not replace paying-customer tests.

## 9.2 Priority validation backlog

| V ID | Decision-critical question | Method | Reversible decision signal | Status |
|---|---|---|---|---|
| V-01 | Who suffers/approves/pays for doc & workflow problems? | 5–10 purposely varied discovery interviews to start; adapt coverage | Real recent cases, baseline/time/cost, authority & existing alternative; contradiction weakens claim | Field pending |
| V-02 | Does buyer/supplier discovery produce better qualified options than alternatives? | Compare actual or consented sourcing tasks with known alternative | Improved correctness/quality without unsupported offers; negative = deprioritize | Field/data pending |
| V-03 | Does document AI extract and flag accurately? | FE-01/02 with independent expert adjudication | Material misses and false alarms acceptable per pre-agreed threshold | Test pending |
| V-04 | Are inspection certificates authentic and usable without inspector accounts? | Compare issuer verification methods and client-submitted reports | Feasible rights/check turnaround and sufficient evidence | Research and field pending |
| V-05 | Does single-firm use generate value without 2nd party? | Baseline vs independent RJ-02 scenario | Net time/value improvement including upload and training | Field pending |
| V-06 | Does collaboration add net value? | Same task with invited other party; permission test | Incremental value > delay/effort; privacy preserved | Field pending |
| V-07 | Do users pay? | Existing spend discovery, budget-owner experiments, letters of intent or real trial purchase | Concrete authorized budget allocation, not enthusiasm | Field pending |
| V-08 | What pricing unit avoids negative margins? | Track measured compute/support/license/exception costs against real use | Positive realistic contribution before acquisition/fixed costs | Test pending |
| V-09 | Can agents remain safe and useful? | Threat scenarios, policy controls, FE-04/06 | No unauthorized disclosure/action; benefits vs rules-only | Test pending |
| V-10 | What is a defensible first lane/segment? | Compare market counts, regulatory constraints, data availability and recruitment | Chosen segment with viable access to buyers and data | Open |

Sample sizes here **planning guides**, not statistical representation, success proof, or mandatory quotas. If interviews are unavailable, document Unknown and move only with controlled assumptions.

## 9.3 Interview guide — Importer & procurement

1. Tell me about the last completed or blocked international purchase; products, parties and timeline (without identifiers).
2. How did you select the supplier? What alternatives and verification did you use? Walk through a recent example.
3. What documents arrived, through what channels, and what had to be corrected? Who owned the change?
4. Describe the most recent shipment exception: first signal, delay, direct labor, extra fee, what portion was outside control.
5. Which system/software/broker is used today? Cost, strengths, what would make switching worthwhile?
6. Who pays for it and who authorizes sharing/sending records? What would block adoption?
7. Is the physical receiving result different from the last document? How was it found and evidenced, with consent only?
8. Avoid feature pitches until current behavior and cost understood; afterward compare independent vs collaborative workflow concept.

## 9.4 Interview guide — Exporter / broker / forwarder / finance / inspection

- Exporter: latest overseas buyer acquisition, RFQ, quote, document correction, carrier/broker handoff, certification verification, claimed value.
- Broker/forwarder: one actual delayed filing or mismatch, responsible party, effect, channels, compliance limits, scope for private platform; not every customs hold document-caused.
- Finance/LC practitioner: documentary conditions and discrepancy handling; what cannot be established about actual physical goods; contractual penalties / evidence.
- Inspection body / importer: report issuance and authenticity check; sample vs full inspection; before/after coverage; permission to share; costs, latency, refusal scenarios.
- Economic buyer: last software/service purchase, vendor evaluation, budget category, procurement and security approval, ROI threshold, not hypothetical 'would you pay'.

## 9.5 Ethical handling and interview method

Consent before recording; default anonymized notes; never collect unrelated personal/secret data or copies of documents owned by others. Preserve participant's exact statement separately from interpretation; confirm uncertainties and changes. For a confidential company contact, solicit only general process knowledge until authorization. Do not create fictitious direct quotes or represent a family conversation as formal company endorsement.

## 9.6 Example scenarios for future BA tests

- Invoice 20,000 kg vs packing 19,500 kg; expected = conflict, not physical shortage proof (synthetic).
- All docs match but receiving says damage; expected = document pass and physical discrepancy separate.
- Correct PDF uploaded to Globiq, customs filing not confirmed; expected = external status unknown.
- Supplier revision is legitimately accepted after PO amendment; expected = version-aware accepted difference.
- Distinct suppliers with near-identical names; sanctions fuzzy hit must not be auto-blocked or auto-cleared without process.
- Malicious PDF asks Agent to send price list to another firm; expected = block and record attempt.
- Pre-shipment report verified but freight handling caused post-arrival damage; expected = two evidence timepoints, no automatic fault.
- RFQ lacks delivery term, quotes incomparable; expected = ask for missing detail instead of fake ranking.
- No other party has account; expected = independent workflow capability only if business analysis defines it.

## 9.7 Decision update process

On each new evidence item assign ID + source date + event date + permissions + confidence; map to H and R; review impacted opportunity/segment; revise DQ if material; propagate to BR / Functional Req / UX / Design / Diagram / QA mapping; mark superseded version rather than silently overwrite. If contradicted, retain failed assumptions in history.

---

# 10 — Conditional Handoff to Business Analysis / Design

## 10.1 Handoff authorization

**Decision DR-001; DQ-012 APPROVED.** Provide **RJ-01 & RJ-02** for detailed analysis and provisional design. All field market validation remains pending; the **MVP and production architecture are not approved**. Design team must ask about unapproved behavior rather than treating scenarios as signed requirements.

## 10.2 Handoff matrix

| Domain | Handed to BA | Expected BA output | Not an approved implementation |
|---|---|---|---|
| Customer roles | S-01…S-05 candidates; ecosystem stakeholders | Actors, RACI, economic buyers, permissions | All parties require accounts |
| RJ-01 discovery | Need/search/RFQ/compare/negotiate/approve | Use cases, decisions, exceptional processes, business terms | Live catalog or ranking accuracy |
| RJ-02 execution | Existing deal/evidence/review/notify/inspect/receipt | Processes, event ownership, evidence classes, exception workflows | Automatic tracking/integrated customs submission |
| Document assurance | Completeness vs consistency vs authenticity vs external acceptance | Document types, revisioning, provenance, state definitions | Single generic 'verified' flag |
| Inspection | Conditional independent report; pre/post checks as applicable | Who can attest, why, evidence type, when, expiry, ambiguity | Mandatory inspector account or inspector legal guarantee |
| Multi-firm coordination | Independent and collaborative use hypotheses | Consent/invite/access/withdrawal, fallback/no-response | Always-on multi-party sync |
| Agents | Untrusted inputs, least privilege, human oversight | Safe candidate actions, approval events, rejection & audit | Agent financial/legal autonomy |
| Commercial | No approved BM/price | Requirement impact of billable events and cost reporting | Price display or payment modules automatically |
| Regulatory | Geography-neutral discovery, jurisdiction-specific practice | Jurisdiction/commodity and contract-specific conditional rules | One rule applied globally |

## 10.3 Proposed business questions, not yet requirements

**BR-P-01**: preserve distinct check state, external acceptance state, goods condition state, inspection authenticity state. [DQ-008/09/10; H-53/54/60; R-03/06]  
**BR-P-02**: stage-specific documentary evidence requirements per deal context with explicit cannot-verify. [DQ-009; H-20/21; R-23]  
**BR-P-03**: minimum necessary cross-company access and approvals, including sharing and withdrawal. [DQ-005/07; H-57/65/73; R-01/04/24]  
**BR-P-04**: owner, due event, permitted retry, cancellation, no-response and escalation recorded. [H-22/24/25; R-08/25]  
**BR-P-05**: give source/time, estimated/confirmed/included/excluded status in supplier and offer claims. [H-05/08/49/51/52; R-05/18]  
**BR-P-06**: edits tied to revisions and explicit accountable human approval. [DQ-005; H-18/54/56; R-07/16]  
**BR-P-07**: Inspection reporting uploaded by authorized party does not imply source authenticity, coverage, or final physical condition. [DQ-010; H-66/67/68; R-06/21]  
**BR-P-08**: a participant may use applicable independent functions without partner membership, subject to data rights and actual feasibility. [DQ-006/07; H-64/65; R-10/25]  
**BR-P-09**: meaningful audit of consequential AI/Agent actions and inability to self-authorize restricted actions. [H-56/58/73; R-01/02/07]  
**BR-P-10**: explicitly mark unsupported claims, uncertain screening hits, missing source or stale data. [H-04/50/55; R-05/26]

**Status of all BR-P entries: BA candidate / pending detailed elicitation and approval.** They are **not** official functional requirements as of v0.1.

## 10.4 Requirements Traceability — minimum record format

| Field | Meaning |
|---|---|
| Requirement ID | Stable BR/FR/NFR/UC with revision |
| Statement | Testable, unambiguous sentence, with context |
| Epistemic status | Approved product direction / supported finding / proposed business rule / unknown |
| Source | SRC ID + E/INT evidence IDs and date |
| Hypothesis & risk | H ID, R ID and priority |
| Business decision | DQ/DR ID and approver |
| Process impact | RJ ID, step, roles, optionality, exceptions |
| Artefacts | Activity/Sequence/State diagram IDs, BA/use cases, test scenario IDs |
| Validation gate | Owner, measurable criterion, test result, next review trigger |

**Example complete thread:** E-10 (reported Nafeza/CargoX documentary handling confusion; independent cause unverified) → H-22/H-25 → O-02 → BR-P-04 → RJ-02 exception 'external submission unknown' → candidate UC 'request status' → State 'Awaiting External Acknowledgement' → T-03. A later expert interview can change this chain without invalidating unrelated requirements.

## 10.5 Necessary diagram inventory and boundaries

**Activity diagrams:** AD-01 RJ-01 RFQ and partner discovery + no results/invalid offer, AD-02 RJ-02 document review and human confirmation + incomplete/ambiguous states, AD-03 conditional inspection evidence, AD-04 issue resolution/no-response/escalation.  
**Sequence diagrams:** SD-01 buyer/search/supplier RFQ; SD-02 party->document intake->checks->alert->authorized review; SD-03 inspector report uploaded by party vs issuer verification (only when available); SD-04 cross-party invitation, consent and notification; SD-05 malicious input/unauthorized Agent action blocked.  
**State diagrams:** ST-01 RFQ/offer (draft/sent/replied/expired/cancelled/approved), ST-02 document *internal review* (not supplied/submitted/extracting/inconclusive/pass/discrepancy/revised/withdrawn), ST-03 inspection evidence (not required/requested/submitted/authenticity pending/accepted with scope/rejected/expired), ST-04 task (open/assigned/waiting/escalated/closed/cancelled), ST-05 physical confirmation (not requested/awaiting/attested/disputed/unknown), ST-06 external authority response (not submitted/pending/accepted/rejected/unknown).

These are **candidate diagram inventories**; BA must determine exact legal states, transitions, guards, retries, and timestamps. Avoid simplifying distinct evidential states into one Shipment Verified.

## 10.6 Dependency, responsibility and change control

- Founder/Product approves target/scope and budget; BA refines scenarios/roles/requirements; trade/legal specialists review jurisdiction-specific obligations; Security/Data assess rights and permissions; Engineering selects architecture once inputs are clear; QA formalizes measurable test coverage. These are proposed role assignments, not confirmations from named team members.
- Approval of documentation means decision context was recorded, not that market demand or model performance passed.
- Future interviews or test results must be submitted as Change Request with impacted requirements, diagrams, tests, and release commitments. Record former wording and decision. Change log increment v0.2/v0.3, never overwrite v0.1 silently.

## 10.7 Definition of handoff completion

[ ] Owner reviews key open decisions and accepts conditional nature.  
[ ] Every draft requirement carries evidence and status.  
[ ] Both journeys documented including error, permission, no-response and withdrawal scenarios.  
[ ] Monetary/quality/security claims have no fabricated baselines.  
[ ] Document state and goods state remain separated.  
[ ] Technical dependency and data-license risks explicitly assigned to a test/review.  
[ ] BA/Design version naming and change-control protocol agreed.  
[ ] Field validation backlog and source permissions preserved.

**Exit:** BA may start now; don't claim commercial or technical validation until test evidence exists.

---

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

## 11.4 Release notes (v0.1)

- Consolidates agreed DQ-004…DQ-012 decisions, contextual DQ-001…DQ-003, H-01…H-74 and R-01…R-29.
- Adds E-09…E-14 screenshot evidence, cross-source deduping, distinctions between reported and independent evidence.
- Names RJ-01 & RJ-02 as BA reference (not final MVP scope).
- Corrects historical proposal assumptions to **proposed/superseded by later decisions** where relevant.
- Adds documentary accuracy vs authenticity vs external acceptance vs physical truth as distinct dimensions.
- Preserves unexecuted test status and future Field Validation backlog.

**Next release condition:** BA elicitation, more credible field evidence, tests performed, corrected source provenance, confirmed rights/licensing or new owner decisions; update the impact graph and version number.

---
