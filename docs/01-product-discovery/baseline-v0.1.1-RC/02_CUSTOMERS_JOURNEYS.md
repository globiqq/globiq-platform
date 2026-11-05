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
