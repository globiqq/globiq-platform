# Stage 6 — شرح مفصل للمؤسس والفريق (عربي مبسط)

## 1. الفرق بين Stage5 وStage6
في Stage5 قلنا: «هذه الوحدة تملك مراجعة المستند وهذه تملك المقارنة». في Stage6 نقول: «ما الذي يرسله الطرف الأول للثاني، وعلى أي نسخة، وما الصلاحية المطلوبة، وما معنى النجاح والفشل؟». لذلك Stage6 أقرب إلى **عقد اتفاق بين أعضاء الفريق** قبل بناء API فعلية.

لدينا 12 Logical Responsibility Blocks وليست 12 خادمًا. ونحوّل 16 Seam إلى 41 عملية منطقية لأن حق مشاهدة نتيجة المقارنة غير حق تشغيلها، وحق تقديم Evidence غير حق اعتمادها، وحق Admin لإدارة الفريق غير حق Reviewer للمستندات.

## 2. ما المقصود بالـAPI Contract؟
العقد يحدد: **من يطلب؟ على أي مورد؟ ما المدخلات؟ ما الضمان بعد التنفيذ؟ ماذا لو حدث خطأ/Timeout؟ كيف نمنع التكرار؟ وما الذي يجوز إظهاره؟**. Contract semantics الآن؛ وسيلة النقل REST أو gRPC أو in-process/queue تُقيّم في Stage7. نصوص JSON هنا تدريبية وسَمية قابلة للفحص، لا واجهات منشورة.

## 3. سير المستند من البداية للنهاية
أ. Contributor مخوّل ينشئ Trade Case مستقلة عن Marketplace. يرفع Commercial Invoice v1 وPacking List v1 بعد تأهيل حقوق المصدر. كل مستند Version immutability وحامل Maker Attribution، وليس دليلًا على أصالته.

ب. الـBackend ينشئ ExtractionAttempt محددًا بالإصدار وحقوق المعالجة. Ragab/AI/Data يرجّع مرشحات مثل `quantity=100 cartons` ودليل مكانها لو كان متاحًا، أو `evidence.status=UNAVAILABLE` مع السبب. لا يجوز للـAI اختلاق صفحة PDF غير موجودة أو الموافقة على نفسها.

ج. Reviewer مستقلة عن Makers تقرأ القيم التي يحق لها الاطلاع عليها؛ تؤكد أو تصحح المرشحات، وتسجل ReviewEvent منفصلة عن نسخة الملف. إذا كانت هي من جهزت Invoice، المنصة تمنع Approval حتى لو صارت Reviewer لاحقًا.

د. Reviewer مستقلة عن Makers النسختين تؤكد رابطهُما على Shipment/Lot/Line. تشابه Invoice PO مع Packing PO وحده غير كافٍ؛ لأن الشحنة قد تحتوي Lots مختلفة.

هـ. Contributor أو Reviewer يطلب مقارنة بقاعدة مؤهلة (مثل كمية/وحدة داخل Lot مؤهل)، ويُرجع النظام `MATCHED` أو `POTENTIAL_DISCREPANCY` أو `NOT_RUN` أو `INCONCLUSIVE` حسب نوع الفشل ومعناه. Finding المحتملة مرتبطة بالنتيجة؛ إغلاق Finding لا يعدل النتيجة.

و. إذا جاءت Invoice v2، تظل v1 وتاريخ مقارنتها موجودين، وتصبح نتائج v1 المتأثرة `STALE` من حيث الحداثة، ولا يتم إعادة تشغيل المقارنة إلا عندما يؤهِّل Reviewer الإصدار الجديد والرابط ويطلب مستخدم مخول Re-check جديدة.

## 4. لماذا لا نسمح للـFrontend إخفاء البيانات فقط؟
إذا أرسل Backend كل الـJSON إلى Browser ثم أخفى السعر أو الكمية بـCSS، يستطيع المستخدم قراءتها من Network. لذلك `Viewer` يحصل على JSON allowlist صغيرة من السيرفر تشمل Lifecycle/Freshness فقط لو هو مخوّل بالمعلومة المشتقة. `Contributor/Reviewer` قد يحصلان على تفاصيل مؤهلة، لكن ليس ملفات PDF الخام أو صلاحية Export تلقائيًا. حتى Access إلى Evidence Reference يحتاج تصريحًا مستقلًا.

## 5. هل Admin أعلى من Reviewer؟
في إدارة العضويات، Admin Grant لها صلاحيات إدارية محددة. لكن لا تمنح صلاحية مراجعة فاتورة أو قراءة كل Trade Case. Founder bootstrap يجمع Admin+Contributor لأن القرار نص على الاثنين صراحة؛ ليس لأن Admin تورث Contributor.

## 6. معالجة الـAI ممكن تأخذ وقتًا
عملية Upload تُحفظ أولًا، ثم تشغيل OCR خارج Transaction الطويلة. طلب المعالجة قد يكون Accepted ثم Running ثم Completed أو Failed أو Unknown. Completed يعني *المعالجة التقنية انتهت*، ولا يعني القيم معتمدة. لو الشبكة قطعت بعد إرسال الطلب لا نفترض إنه فشل؛ نستخدم Intent/Attempt IDs ونستعلم عن حالة النتيجة قبل Retry.

