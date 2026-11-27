# Globiq Backend — Final Implementation Plan | شرح تنفيذي سريع

يا بشمهندس، دي **الخطة النهائية من ناحية التوثيق والتجميع، ولسه تحت مراجعتك للاعتماد**. نطاقها هو **Backend فقط**: قواعد Domain، APIs، Postgres، User/Organization، مستندات Invoice/PL، Review/Link/Compare، Audit/Holds، معالجة AI من ناحية التكامل، وتخزين الملفات، وكتالوج Browse-only وBackend CI/QA. لا نطور واجهات FE ولا ندرب نموذج AI داخل الخطة.

## هنبدأ التنفيذ إزاي بعد اعتماد الخطة؟
1. **M0**: نثبت Sources والـSHA والـDecision Status، ونضبط الـRepository وقواعد المراجعة وبيئة الاختبارات والـSynthetic Fixtures.
2. **M1**: نعمل مقارنة عادلة بين Django/DRF وFastAPI بنفس حالات اختبار الأمان، ثم يتم تسجيل قرار Framework بمراجعته البشرية.
3. **M2**: نبني أساس PostgreSQL على DB تجريبية فعلية مع User/Org/Authorization/Audit ونختبر Tenant Isolation والتزامن.
4. **M3**: ننجز أول رحلة Synthetic Invoice ↔ Packing List محمية: Case → DocumentVersion → MockCandidate → Review مستقلة → Link → Compare → Viewer/Audit. أي Guard غير جاهز يخلّي التأثير المحمي مقفول.
5. **M4/M5**: Version 2 وStale/Hold/Retry وAI Jobs وPrivate Storage وMarketplace Synthetic Browse-Only؛ نراعي الاستقلال بين الـMarketplace والـTrade Case.
6. **M6**: نختبر الـP0 Security والـRecovery والأداء على المنتج نفسه، مش Reference Prototype.
7. **M7**: نجمع الأدلة ونفتح قرارات ADR المؤهلة فقط، ثم يكون قرار عرض Synthetic Demo مستقل وموقعًا.

## الخطة بالأرقام
**53** Work Package على المسار، **9** Policy-Gated، **134** Dependency (124+10)، **16** Quality Gate، **103** اختبار Stage11 مخطط، **24** اختبار Governance مخطط. التتبع إلى الـArchitecture: 41 Operation، 32 Invariant، 12 Module، 16 Seam، 11 ADR. الأرقام دي **خاصة بالتخطيط**، ولا تعني تنفيذ المنتج أو اجتياز الاختبارات.

## أدوار القيادة
إنت المسؤول عن الأولويات وحدود التغيير واعتماد الـPR والقرارات المؤثرة. Claude Code تُنفذ أجزاء صغيرة بعد تحديد Task Packet وحالة المصدر، وتبلغ بما اختبرته فعلًا. آية/QA تراجع الأدلة، ومراجع بشري مستقل يراجع التغييرات الحساسة. رجَب يقدم AI candidate contract/fixtures، مصطفى يستهلك API عبر عقد متفق عليه، وسمر تساعد في Backend CI/DB/Infra. **ولا واحدة من دول تعني تكليفًا موقعًا للشخص من غير تأكيد.**

## إيه اللي لسه مفتوح؟
اختيار Django مقابل FastAPI، تأهيل Postgres/RLS، نتائج Stage9 Runtime، صلاحيات حقيقية لبعض العمليات، حقوق الملفات والبيانات، نشر قواعد التجارة، إغلاق Findings، إنقاذ آخر Admin، وبعض التشغيل والتكلفة. الافتراضي لأي حق مش مؤهل = **BLOCKED/DEFAULT DENY**.

## إيه اللي تستلمه؟
ملف ZIP واحد فيه الحزم الثلاث الأصلية **من غير تغيير** + Plan موحدة + Milestones + 62 Task Packet + Ready/Done/Agent/Quality + Risk/No-Go/Approval Ledgers + فحص آلي للسلامة. **مفيش حاجة اتكتبت أو اترفعت على GitHub، ولا Coding Agent اشتغلت**.
