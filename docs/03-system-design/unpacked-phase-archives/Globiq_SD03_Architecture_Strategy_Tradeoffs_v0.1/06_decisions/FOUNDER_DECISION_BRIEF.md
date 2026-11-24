# Founder decision brief — SD03
**Status:** `DRAFT / LANE A / RESEARCH ONLY / NO APPROVED ARCHITECTURE OR BUILD`  
**Version/date:** v0.1 / 2026-10-25  
**Baseline:** BA00–BA09 Conditional; SD00–SD02 derived studies; no new rights or business permissions.  
**Selected MVP, technology, service topology:** `NONE`.

## أصل رأيك
Microservices قد تنفع منصة كبيرة متعددة القدرات. **نعم من حيث المبدأ**، خصوصًا لو ثبت استقلال أحمال AI/Document Processing أو فرق الـProduct/Operations لاحقًا.

## ماذا أوصي اليوم؟
**وافق على دراسة O2 مع O3 كخيار مشروط**, وليس على بناء Full Microservices الآن. التصميم المنطقي المرحلي المحكم يمنحنا معظم فوائد فصل المسؤوليات منذ البداية؛ أما استقلال نشر الخدمات فيتحقق عندما نثبت حالة حاجة وليس بمجرد توقع النمو.

## ما الذي نحتاج قرارًا عليه لاحقًا؟
- اعتماد أول Scope تجاري في BA07 (من يملك القرار/rights) — منفصل عن الـArchitecture.
- اختيار أول data jurisdiction وقيود معالجة الوثائق وفترة الاحتفاظ بموافقة مختصين.
- حدود الاعتمادية والأداء والميزانية بعد دراسة actual/synthetic workload.
- إنشاء/اعتماد فصل Worker إذا نجحت مبررات resource isolation، مع إجراءات إعادة التفويض عند effect.

## قرار مطلوب لهذه المرحلة فقط
`APPROVE_SD03_EXPLORATION_DIRECTION (O2 baseline + O3 spike + O4 future candidate)` وليس `APPROVE_MICROSERVICES_FOR_BUILD`.
إذا أردت بدء full microservices مبكرًا، يجب أولًا إثبات ET-01/02/04/05/06/07 ومراجعة non-compensatory gates؛ لن ننفذ قرارًا غير مستند للأدلة.
