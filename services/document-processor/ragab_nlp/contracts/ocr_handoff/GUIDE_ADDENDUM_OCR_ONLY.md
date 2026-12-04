# PROPOSED redline: Asmaa's OCR/CV guide → OCR-only responsibility

> **PROPOSAL ONLY. This document does not modify or replace the original shared OCR/CV guide, and it changes nothing by itself.**
> It is included in the OCR handoff package for information and review. The original guide (version 0.3, file
> `03_ASMAA_OCR_CV_DOCUMENT_GUIDE.md` in the project's `07_AI_Team_Guides` folder) is **not** part of this package and has **not** been edited.
> Whether and how the guide is changed is the project owner's decision. Until then the guide stays exactly as it is; the OCR handoff
> itself is defined only by `HANDOFF_SPEC.md` (see its document map), and the guide items listed below are simply **not part of the
> handoff 0.1 exchange**.

**Why:** the guide currently asks the OCR side for candidate fields, field-level understanding, table row relations and per-field
partial-failure reasons. The boundary decided by the owner for handoff 0.1 is: the OCR side returns recognized text, line blocks, order,
image-pixel coordinates, confidence when the engine has it, and image-quality flags; all meaning (type, fields, NER, interpretation,
normalization, table structure) belongs to Ragab's NLP pipeline. This table shows, line by line, what would have to change in the guide
to say the same thing.

Line numbers refer to the guide's current text (version 0.3).

## A. Lines to change or remove

| Line | Current content (gist) | Conflict | Proposed replacement (Arabic, paste-ready) | English gloss |
|---|---|---|---|---|
| 8 | وصف استخراج النص والجداول والحقول المرئية مع مواقعها … حتى يُفهم نفس الحقل بنفس الطريقة | Asks for visible *fields* and "the same field understood the same way" | وصف قراءة النص المرئي في صور المستندات مع مواقعه وترتيب قراءته وجودة الصورة، بصيغة موحّدة سواء جاء النص من PDF نصّي أو من صورة. نطاق CV هنا هو قراءة النص وتحديد مواضعه فقط؛ لا يشمل فهم الحقول ولا تصنيف المستند ولا فحص البضاعة أو إثبات صحة الأختام والتوقيعات. | Describe reading visible text with positions, reading order and image quality in one shared format. Scope: reading text and positions only; no field understanding, no classification. |
| 14 | نوع المستند ومرجع المعاملة والنسخة إذا توفروا؛ تصنيف نوع غير مؤكد يظل غير مؤكد | Sending a document type or transaction reference to the OCR side exposes labels and has no OCR use | معرّف المستند (opaque) ورقم الصفحة (يبدأ من 1) وصورة الصفحة بأبعادها الفعلية و dpi وزاوية التدوير المطبّقة، وتلميح لغة OCR اختياري. لا يُرسل نوع المستند ولا مرجع المعاملة. | Inputs: opaque document id, 1-based page number, the page image with its actual size and dpi, applied rotation, and an optional OCR language hint. No document type or transaction reference is sent. |
| 19 | … احتفظي بترتيب الصفحات والسطور وعلاقة العنوان بالقيمة. رقم قريب من خانتين لا يُسند تلقائيًا إلى إحداهما بلا دليل | "Title–value relationship" and assigning a number to a box is field interpretation | احتفظي بترتيب الصفحات وترتيب قراءة السطور ومواضعها. ربط النص بحقل أو بقيمة مجاورة ليس من مهام OCR. | Keep page and line order and positions. Linking text to a field/value is not OCR's job. |
| 20 | الجداول: صف الصنف يجب أن يحتفظ بعلاقة الوصف والكمية والوحدة والوزن/السعر … | Table row/column relations and merging rules | نص الجداول يُعاد كأسطر نصية عادية بمواضعها وترتيبها. لا تُستنتج عناوين الجداول ولا الصفوف ولا الأعمدة ولا معنى الخلايا؛ هذا يتم في معالجة رجب. | Table text comes back as ordinary line blocks with positions/order. No inference of headers, rows, columns or cell meaning. |
| 21 | أخطاء الأرقام: فرّقي بين رقم مرئي بثقة وبين احتمالات مثل 100/1000 … | Weighing numeric candidates is interpretation | أعيدي النص كما قرأه المحرك دون تصحيح. عند الشك استخدمي ثقة المحرك الفعلية (إن وُجدت) ووسم low_confidence وفق قاعدة المحرك الموثقة. لا تُستبدل القراءة ولا تُكمل. | Return text as the engine read it, uncorrected. When in doubt use the engine's actual confidence and a documented low_confidence rule. |
| 23 | الثقة: … | Compatible; needs engine identification | (يُضاف) يُذكر اسم المحرك ونسخته في كل استجابة، ويُوثّق معنى الثقة وقاعدة low_confidence الخاصة به. لا حدّ عام. | (Add) Engine name/version in every response; document confidence meaning and the engine-specific low_confidence rule. No universal threshold. |
| 24 | الفشل الجزئي: الحقول المقروءة تبقى مع أدلتها، وبقية الحقول تحمل السبب | Per-*field* reasons presuppose field detection | حالة كل صفحة: text_found أو no_text_found أو failed (مع رمز ورسالة). نص منخفض الثقة لا يجعل الصفحة failed. المناطق غير المقروءة تُوسَم unreadable_region على مستوى الصفحة أو الكتلة. | Per-page status text_found / no_text_found / failed with code and message; low confidence is not failure; unreadable regions are flagged. |
| 25 | تصحيح/إعادة رفع: المراجع يستطيع تأكيد قيمة أو تصحيحها … | A reviewer-workflow item, not part of the OCR handoff | (يُحذف من دليل OCR؛ يبقى ضمن مسار المراجعة عند رجب/الواجهة.) | Remove from the OCR guide; it belongs to the review flow. |
| 29 | مخرجات التسليم: … صفوف الجداول وعلاقاتها؛ … الحقول المرشحة …؛ قيمة غير محسومة وبدائل القراءة | Table relations, candidate fields, unresolved values | تعريف المستند والصفحة؛ النص كما قُرئ؛ كتل على مستوى السطر؛ ترتيب القراءة؛ المواضع بإحداثيات بكسل الصورة (الأصل أعلى اليسار، مع أبعاد الصورة)؛ الثقة الفعلية إن وُجدت؛ علامات جودة الصورة. (بدائل القراءة اختيارية ولا تُرسل إلا إن أنتجها المحرك فعلًا — غير مدرجة في الإصدار 0.1.) | Delivery: ids, text as read, line blocks, order, pixel coordinates (top-left origin, image size), actual confidence, image quality flags. |
| 31 | يراجع رجب الدلالة وتوحيد الحقول … | Consistent with the boundary | بلا تغيير. | No change. |
| 37–41 | Acceptance examples: stamp over Gross Weight → unreadable/ambiguous field; 1000 may read 100 → show uncertainty; absent field → `not_present`; table continuing over two pages keeps rows | Field-, row- and presence-level outcomes | ختم يغطي نصًا: الكتلة أو الصفحة تُوسَم occluded/unreadable_region ولا يُخمَّن النص. صفحة مقلوبة/مقطوعة: وسوم الصفحة rotated/skewed/cropped_edge. 1000 قد تُقرأ 100: يُعاد ما قرأه المحرك مع ثقته الفعلية. جدول يمتد على صفحتين: أسطر كل صفحة تُعاد بترتيبها ومواضعها دون استنتاج هيكل. غياب حقل (`not_present`) قرار دلالي عند رجب وليس من OCR. | Rewritten as flags and plain line output; field absence is a semantic decision on Ragab's side. |
| 45 | `Asmaa_OCR_CV_Spec.md`: … سلوك الجداول، … حالات الغياب/الغموض، ومخرجات متفقة مع رجب | Table behaviour and absence/ambiguity cases | أنواع الصور، مشكلات القراءة، ترتيب القراءة، دليل تحديد المواضع (بكسل)، الثقة وقاعدة low_confidence للمحرك المختار، وسوم الجودة، والمخرجات وفق مواصفة التسليم 0.1. | Image types, reading problems, order, pixel positioning, confidence, quality flags, handoff 0.1 outputs. |
| 47 | راجعي ملف 05 كاملًا، لا الحقول الـ12 فقط | File 05 is about field semantics | (يُحذف.) | Remove: field semantics are not an OCR input. |

## B. Lines that stay as they are

Line 4 (assignment), 12–13 (input kinds; PDF extension is not enough to choose the path), 18 (page completeness: cut-off, rotation, blur,
shadow, weak light, covering stamp; an unreadable place is not a missing field — this maps to the quality flags), 22 (evidence
location: document, page, box), 23 (confidence: engine meaning, never invented; only the addendum above is added), 31 (Ragab reviews meaning), 47's
last sentence about tool choice being deferred (the owner has since decided that Asmaa chooses her engine).

## C. Open wording points for the owner

1. The guide's version number (0.3) and the project's documentation checksums would change if the guide is edited; that is a
   documentation change the owner has to approve and perform (or authorize explicitly).
2. If the guide is *not* edited, it keeps its current text and carries known differences from the handoff (the items in table A). The
   handoff exchange is not affected: `HANDOFF_SPEC.md` governs it, `OCR_RESPONSIBILITY.md` summarizes it, and this document only proposes
   how the guide could be aligned.
3. Coordinates: table A line 29 says "image pixels, origin top-left, with the image size". The guide's own line 22 (evidence location:
   document, page, box) stays valid under that convention; any conversion to PDF points is done on Ragab's side and never replaces
   the pixel boxes returned by the OCR side.
