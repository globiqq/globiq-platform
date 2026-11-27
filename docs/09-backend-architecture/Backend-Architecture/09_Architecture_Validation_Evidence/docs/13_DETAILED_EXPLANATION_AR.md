# الشرح المصري التفصيلي — Stage 9 Architecture Validation

## أولًا: إيه معنى Validation فعلًا؟
يا بشمهندس، أول ثماني مراحل كنا بنبني ونراجع **تصميم** Globiq: الدومين، الصلاحيات، API Contracts، اختيار معماري مرشح، ثم سيناريوهات الفشل. في Stage 9 ماينفعش نعدّ الكلام المتوثق اختبارات ناجحة. لازم نفرّق بين ثلاثة مستويات:

1. **Contract validation:** هل الـJSON مثالًا مطابق للـSchema؟ وهل نقدر نمنع ظهور حقل محمي في تمثيل Viewer؟
2. **Reference experiment:** هل أقدر أنفّذ منطقًا صغيرًا Synthetic يرفض Reviewer هي نفسها Maker؟ وهل Retry بنفس المفتاح تعمل أثرًا واحدًا؟
3. **Real product integration validation:** هل كود Globiq الحقيقي مع قاعدة البيانات والمصادقة والـWorkers والـStorage بيعمل ده فعلًا تحت الفشل والتزامن؟

اللي اتنفذ هنا: المستويان الأول والتاني بصورة محدودة، والمستوى الثالث **لسه مش متاح**. ده مش فشل للمشروع؛ ده تصنيف أمين للأدلة يمنعنا نبدأ تنفيذ قرارات عالية الخطورة على أساس نجاح Simulation فقط.

## ثانيًا: راجعنا إيه من الكود الحقيقي؟
عبر GitHub المتصل راجعنا `globiqq/globiq-platform` على `main` عند tree SHA `a5a6f8caef088f29b29d09f69c780457b4127505`. داخل `apps` لقينا README/Scaffold، ومفيش Backend API أو Web App runnable على الفرع ده. وبعدها راجعنا الفرع التاني الموجود `chore/repository-foundation-v0.2` ولقيّنا نفس نمط الـScaffold. ما نقدرش ننفي وجود كود محلي غير مرفوع على أجهزة الفريق. لكنه معناه إننا **مينفعش نحسب 80 Test من Stage8 Pass على تطبيق غير موجود في المصدر المتاح**.

## ثالثًا: نتائجنا التنفيذية الحقيقية
شغّلنا `pytest` على مصدر Stage6 المنسوخ حرفيًا: 13 JSON Schema مع 13 Synthetic Fixtures. واستخدمنا JSON Schema Draft 2020-12 وRegistry محلية للـRefs النسبية، واختبرنا حقول Viewer الممنوعة و`approved` في AI Payload و`verified_supplier=true` في Mock Catalog. بالإضافة لكده جهّزنا FastAPI Reference API صغيرة وSQLite Reference Model لتجربة سلوك الأمان والتزامن. الإجمالي **72 Pass و1 XFAIL مقصود**. معنى XFAIL هنا إن اختبارًا بيحاول يثبت صلاحية Reviewer بالـSchema فقط؛ الفرضية دي لا يمكن إثباتها بالـSchema، وده سبب مهم لإلزام الـBackend Guard.

## رابعًا: التجربة الأمنية الأهم — Maker/Checker
Invoice v1 رفعها وأعدّها PERSON-A، ومراجعها المفترضة PERSON-R. المرجع التجريبي رفض لما شخص هو نفسه Maker حاول يعتمد، ورفض لما استخدم حساب ثاني مربوط بنفس الشخص، ورفض مستخدم من منظمة أخرى، ورفض Admin Only. وسمح للمراجع المستقل بعد فحص الدور والحقوق والنسخة. وفيه اختبار لـProvenance Revision يمنع اعتماد مبني على صورة قديمة.

**الحد:** النموذج مبسّط؛ فيه Maker واحد لكل نسخة تقريبًا، والدور مخزن كحقل واحد، بينما D1 الحقيقية فيها فصل Admin Grant عن OperationalRole وقوائم Makers متعددة، ومسارات Recovery أكثر تعقيدًا. إذن نتيجة الاختبار ليست شهادة إن تصميم D1 بالكامل اتنفذ.

## خامسًا: السيناريو اللي كنا خايفين منه — Timeout بعد Commit
عملنا عملية Compare Synthetic لها Idempotency Key وIntent. أول طلب ينشئ Comparison Run، وإعادة نفس المفتاح ونفس Payload ترجع نفس المرجع بدون أثر مكرر. نفس المفتاح مع Payload أخرى يطلع Conflict. وجربنا خمسة Threads بنفس المفتاح؛ في النموذج المحلي طلعت Comparison واحدة.

والأهم: لو ظهر Hold أو تم سحب Right **بعد** أول طلب، إعادة استخدام المفتاح لا تمنح المستخدم سلطة استخدام نتيجة قديمة وكأن حقوقه ما اتغيرتش. دي تجربة منطقية ضرورية، لكنها مش دليل Exactly-once بين خدمات موزعة.

