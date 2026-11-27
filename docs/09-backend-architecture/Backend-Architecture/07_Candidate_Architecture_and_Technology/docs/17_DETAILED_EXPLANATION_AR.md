# 17 — شرح هندسي تفصيلي بالعربي: Stage 7 خطوة بخطوة

## قبل التكنولوجيا: إيه السؤال الحقيقي؟
في المراحل السابقة عملنا Domain صحيح نسبيًا: المستند مش نفس إصداره، والـReview مش نفس الـLink، ونتيجة المقارنة مش نفس الـFinding ولا حتى أهلية الاعتماد الحالية. وفي Stage 5 قسمنا السلوك إلى 12 **Logical Responsibility**، وStage 6 وثقنا 41 **Logical Operation** عبر 16 Seam. مرحلة Stage 7 مش بنقول فيها «كل Module تبقى Service»؛ بنسأل: **أقل بنية تشغيلية تحافظ على القواعد، وتقدر تتغير مع الأدلة الجديدة، وتبقى تكلفة إدارتها معقولة؟**

## القرار 1 — إيه شكل الـBackend ككل؟
**ترشيحي Modular Monolith (Core) بدل 12 Microservices.** الـMonolith هنا مش معناها ملف كبير أو `views.py` فيها كل منطق الشركة. معناها نشر Backend أساسي واحد، بداخله Modules واضحة الـContracts والـState Owners. BE-M06 هي صاحبة مراجعات البشر، BE-M07 روابط الإصدارات، BE-M08 نتائج القواعد، BE-M10 الـHolds، BE-M02 الصلاحيات. تدخل الموديولات على بعضها من خلال Application Ports، مش كل واحدة تعدّل جدول الثانية عشوائيًا.

**المكسب:** لو Reviewer حاولت تعتمد إصدارًا جهزته، نقدر نتحقق داخل Trusted Backend من الهوية والـVersion والـHold، ونحفظ قرارًا وسجل Audit في Boundary متسق بدل ما نحتاج Distributed Transaction بين خدمات كثيرة. **الثمن:** لو حدود Modules مش متضبطة هيتحول لكتلة كود؛ لذلك محتاجين Import/Fitness Tests وReview من الفريق. **إمتى نغير؟** لو فريق منفصل بقي يملك Deployment مستقل، أو معالجة OCR بتخنق الـAPI فعلًا، أو فيه شرط أمني/تنظيمي لعزل الخدمة.

## القرار 2 — Backend Framework: Django ولا FastAPI؟
**Django + DRF عندي المرشح الأول، مش القرار النهائي.** السبب: Globiq عندها أذونات وحالات ومراجعات وبيانات علائقية وMigrations. Django بتوفر أدوات جاهزة تساعدنا نبني مسؤوليات دي أسرع، لكن **مش** فيها Permission جاهزة تحل Maker–Checker وحقوق المصدر. لازم Domain Authorization صريحة. **FastAPI** منافس قوي خصوصًا في تصميم HTTP APIs وPython type models وAI integration، لكنه يتطلب تجميع مزيد من القطع حول الهوية والإدارة والمهاجرات حسب الاختيارات. **NestJS** يبقى مرشحًا إذا خبرة الفريق TypeScript أقوى، ومفيش سبب نقول لأ على أساس الموضة. الاختيار الجاد: نعمل نفس Mini Vertical Slice في Django وFastAPI، ونقيس جودة الكود، وسهولة كتابة اختبارات ثغرات الصلاحيات، وتكلفة التشغيل والـMigrations. مش هنختار على أساس Benchmark HTTP سطحي؛ معظم رحلة Globiq الحاسمة فيها Database وحقوق ومراجعة بشرية وOCR خارجية.

## القرار 3 — Database: ليه PostgreSQL؟
عندنا روابط كثيرة تحتاج اتساقًا: `User→Membership→TradeCase→Document→DocumentVersion→ReviewEvent→Link→ComparisonRun→Finding`. وكمان لدينا Audit، Hold، Idempotency، RuleVersion. PostgreSQL مناسبة جدًا لهذا النوع بسبب Relations وConstraints وTransactions. لكن **PostgreSQL لوحدها لا تمنع Cross-Tenant Leak**: لو Query نسيت `tenant_id` أو أرجعت حقولًا حساسة، DB مش هتعرف حق الـViewer الدقيق إلا لو صممنا السياسة. نطبق Tenant Scope في Backend، ونختبر RLS كطبقة حماية زيادة بعد التأكد من Pooling وPrivileges وتغيير Session Context، مش نعتمد عليها وحدها. اختيارات Multi-Database per Tenant أو Mongo primary ما لهاش تبرير واضح حاليًا.

