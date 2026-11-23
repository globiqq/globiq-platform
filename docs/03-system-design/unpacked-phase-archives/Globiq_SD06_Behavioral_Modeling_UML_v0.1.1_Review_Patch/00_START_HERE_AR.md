# Globiq — SD-06 | Detailed Behavioral Modeling & Diagram Explanations (v0.1.1 Review Patch)

يا بشمهندس، الملف ده بوابة مراجعة الـ45 رسمًا من كتالوج SD-00 الأصلي، مع **شرح مستقل مفصل لكل رسم** وكتاب شامل مجمّع للعرض والمناقشة. 

## تبدأ منين؟

1. افتح [`DIAGRAM_NAVIGATION.md`](DIAGRAM_NAVIGATION.md): تقسيم الرسومات حسب النوع والطبقة، ورابط الرسم وشرحه جنب بعض.
2. لو هتناقش رسمة واحدة: افتح `04_explainers/<type>/<ID>.md`، وبعدها مصدرها القابل للتعديل في `03_diagrams/<type>/<ID>.puml` أو `.mmd`.
3. لو هتناقش الـSystem كله في جلسة واحدة: اقرأ [`DIAGRAM_HANDBOOK_ALL.md`](DIAGRAM_HANDBOOK_ALL.md)؛ بيتجمّع تلقائيًا من الملفات الفردية.
4. للمراجعة التقنية: افتح [`02_catalog/SD06_DIAGRAM_CATALOG.csv`](02_catalog/SD06_DIAGRAM_CATALOG.csv)، ثم [`05_review/REVIEW_PROTOCOL_AND_GATES.md`](05_review/REVIEW_PROTOCOL_AND_GATES.md).

## الاتفاق الهندسي

- **15 Sequence + 15 Activity** (سيناريوهات غير مكررة) + **3 State + 2 UseCase + 1 Class + 9 supporting flows** = 45 رسمة.
- PlantUML للـUML، وMermaid لتدفقات System/Data/AI/Options، كلها Source قابل للتعديل.
- كل شرح يتضمن: السؤال، الأدوار، Trigger، Precondition، شرح مسار طبيعي خطوة بخطوة، قرارات ورفض/Unknown، القيود، اختبار سلبي/Oracle، الأسئلة المفتوحة، ومصادره الأصلية.
- هذه **نماذج هندسية استكشافية** لفهم وتحدي النظام؛ ليست سياسات حسم تجاري ولا Architecture مفوضة للإنتاج. لا يوجد MVP ولا SP-A/B/C/D مختار، ولا حقوق بيانات/Oracle/Providers مثبتة.
- **SD-03 O2** Modular Monolith هو Exploration Baseline فقط، وليس Runtime topology مخفية داخل الـSequence. الـLMs في SD-04 مسؤوليات منطقية، مش 12 Microservices.

## أهم حدود عدم التضليل

`Uploader != Issuer != Rights Holder` · `Action authorization != Disclosure authorization` · `Sent != Delivered != Responded` · `Review != Breach` · `Correction submitted != Verified` · `Case closed != Business resolved` · `AI proposal != Human decision`.

## حالة QA

تم توليد الملفات مع Crosswalk يحافظ على **نفس IDs الـ45** وإعداد script للتحقق من اكتمال الأزواج ومسارات الروابط. **التفسير والمحتوى بحاجة لمراجعة هندسية بشرية ومراجعة business authority** قبل أي Commit. **Render PlantUML/Mermaid منفصل** عن فحص سلامة النص والروابط ويظهر وضعه في `05_review/RENDER_QA_STATUS.md`.


## Review patch v0.1.1
تم تعديل ترتيب التفاعلات في 15 Sequence للحفاظ على صلاحيات القراءة/المعالجة/الإفصاح قبل الأثر المحمي؛ **هذه مراجعة نصية وتحليلية وليست اعتماد Syntax/Render أو قرار Business**. اقرأ `05_review/SD06_REVIEW_SUMMARY_AR.md` و`05_review/FINDINGS_AND_REMEDIATION.csv`.
