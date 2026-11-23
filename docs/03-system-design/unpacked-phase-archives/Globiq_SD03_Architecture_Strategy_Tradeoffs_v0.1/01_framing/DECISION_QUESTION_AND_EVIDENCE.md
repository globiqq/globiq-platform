# SD03 — Architecture Strategy: Decision Framing
**Status:** `DRAFT / LANE A / RESEARCH ONLY / NO APPROVED ARCHITECTURE OR BUILD`  
**Version/date:** v0.1 / 2026-10-25  
**Baseline:** BA00–BA09 Conditional; SD00–SD02 derived studies; no new rights or business permissions.  
**Selected MVP, technology, service topology:** `NONE`.

## 1. سؤال الدراسة
**ما شكل تنظيم ونشر البرمجيات الذي يحقق حماية حقوق البيانات، وتاريخ الأدلة، ووضوح التفويض، والحقيقة متعددة الحالات، واستقلال RJ-01/RJ-02، وتطور AI دون فرض عبء موزع غير مبرر على فريق المرحلة المبكرة؟**

## 2. ما نعرفه من المصادر (مضمون موروث وليس إثبات تشغيل)
- Discovery RJ-01 وRJ-02 مساران مستقلان؛ لا يلزم استخدام Marketplace أولًا.
- BA09-04: بدائل الأعمال SP-A (تحسين إجراءات دون برنامج)، SP-B (أداة مراجعة محدودة)، SP-C (تنسيق)، SP-D (توسيع الأدوات الموجودة)، SP-C+ (تعاون مخول) وSP-RJ01 (بحث اكتشاف مستقل). **لا بديل أعمال مختار**.
- BA09-06: يسمح بـProposed/Conditional UML/Design فقط دون اعتماد System Build؛ حقوق البيانات والتقييم وMVP غير مغلقة.
- BA09-05 HC-01…HC-12: حقوق الاستخدام/الإفصاح منفصلة عن الموافقة التجارية، التاريخ والنسخ مهمة، وحالة الإرسال تختلف عن الاستلام والموافقة.
- SD01: 12 Architecture Drivers (AD-01…12) و30 Scenario (`QAS-01…30`)؛ الستة QAS-25…30 أسئلة هندسية بلا targets مقاسة.
- SD02: 26 Conceptual Domain Concepts و10 Trust Boundary Candidates؛ لا تتحول تلقائيًا إلى جداول DB أو Services.

## 3. ما **ليس** لدينا بعد
مستخدم أول وبلد قانوني وقطاع وشكل اتفاق مختار؛ بيانات أحمال فعلية، حجم الملفات، نسب تزامن AI، تكلفة استضافة وحد أقصى ميزانية، RTO/RPO/SLO، حجم فريق On-call، خطط release متباعدة حقيقيًا، عمليات عميل AS-IS مؤكدة، صلاحيات مصدر البيانات، licensed feeds، AI accuracy/oracle. هذه ليست أرقامًا يجوز تخمينها في المقارنة.

## 4. نفصل بين ثلاث طبقات قرارات
1. **Business Intervention:** هل سنبني برنامجًا وما نطاقه (SP-A…)? يملكه صاحب العمل/التحقق.
2. **Logical Decomposition:** ما المسؤوليات المفاهيمية والـbounded contexts المرشحة؟ قابل للاستكشاف الآن.
3. **Deployment Decomposition:** هل الخدمة عملية مستقلة نشرًا وتشغيلًا وقاعدة بيانات؟ هذا قرار له شروط وتكلفة؛ ليس استنتاجًا من عدد concepts أو agents.

## 5. معيار الاستدلال
نعمل بـ `Constraint / Hypothesis / Unknown / Trade-off / Evidence needed / Review owner`. لا score نهائي ولا claim «scalable» بلا load/failure evidence؛ السلوك المسموح خارج نطاق صلاحيات AI حتى لو فصلناه لخدمة.
