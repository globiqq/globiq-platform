# SD07-FL-02 — AI advisory & untrusted document boundary
**Status: Exploratory · Not selected runtime components · Not approved for build.**

## السؤال الذي يجيب عنه
AI advisory & untrusted document boundary.

## Participants, input and trust edges
الرسم يعبر عن مفاهيم ومناطق ثقة من SD-02/SD-04/SD-05، وليس قائمة Microservices أو Vendor APIs موجودة. العقد الخارجية قد تكون مصدر ادعاء لا جهة معتمدة.

## شرح الـFlow خطوة بخطوة
الملف قابل للاستخدام فقط عند وجود حق مناسب، لكنه يظل مصدر تعليمات غير موثوق. الـModel لا يستطيع تأليف سياسة صلاحيات أو تنفيذ Tool Action. النتيجة تمر بفحص بنيوي وتفسير المصدر، وأي إجراء ذو أثر تجاري ينتقل إلى قرار بشري/سلطة مؤهلة خارج الـAI.

## Failure and unknown paths
أي `No/Unknown/Denied` يظل حالته واضحة ويوقف الوصول/الإفصاح/الأثر غير المؤهل. لا يصبح `Passed` أو `Accepted` بلا اختبار مستقل.

## Evidence and test anchors
`SD07-TH-05/06/21;NT-07/08/19;UML-SQ-04`. حالات الاختبار والتقييم المستقل في `06_verification/`، والمخاطر في `02_threat_model/`؛ لا توجد بيانات عميل أو سياقات معتمدة تم اختبارها.

## Open questions / team review
تحديد صاحب الحق وسياق الولاية/العقد، وقواعد الاحتفاظ، والـIndependent Oracle، ومدى توفر أي Provider أو قنوات تكامل. مراجعة Engineer + Business competent owner قبل ترقية الحالة.
