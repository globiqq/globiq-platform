# Stage 6 — ملخص القرارات الهندسية في دقيقة

**حالة القرارات:** الاتجاهات التالية `RECOMMENDED/CONDITIONAL` وتعكس D1 المقبولة؛ لا تُعد اعتمادًا رسميًا لـREST أو Database أو نشر إنتاجي.

1. **Frontend ↔ Backend:** الـFrontend تطلب العمليات، والـBackend وحده يطبق الصلاحيات ويقرر حالة البيانات.
2. **AI ↔ Backend:** الـAI ترجع `FieldCandidates + Evidence`، ولا تعتمد مستندًا أو Link أو Comparison.
3. **نسخ المستندات:** كل Upload ينتج `DocumentVersion` مستقلة، وv2 لا ترث مراجعة v1.
4. **Review/Link:** Reviewer مستقلة تعتمد حقول إصدار محدد وتؤكد الرابط بنطاق Lot/Line/Shipment.
5. **Compare/Recheck:** لازم طلب صريح ومدخلات وقواعد مؤهلة؛ الخطأ/المجهول مش `MATCHED`.
6. **Viewer:** يشوف ملخص Lifecycle/Freshness مسموحًا فقط؛ تفاصيل Findings والـValues محجوبة.
7. **Holds:** إثبات تعارض مؤثر يمنع الاعتماد الحالي على النتائج التابعة، من غير تعديل نتيجتها التاريخية.
8. **Errors & retries:** لكل Action كود خطأ ومعنى، والـTimeout لا يعني الفشل، وSame Intent لا يتكرر.
9. **Marketplace:** كتالوج Synthetic/DEMO للتصفح List/Detail فقط، وليس موردين حقيقيين أو Search.
10. **Open Gates:** سلطة إغلاق Findings وقواعد المقارنة، وحقوق بيانات العملاء، وسرية الوصول والاسترداد **غير محسومة**.
11. **Tech not frozen:** REST/DB/Queue/Cloud/Provider تحدد لاحقًا في Stage 7 و11.

**التوثيق:** 41 Logical Operations تغطي 16 Interaction Seams؛ ليس 41 endpoint جاهزة للبرمجة. الاختبارات المخططة ≠ اختبارات تم تنفيذها.
