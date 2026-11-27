# 07 — شرح Stage 10 بالتفصيل (عربي مبسط)

## أولًا: ليه محتاجين Architecture Baseline؟
في Stage4 عرفنا الكيانات، وفي Stage5 وزعنا المسؤوليات، وفي Stage6 صممنا العقود، وفي Stage7 اخترنا المرشحين، وفي Stage8 صممنا تحمل الفشل، وفي Stage9 شغّلنا اختبارات *مرجعية محدودة*. Stage10 بتجمع كل ذلك في مرجع واحد نقدر نراجع أي قرار فيه لاحقًا، من غير التناقض بين ملفات. **Baseline** معناها مرجع واضح لنطاق معلوم، لا تعني إن كل شيء أصبح مثبتًا أو غير قابل للتغيير.

## ثانيًا: الفرق بين القرار التجاري والقرار الهندسي
المؤسس سبق ووافق على 30 سياسة من D1 (العضوية، الفصل بين AdminGrant والدور التشغيلي، استقلال Maker/Checker، صلاحيات Summary، الإصدارات، الأدلة والـHolds). لا يحق لي تسجيل الموافقة على تقنية بعينها أو السماح ببيانات حقيقية نيابة عنه. ولذلك الـ11 ADR الموجودة في الحزمة **مش موافقات جديدة**؛ هي توصيات قابلة للتقييم والتنفيذ المشروط. من الضروري أيضًا إبقاء D1.31 المقترحة منفصلة؛ توصية System Guard + Human Triage لم تصبح Approved Policy تلقائيًا.

## ثالثًا: الـModular Core
تخيل Reviewer تريد اعتماد Invoice. لازم نستشير العضوية والدور، وحقوق المورد، والإصدار، وMaker Contributions، والـHold، ثم نحفظ ReviewEvent وAudit متسقين. تفكيك كل خطوة إلى Microservice مستقلة من أول يوم يزيد مشاكل الشبكة والـTransactions والاختبار. لذلك فضلنا **12 Logical Responsibilities داخل Domain-Modular Core**؛ ده لا يلغي إمكانية فصل AI Worker إذا المعالجة ثقيلة أو متطلبات العزل تفرض ذلك. ولا يوجد كود Deployment فعلي يثبت أن الاختيار اتحقق في بيئة المنتج.

## رابعًا: Django ولا FastAPI؟
الاختيار غير محسوم. Django + DRF ما زال المرشح المتقدم نظريًا؛ FastAPI نجحت في Reference Smoke Test على SQLite في Stage9. ده لا يقارن تعقيد الـAuth/Migrations/Testability بين البديلين. المطلوب نفس Synthetic Golden Path بقاعدة PostgreSQL، ونفس اختبارات الـTenant/Revocation/Maker/Version/Hold، وبعدها تقييم سهولة الصيانة وكفاءة الفريق، **مش مجرد زمن Response واحد**.

## خامسًا: PostgreSQL والـTenant Isolation
قاعدة بيانات علائقية مناسبة كمرشح لأن المستند والنسخة والمراجعة والرابط والمقارنة والـAudit بينهم علاقات وConstraints. لكن **SQLite في Stage9 مش PostgreSQL**. ما نقدرش نقول RLS آمنة في Deployment حقيقي بدون تجربة Runtime Roles وConnection Pool وتسريب Session Context والتحقق من عدم تجاوز الـPolicies. كل عملية مهمة تحتاج Tenant Scope + Object Rights حتى لو فعلنا RLS كدفاع إضافي.

## سادسًا: بيانات المصدر غير قاعدة البيانات
الـPDFs والـEvidence Bytes هي ملفات محمية مرتبطة بDocumentVersion وDigest وRights. المرشح تخزين Object Private وتسجيل Metadata وHash في الـDatabase. لو الملف تغيّر أو فقدناه أثناء Restore، ما نرجعش اعتماد قديم عن طريق التخمين. ولأن Signed URL قد تظل قابلة للاستخدام خلال مدتها بعد Revocation، طريقة التنزيل نفسها محتاجة تجربة أمنية؛ ما اعتمدناش Vendor أو Region أو Retention.

## سابعًا: الـAI والـDurable Jobs
الـAI لا تعتمد المستند؛ ترجع FieldCandidate وSource Evidence. عشان زمن OCR قد يزيد، الترشيح هو تنفيذ بنية Intent/Job قابلة للاسترجاع ومرتبطة بالنسخة وحق الاستخدام. لو الشبكة قطعت بعد Commit، النتيجة UNKNOWN للعميل حتى نتصالح مع السجل؛ ما نعيدش طلبًا يكرر أثرًا. Transactional Outbox/Leased Worker مرشحة للتجربة، مش اختيار Celery/Redis أو Kafka. Stage9 أثبتت Replay مصغرة على SQLite؛ ما اختبرتش Worker حقيقية ولا Broker ولا Provider 429 في الـProduct.

