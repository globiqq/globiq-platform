# القرارات الهندسية — ملخص سريع

| الموضوع | النتيجة الحالية |
|---|---|
| Architecture | Modular Core + AI Worker ما زالت أفضل فرضية مبدئية؛ **لم تُثبت على Product** |
| Framework | Django/DRF قائد الترشيحات، FastAPI Challenger؛ **لا فائز** حتى المقارنة العادلة |
| Database | PostgreSQL مرشحة، لكن SQLite Reference لا تثبت RLS/Pooling |
| Authorization | تنجح اختبارات المنطق التجريبية؛ التطبيق الفعلي مطلوب |
| Versioning | v2 لا ترث Review/Link؛ Outcome التاريخية منفصلة عن STALE/HOLD |
| Retry | نفس Intent لا تتكرر في Reference؛ إعادة الطلب بعد سحب الحق لا تتجاوز الصلاحية |
| AI | Contract تسمح Candidates فقط؛ لم نختبر OCR الفعلية |
| Documents | تجربة checksum/revocation محلية ناجحة، لكن Private Object Storage الحقيقي لم يُختبر |
| Restore | SQLite Restore مصغرة نجحت، والـDR الحقيقي ما زال مطلوبًا |
| Performance/Cost | أرقام السعة والتكلفة والـSLO لم تُخترع؛ غير مقاسة |
| Validation status | **72 Pass + 1 Expected XFail** محليًا، **0/80 Product Runtime Tests** |

**قرار الانتقال:** لا نعتمد Stage10 كـValidated Final Baseline قبل استيفاء P0. يمكن تحضير ADR Drafts مشروطة فقط.