## سادسًا: Invoice v2
لما نزلت نسخة جديدة من الفاتورة، مقارنة Invoice v1 السابقة بقت `STALE` مع الاحتفاظ بـOutcome التاريخية. النسخة الجديدة لم ترث Review، ورفضنا تشغيل Comparison جديدة على Link قديمة تخص v1. ده يختبر جزءًا أساسيًا من D1.22 وStage4، لكن نسخة Product الحقيقية تحتاج Transaction/Database Integration Tests منفصلة.

## سابعًا: AI/OCR Worker
اختبرنا Contract Shape للـAI، والـReference Job تخزنت في SQLite ونجت من إعادة فتح الاتصال بعد توقفها. اتأكدنا إن Result متكررة لا تضيف FieldCandidate مكررة، وإن Response تحمل Document/Digest مختلف تُرفض. لكن ما شغّلناش OCR Provider، وما عملناش اختبار Worker Crash بعد Outbox Publish أو Broker Redelivery أو Provider 429. وبالتالي Outbox وCelery ما اتقارنوش عمليًا، ومفيش ادعاء باختيار Queue.

## ثامنًا: Object Storage والـBackup
جرّبنا Mock Blob صغيرة ببايتات Synthetic، وأثبتنا في المرجع رفض جهة من شركة أخرى، ورفض حق قراءة مسحوب، واكتشاف اختلاف Checksum. وعملنا SQLite Snapshot Restore بسيط راجع Audit وInvoice/Packing List وComparison Outcome. ده **مش** اختبارًا على S3 أو Presigned URLs، ومش استرجاعًا متكاملًا لملفات PDF وPostgreSQL والـHolds والـWorkers. ده Evidence صغيرة تخبرنا إيه اللي نختبره، ولا تمنح تصريح Recovery حقيقي.

## تاسعًا: Django vs FastAPI — هل حسمناها؟
لأ. FastAPI موجودة في بيئة الاختبار وجربنا TestClient Reference API. Django/DRF مش متاحة، ودي ليست مقارنة عادلة. بعدل التوصية السابقة: **Django+DRF تظل Leading Candidate، وFastAPI تظل Challenger** حتى نعمل نفس Use Case ونفس الـDatabase ونفس اختبارات الأمان في الاتنين، ونقيس جودة التطوير وسهولة الصيانة وزمن التنفيذ.

كذلك PostgreSQL مرشحة بقوة لتشابك الـDocument Versions والـReviews والـAudit، لكن SQLite لا تثبت PostgreSQL RLS أو Tenant Isolation عبر Connection Pooling. وثائق PostgreSQL نفسها بتحذر من حالات تجاوز RLS بواسطة Superuser و`BYPASSRLS` وبعض أوضاع مالك الجدول؛ فلازم نختبر هوية DB المستخدمة في التشغيل.

## عاشرًا: هل Stage9 انتهت ولا لأ؟
**انتهى إعداد حزمة تحقق فعلية جزئية، وليس اعتماد Stage9 كـValidated Architecture.** كل التسع Spikes احتفظت بحالة Partial أو Blocked، وكل الـ80 اختبار من Stage8 مازالت `NOT_EXECUTED_ON_GLOBIQ_BACKEND`. أقدر أجهز Stage10 كـProposed ADR Baseline بالتزامن مع تجهيز بيئة اختبار الفريق، لكن ما أقدرش أقول إننا قفلنا بوابة Architecture Validation من غير ما نختبر Backend فعلية.

## حادي عشر: هيحتاج منك قرار قوي إمتى؟
طالما شغالين Synthetic، نقدر نبني Experiments من غير ما نغيّر نطاق المنتج. لكن قبل اعتماد Real Customer Pilot محتاجين حقوق المستندات والـProviders والاحتفاظ والـReviewer Confidentiality. وقبل اعتماد الـOperations لازم اختيار أهداف SLO/RPO/RTO مقابل تكلفة. وكمان الـFinding Closure وComparison Rule Publishing محتاجين صاحب سلطة تجارية مؤهلة، مش اختيار تقني مني.

## ثاني عشر: ترتيب التنفيذ للفريق
أنت/Backend وAya يبدأوا بعمل Synthetic Vertical Slice حقيقي في المرشحين ويطبقوا عليه نفس اختبارات الـMaker/Checker/Hold/Viewer. بعد كده PostgreSQL وPrivate Object Storage وJobs مع Ragab/Samar. Mostafa يستهلك DTOs بتفرق بين PENDING/UNKNOWN/STALE/HELD بدون كشف تفاصيل Viewer. Aya تسجل Outcome وLogs وأدلة التشغيل وتعيد الاختبارات بعد الإصلاح. Samar تنفذ Restore Drill وتحمي الأسرار. وبعد ظهور نتائج حقيقية نعيد تقييم قرارات Stage7 وStage8 ونقرر ما يمكن اعتماده في Stage10.

**النتيجة:** اتجنبنا أهم خطأ ممكن يحصل: نسمي Simulation نجاحًا للـBackend. عملنا اختبارات مفيدة يمكن إعادة تشغيلها، وعرفنا بالضبط إيه اللي باقي لإغلاق القرار المعماري بصورة سليمة.