## القرار 4 — Documents: ليه نفرّق بين DB وFile Storage؟
الفاتورة PDF الأصلية مالهاش مكان داخل Audit Logs أو DTO عامة. هنخزن **metadata/IDs/Hashes/Version/Access Decisions** في DB و**الملف الأصلي المشفر** في Object Storage خاصة خلف Adapter. `Upload Success` يختلف عن `Version Activated`: لازم نفحص الحجم والنوع والسلامة وحقوق المعالجة وHash/Binding، وما نبعتش للـAI مستند غير مصرح بمعالجته. روابط الـPresigned URL ممكن تفضل صالحة حتى انتهاء صلاحيتها؛ مش هنعتمد على «سحب Role فورًا = سحب URL صدرت بالفعل». هنقارن Backend Proxy قصيرة العمر مع signed link بضوابط قوية، ونختار بعد اختبار أمان.

## القرار 5 — API: REST ولا حاجة أعقد؟
واجهة ويب Globiq محتاجة Commands (أنشئ Case / ارفع Version / اطلب Compare) وQueries (اعرض Summary / Details). **HTTPS JSON مع توثيق OpenAPI وترقيم للعقود** خيار بسيط للتعامل مع الـFrontend. لكنه *Candidate Transport*؛ Stage6 هي المرجع لمعنى كل Operation. داخل الـBackend الأساسي نستخدم In-Process Ports علشان منضطرش نعمل HTTP بين كل Module وModule. **41 عملية منطقية لا تعني 41 Endpoint**. الـViewer DTO منفصل تمامًا عن تفاصيل المقارنة، ودا يتحقق في Backend قبل إرسال Response. ممنوع الاعتماد على إخفاء بيانات بـCSS.

## القرار 6 — الـAI Worker وإزاي نتعامل مع فشله؟
OCR معالجة ممكن تكون طويلة، باهظة، أو تتعطل بسبب API Provider. مينفعش HTTP Request التي بدأ بها المستخدم تفضل حابسة كل ده أو تعتبر Timeout فشلًا مؤكدًا بينما Job نجحت. هنصمم ProcessingIntent/Attempt بمراجع غير قابلة للخلط. لما يعمل Contributor Upload، الـBackend تسجل إصدارًا مؤهلًا وJob intent متسقة، والـWorker تقرأ Scoped Source وتطلع **Candidates فقط**. رد الموديل حتى لو Confidence عالية لا يتحول Review APPROVED. كل محاولة مربوطة بـ`document_version_id + attempt_id + pipeline_version + input_digest`، والتكرار يتعامل معه Idempotency.

### هل نحتاج RabbitMQ/Redis من أول يوم؟
**مش تلقائيًا.** اختيار منخفض التعقيد كـSpike هو `PostgreSQL transactional outbox + bounded polling worker/lease`. الفكرة إن Commit للـDomain State وJob Intent يتم بشكل متسق، والـDispatcher يرسل Job بعد ذلك. لو بنقيس Queue Backlog كبير أو Worker منفصلة محتاجة Retry/Throughput أقوى، نجرب Celery + Broker أو Managed Queue. إرسال Queue message من غير Outbox بعد Commit ممكن يفقد الحدث إذا الشبكة قطعت؛ `transaction.on_commit` وحده مش بديل مضمون عن Dispatch دائم. وكل Broker قابل لإعادة التسليم؛ **Exactly-once Business Effect** يتحقق بالـIdempotency في المستهلك، مش وعد من الـMessage Broker.

## القرار 7 — مين مسؤول عن Authentication والـAuthorization؟
Authentication بتثبت إن الحساب عندنا، لكن لا تثبت إن الشخص له حق يقرأ ملف مورد، ولا حتى إن الشركة سمحت له بالمشاركة في هذه الشحنة. هنستخدم Session Auth آمنة للـWeb كـCandidate أولي ونراجع حاجة OIDC/SSO لاحقًا وفق العميل. في كل Action لازم نتحقق من `ACTIVE Membership + Operational Role + Resource + Purpose + Data Rights + Version + Maker–Checker + Current Hold`. الـAdmin Grant منفصلة عن Role التشغيلية. عشان كده User/Admin يظهر له حق دعوة عضو، لكنه لا يحصل تلقائيًا على فاتورة أو يرفع Hold. الـViewer يقرأ **Lifecycle Summary مؤهلة فقط**؛ ممنوع Outcome، وFinding Counts، والكميات والأسعار. ده ضد مخاطر BOLA/BOPLA الموثقة من OWASP.

