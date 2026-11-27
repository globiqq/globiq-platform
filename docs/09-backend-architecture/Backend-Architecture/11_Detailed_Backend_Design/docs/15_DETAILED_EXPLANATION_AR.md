# 15 — شرح Stage11 بالتفصيل يا بشمهندس

## يعني إيه Detailed Backend Design؟
بعد Stages 4–10 فهمنا المعنى التجاري والـDomain وحدود الـModules والعقود والبنية المرشحة والـSecurity ومعانا Evidence جزئية. Stage11 بتنزل مستوى أدق: *فين بنحط القاعدة؟ ما مدخلاتها؟ إزاي تتراجع عند الـCommit؟ ما شكل البيانات؟ إيه اللي يتخزن؟ وما شكل الفشل؟* من غير ما نغلط ونقول إن التقنية اتثبتت.

## القرار 1 — تقسيم النظام طبقات، مش خدمات كتير
عندنا 12 Logical Module من Stage5. رشحت لها Domain/Application/Infrastructure/Transport layers. الـDomain فيها معاني Review/Link/Comparison مستقلة عن Django وFastAPI. الـApplication تنسق عمليات وتطلب فحص الصلاحيات. الـInfrastructure تتعامل مع PostgreSQL/Object Storage/Worker حسب اختيار الـAdapter بعد الاختبارات. الـTransport تعرض HTTP DTOs فقط. كده تغيير Framework مش لازم يغير كل قواعد التجارة.

## القرار 2 — من 36 Entity إلى Persistence Strategy
الـ36 مفهوم مش معناهم 36 جدول. مثلًا EvidenceLocator ممكن Value Object، وTradeFlowObservation تفضل عند AI/Data، وComparisonReliance نشتقها من Reviews/Holds/Version بدل عمود `verified`. جهزت Registry مفصلة وPostgreSQL SQL Candidate بجداول وعلاقات وConstraints. بس ما نفذتش Migration ولا اختبرت RLS.

## القرار 3 — من 41 Operation إلى أمان وعقود فعلية
ربطت كل عملية بـOwner ومجموعة Guards ومسار HTTP مرشح أو Internal Port. `RecordRequiredDecisionAudit` وظيفة داخلية مش Endpoint للمستخدم. `SubmitExtractionResult` خدمة Worker مخوّلة وليست UI. `RecordFindingDisposition` محجوبة لأن سلطة الإغلاق مش معتمدة. ده بيحمينا من إن مجرد كتابة Route يفتح صلاحية تجارية من غير قصد.

## القرار 4 — الصلاحيات في وقت التنفيذ
لو Reviewer فتحت شاشة الفاتورة وهي مسموح لها تراجع، ثم ظهرت Maker Provenance جديدة أو حصل Hold أو دورها اتسحب، الضغط على Approve لازم يفشل. لازم الـBackend تفحص الهوية وMembership والصلاحية وRights وMakerSet وHold وRevision وقت المعاملة. الـFrontend ما تبعتش `role=reviewer` ونتعامل معاها كحقيقة.

## القرار 5 — سلامة التاريخ
Invoice v1 وv2 مختلفتين حتى لو الاسم واحد. Approval على v1 لا تنتقل لـv2. الـAI ترجع FieldCandidate، والإنسان المستقل يثبت ReviewEvent، والرابط يتأكد بإصدارين ونطاق Lot/Line، وبعدها طلب مقارنة صريح وقاعدة مؤهلة. لو الـInvoice اتغيرت أو Hold ظهرت، التاريخ محفوظ لكن صلاحية الاعتماد الحالي تتغير. `Outcome` و`Freshness` و`Reliance` مش حقل واحد.

