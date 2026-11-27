# 16 — ملخص Stage 7 في دقيقتين

| رقم | القرار المرشح | ليه؟ | الحالة |
|---|---|---|---|
| 01 | **Modular Monolith** بدل Microservices | فريق صغير وحاجة قوية لاتساق المراجعات والصلاحيات | RECOMMENDED |
| 02 | **12 Logical Modules ≠ 12 Services** | نحافظ على ملكية كل قرار من غير تشغيل موزّع معقد | RECOMMENDED |
| 03 | **Django/DRF هو المرشح الأول + FastAPI منافس** | مقارنة قبل تثبيت إطار العمل | SPIKE REQUIRED |
| 04 | **PostgreSQL** لبيانات الـDomain | إصدارات ومراجع وروابط وTransactions وعزل Tenant | RECOMMENDED |
| 05 | **Private Object Storage** للمستندات | نمنع كشف الملفات ونحفظ Metadata في الـDB | RECOMMENDED |
| 06 | **HTTPS/JSON للـWeb وInternal Ports للموديولات** | واجهات واضحة وقابلة للاختبار؛ FE لا تتصل مباشرة بالـAI | RECOMMENDED |
| 07 | **Async document processing مع Jobs قابلة للاسترجاع** | الـOCR لا تعطل الـAPI ولا تزوّر حالة الاكتمال | CONDITIONAL |
| 08 | **DB Outbox أول Spike؛ Broker عند وجود دليل** | لا نضيف Redis/Rabbit/Kafka بلا حاجة | SPIKE REQUIRED |
| 09 | **Auth/Authorization متعددة الطبقات** | Role/tenant/resource/rights/hold عند التنفيذ؛ Viewer ملخص فقط | ALIGNED WITH D1 |
| 10 | **Rules حتمية وVersioned** | الـAI تقدم اقتراحات لا حكم مطابقة تجارية شامل | RECOMMENDED |
| 11 | **لا Search / Cache عامة / Kubernetes الآن** | خارج النطاق أو بلا قياسات تدعم التكلفة | DEFERRED |
| 12 | **No Cloud/price/SLO freeze yet** | أحجام العمل وحقوق البيانات لم تتحقق بعد | DEFERRED |

**الحسم اليوم تصميمي/مرشح، مش اعتماد Founder نهائي على Stack أو Production.**