## القرار 8 — لو Invoice v2 وصلت بعد ما قارنا v1؟
ما نستبدلش الـv1 ولا الـReview/Link القديمة. نخزن Version جديدة بمعرف مختلف وChecksum جديد، ونتائج مقارنات معتمدة على النسخة القديمة تتحول إلى `STALE` في محور Freshness، مع بقاء Outcome التاريخية كما هي. تغيير البيانات لا يطلق Auto Re-check. فقط Contributor/Reviewer مخوّل بعد Review & Link جديدة مؤهلة يقدر يطلب Re-check صريحة جديدة. ولو ظهرت مشكلة Maker متأخرة، قد يكون Outcome `MATCHED` تاريخيًا، Freshness `CURRENT` للإصدارات القديمة، لكن **Reliance `HELD`** — الثلاث حالات مش تناقض؛ كل واحدة بتجاوب سؤال مختلف.

## القرار 9 — قواعد المقارنة والـFindings
مش هنركب Rule Engine ضخمة ولا ندي نموذج لغة قرار «الشحنة مستوفية للجمارك». هنكتب قواعد Deterministic وقابلة للاختبار ومحددة Version/Fields/Scope/Unit/Exceptions ونحتفظ بمصدر صلاحية كل قاعدة. **الجهة اللي توافق على Publishing القاعدة لسه غير محددة.** وكمان دور إغلاق Finding لم يُعتمد؛ هنقفل Mutation لحد قرار مختص. هل ممكن نعرض Demo على Synthetic Data؟ أيوه بعلامة واضحة، وممنوع نخلط ده بمصداقية قانونية أو بنك أو جمارك.

## القرار 10 — Marketplace
مجرد Browse-Only لبطاقات خيالية، ونسخة Release مؤهلة قبل العرض. حاليًا مفيش Search ولا Orders ولا Supplier Verification ولا Chatbot. لو بطاقة Demo معمولها Manual Mock، ما ننسبهاش لبيانات Trade Flows حقيقية. ولو كانت مبنية على Trade Flows، لازم Dataset Provenance وRights وتأهيل Labeling. فصل Marketplace عن Documents يمنع ما يسحبش مورد خيالي إلى Trade Case على إنه شركة حقيقية مسجلة.

## القرار 11 — Cache, Graph DB, Kafka, Kubernetes, Multi-region
كل دي أدوات لها سياق، لكن ما عندناش قياس أو متطلبات تبررها في أول Synthetic MVP. لو دخلوا بدري هيزودوا سطح الثغرات وتكلفة التشغيل. نبدأ بأبسط Infrastructure قابلة للقياس وإعادة البناء مع Logs/Traces ونسخ احتياطية واختبار استرجاع. نعيد التقييم عند وجود bottleneck أو Requirement موثق.

## القرار 12 — إيه اللي لسه مش معروف؟
لا نعرف أرقام المستخدمين المتزامنين ولا عدد الصفحات لكل Invoice ولا تكلفة OCR الفعلية ولا Data Residency ولا Recovery RTO/RPO ولا خبرة الفريق المقارنة في Frameworks. لذلك **مش هديك أسعار شهرية مفبركة ولا أرقام latency وSLA اخترعناها**. عندنا 9 Spikes نعرف منها الحقيقة؛ قبل Stage10 لازم P0 Security/Integrity تمر على كود حقيقي. وشغلنا لسه Synthetic-first ولا يشمل معالجة مستندات عميل حقيقي عند Provider خارجي من غير موافقات حقوقه.

## الخلاصة الهندسية
أنسب اتجاه لـGlobiq الآن: **Modular Monolith تحافظ على القرارات والـAudit بصورة صحيحة، PostgreSQL كمرشح قوي لطبقة البيانات، Private Object Storage للمستندات، HTTP/JSON على الحافة، وعزل OCR ضمن Worker قابلة للتكرار والاسترجاع عند الحاجة.** نثبت Django/DRF أو FastAPI بعد Spike فعلية ونراجع صلاحيات البيانات الواقعية مع أصحاب الحق قبل أي Production/Pilot.

## الخطوة التالية — Stage 8
نحوّل هذه الاختيارات المرشحة إلى **Failure Models، Retry/Deadline Budgets، Security Controls، Observability، Backup/Restore، Runbooks وTest Evidence**. Stage9 تختبر المرشح، Stage10 يوثق ADRs بعد الموافقات. Stage11 يصمم الجداول والEndpoints الفعلية، Stage12 يجهز خطة التنفيذ والتسليم.