## القرار 6 — بيانات الـPDF والـAI Worker
رشحت تخزين ملفات المصدر في Private Object Storage ورقم Digest ثابت لكل إصدار، والـDomain Records في PostgreSQL Candidate. OCR تحصل كـDurable Job فيها Attempt ID وVersion Digest وRetries آمنة. لو الشبكة قطعت ما ننشئش معالجة مكررة من غير Reconciliation. الـAI لا تقرر Review أو Compliance.

## القرار 7 — Audit وIdempotency
لو Compare اتنفذت لكن الـResponse ضاعت، تكرار نفس Intent لازم يرجع نفس النتيجة أو `UNKNOWN` مؤقتًا، مش ينشئ Compare ثانية. لكن لو المستخدم فقد صلاحية القراءة، ما نرجعش تفاصيل قديمة بس لأنه معاه Key. لكل قرار حساس Audit minimal تتسجل في نفس المعاملة، وبدون Raw Invoice أو Secrets.

## القرار 8 — التصفح التخييلي مستقل
الـMarketplace عبارة عن بيانات Fictional Demo قابلة للتصفح فقط، مش شركات حقيقية أو طلبات بيع. AI/Data تملك البيانات الأصلية وتحويلاتها، والـBackend تراجع حقوق النشر وتعرض Release تخيلية بعد التأهيل. ممنوع نربط إنشاء Trade Case بمسار Marketplace إجباري.

## القرار 9 — الصلاحيات المؤجلة بوضوح
لأننا عايزين نشتغل بسرعة، ما وقفناش على كل تعديل تقني. لكن ما اخترعناش حق إغلاق Finding ولا اعتماد Rule جديدة، ولا فتح Real Customer Documents، ولا تنفيذ Emergency Recovery. كل دول Gate بOwner ومسار إثبات.

## القرار 10 — الاختبار قبل تثبيت الـStack
المصادر تثبت أن Stage9 شغلت 72 اختبار Reference و1 XFAIL متوقع، لكنها لم تختبر Backend حقيقية. وبالتالي Django/DRF ما زالت Lead Candidate وFastAPI Challenger، PostgreSQL Candidate وObject Storage وOutbox Candidate؛ لا Provider ولا Broker ولا RTO/RPO رقمية معتمدة. Stage11 جهزت شكل الاختبارات فقط. وقت تنفيذ Stage12 لازم نطلع Evidence حقيقية على PostgreSQL وعلى الكود قبل أي Final ADR.

## مثال واحد يربط المرحلة كلها
مستخدم Contributor مخوّل رفع Invoice v1 وPacking List v1 داخل TradeCase، وتم حفظ نسخ محمية ومراجعة مصدرها. الـAI ترجع 100 carton مقابل 110 كـCandidates مع مصدر أو UNAVAILABLE؛ Reviewer مستقلة تثبت الحقول، ثم تؤكد Link عن LOT-A؛ بعدها Contributor يطلب Compare صراحةً، فتخرج Potential Discrepancy وفinding مبدئية إن القاعدة مؤهلة. لما تظهر Invoice v2 يظل القديم تاريخيًا لكنه STALE. ولو ظهر دليل أن Reviewer كانت Maker، تفعّل Hold على الاعتماد الحالي وتُراجع بأدلة مستقلة. إغلاق Finding لا يغير نتيجة C1 ومش متاح أصلاً دون سلطة معتمدة.

## إيه اللي اتنجز وإيه اللي ما اتنجزش؟
**اتنجز تصميميًا:** Modules/Ports، 41 Operation mappings، 36 Entity strategies، 32 Invariant enforcement mappings، Candidate SQL وAPI Draft، Transactions/State Machines، Worker/Storage/Audit contracts، Test Plan وحزمة Stage12 Handoff.

**ما اتنجزش عمليًا:** API شغالة، Migrations على PostgreSQL، Framework A/B، RLS، اختبار ملفات فعلية أو DR، قياسات SLO/Cost، موافقة Customer Rights أو إطلاق Production. ده متعمد لأن الاعتماد قبل الدليل هيعرّض Globiq لمخاطر كبيرة.