## ثامنًا: فصل ثلاث حالات في المقارنة
مثال Invoice v1: 100 كرتونة، Packing List v1: 110 كرتونة. لو القيم مؤهلة للمقارنة وفي نفس النطاق، النتيجة ممكن `POTENTIAL_DISCREPANCY`. لو ظهر Invoice v2، النتيجة القديمة **تظل كما كانت** لكن `freshness=STALE`. ولو ظهر دليل أن Reviewer الأصلية كانت Maker، يتغير **current reliance = HELD**، مش النتيجة التاريخية نفسها. لو شخص أغلق Finding لسبب تجاري، ده لا يحوّل `POTENTIAL_DISCREPANCY` إلى `MATCHED`. والسلطة التجارية لإغلاق Finding ونشر RuleVersion لا تزال غير معتمدة، فالمسارات دي مقيدة.

## تاسعًا: Security مش Role فقط
Admin Grant للتحكم الإداري فقط ومش حق تلقائي لفتح الملفات. Reviewer لا تعتمد مستند كانت Maker له. Viewer ممكن تشوف حالة تنفيذ/حداثة مخولة، لا Outcome ولا Supplier ولا عدد Findings. الـBackend لازم تُخرج DTO مصفّاة أصلًا بدل إرسال تفاصيل وإخفائها في UI. صلاحية Read لا تعني صلاحية OCR Provider أو Export. وعند Commit نراجع الصلاحيات مرة أخرى حتى لو الشاشة اتفتحت قبل سحب الدور.

## عاشرًا: Reliability والاسترجاع
لما OCR تتعطل، نوقف محاولة المعالجة أو نؤجلها حسب سياسة Jobs؛ لكن قراءة الحالات السابقة المؤهلة تستمر لو مصدر حقوقها متاح. لما Database أو سياسة Holds غير متاحة، من الخطأ إصدار اعتماد جديد باستخدام Cached Status قديم. لما DB تسترجع، لازم Blob وAudit وHolds وJob State تتطابق مع الـVersion Lineage، وإلا نخلي الأثر المتأثر غير مؤهل. RTO/RPO وSLO وأرقام الأداء والتكلفة لم تُقَس ولم تُعتمد؛ لذلك لا توجد أرقام مصطنعة في الحزمة.

## حادي عشر: ليه Stage9 ما تعدّتش البوابة؟
72 اختبار PASS وXFAIL واحد متوقع على Schemas ونموذج FastAPI/SQLite معزول — دي نتيجة حقيقية ومفيدة، لكنها لا تختبر Globiq Backend نفسها. لم تنفذ أي واحدة من 80 Stage8 Product Tests على Backend فعلي. الـ9 Spikes: 7 جزئية، 2 Blocked، ولا واحدة حققت Exit Criteria كاملة. فلم نسجل أي ADR كـACCEPTED/VALIDATED. نصيحة حسم النظام قبل اختبار Framework/PostgreSQL/Real Authz تفتح باب مخاطرة كبيرة.

## ثاني عشر: إيه اللي Stage11 تقدر تعمله؟
تقدر تفصّل الـModules والـAPI Routes والـState Machines والـMigration Candidates والـAuthorization Guards وكأنها **Draft Physical Design**، لكنها تسيب الـFramework/Queue/Vendor قابلة للتبديل لحين التجارب. كل ملف تصميم يوضح Source Decision، وTest Oracle، والـOwner، والـPolicy Gate. تشغيل مستند حقيقي عند مزوّد خارجي أو إغلاق Finding أو نشر Rule تجارية ما ينفعش بمجرد إضافة Endpoint. يحتاج موافقة صاحب السلطة وأدلة حقوق فعلية.

## ثالث عشر: ملخص حدود القرارات
**المحسوم مبدئيًا:** Modular Core؛ حدود FE/Backend/AI؛ PostgreSQL كمرشح؛ حماية المستندات والإصدارات؛ Reviews مستقلة؛ Compare صريحة؛ Audit منفصلة؛ معالجة AI غير متزامنة قابلة للتعافي؛ Synthetic Marketplace منفصلة. **غير المحسوم:** Framework النهائية؛ Broker وCloud/Vendor والـRegion؛ RPO/RTO والتكلفة؛ PostgreSQL RLS المنتج؛ اختبارات الأمن والـDR الحقيقية؛ حقوق بيانات العميل والـRule/Closure Authorities. المعماري الجيد ما يحاولش يداري القائمة دي، بل يحدد مين يقفل كل بند بإيه وإمتى.