## 7. كيف تمنع Idempotency مشكلة التكرار؟
تخيل مستخدم ضغط «Compare» والرد ضاع، فضغط ثانيةً. لو نفس IdempotencyKey لنفس الطلب، نعيد مرجع نفس العملية بعد التحقق من حق قراءته؛ لا نكرر Run. لكن لو بعد تعديل Invoice قرر يعمل **Re-check جديدة**، لازم Intent جديدة بمفتاح مختلف. اختلاف مضمون الطلب مع إعادة استخدام نفس المفتاح يعتبر Conflict، مش طلب جديد.

## 8. ماذا لو ظهرت معلومة Maker متأخرة؟
الـContributor يقدم Evidence Amendment؛ لا تصبح حقيقة فورًا. Reviewer مستقلة تقيّم مصداقية الادعاء وخطورته. لو أثبت تعارضًا مع مراجعة، تنشط Protective Hold محددة مع تبعاتها: Review → Link → Comparison. تظل النتيجة القديمة موجودة لكن لا يجوز الاعتماد الحالي عليها. `STALE` (تغير نسخة/رابط) و`HELD` (فقد أهلية الاعتماد) محوران مختلفان.

## 9. طب إيه الفرق بين Result وFinding؟
الـComparisonRun عبارة عن حساب/حكم قاعدة على مدخلات ونطاق وإصدارات ثابتة. Finding هي حالة تشغيلية لتتبع اختلاف محتمل. ممكن يتم إغلاق Finding «بعد مراجعة المورد» مع توثيق السبب، بينما تظل نتيجة المقارنة التاريخية `POTENTIAL_DISCREPANCY`، لأن الإغلاق ليس إعادة كتابة للحساب. **من يحق له إغلاق Finding لا يزال قرار Founder/Trade Authority مفتوحًا**. العقد يترك الإجراء محجوبًا بدل اختراع صلاحية.

## 10. الكتالوج التخييلي مختلف تمامًا
Ragab/AI/Data يصدر Versioned Synthetic Catalog Proposal مع معلومات المصدر والحقوق وطريقة التحويل. Backend يتأكد من الحقوق ويقبل Publication فقط لو مؤهلة؛ ثم FE تعرض List وDetail مع Demo/Synthetic واضح. كون Supplier خياليًا في الكتالوج لا يثبت أن المورد حقيقي، و`Supplier Location` لا تثبت Country of Origin للمنتج. بيانات أمثلة صُنعت يدويًا لا يُقال إنها مشتقة من التجارة الفعلية. **مفيش Search في الـMVP الحالي**.

## 11. ماذا تعني Error Codes؟
`REVIEW_REQUIRED` = لا توجد مراجعة مؤهلة بعد؛ `LINK_NOT_CONFIRMED` = الرابط غير مؤهل؛ `RULE_NOT_QUALIFIED` = القاعدة غير معتمدة؛ `SOURCE_NOT_PERMITTED` = حقوق الاستخدام غير مؤهلة؛ `VERSION_CONFLICT` = شاشة المستخدم قديمة؛ `DEPENDENCY_UNKNOWN` = لم نعرف نتيجة عملية بعيدة أو تبعية مهمة؛ `QUALIFICATION_HELD` = هناك Hold مؤثرة. لا نحول أيًا منها إلى نتيجة MATCHED ولا نسرب معرفات موارد شركات أخرى داخل نص الخطأ.

## 12. ليه ما اخترناش REST/Database؟
لأن Stage6 وظيفتها **تثبيت المعنى**. Stage7 تقارن Architecture Alternatives مقابل Drivers وWorkloads: كود Modular Core بسيط، أو Worker منفصلة عند الحاجة، أو Distributed خدمات إن كانت هناك أدلة تبرر. ثم Stage11 تحدد Endpoints والـSchemas الفيزيائية الدقيقة. تجربة HTTP Mapping المقترحة موجودة كمرجع غير ملزم، ولا تعتبر اتفاقًا نهائيًا.

## 13. إيه اللي ما نقدرش ندعيه؟
مافيش تشغيل OCR مثبت أو Backend API منشورة من هذه الحزمة، ومافيش اختبارات أمن أو تكامل منفذة، ولا SLAs مقاسة، ولا حقوق معالجة عملاء حقيقية معتمدة. اختبارات الـJSON Schemas تبين أن **أمثلتنا فقط** منسقة حسب العقود المقترحة.

## 14. من هيستفيد من إيه؟
أنت/Backend تراجع حقائق السلطة والملكية والـContracts؛ رجب يلتزم بإخراج FieldCandidates/Evidence وتصريحات الكتالوج بدون منح Approvals؛ مصطفى يبني UI تحترم Pending/Unknown/Held/Stale؛ آية تحول مصفوفة الاختبارات إلى Assertions وتجمع Evidence؛ سمر تختار بعد Stage7 وسائل النشر والتحكم في Secret/Object Access/Telemetry.

## 15. إيه المطلوب قبل أن نعتبر Stage6 Frozen؟
مراجعة أصحاب العقود واتفاقهم على الألفاظ والإصدارات والأخطاء، وحسم قرارات Founder/حقوق البيانات المؤثرة على استخدام حقيقي. أما Synthetic-first architecture فيمكن نقلها إلى Stage7 كـConditional Input من غير ادعاء إطلاق Production.
