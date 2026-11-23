# UML-AC-14 — Independent test and oracle eligibility

**Kind:** Activity · **Layer:** AI experimentation · **Status:** `EXPLORATORY / CANDIDATE` · **Selected business alternative:** `NONE` · **Build authorized:** `NO` · **Owner:** System Architecture Review (proposed) · **Review date:** 2026-10-25

**Source anchors (inherited from SD-00):** `HC-10;G06-02;G06-03;G06-04;FT-12`  
**Editable source:** [`UML-AC-14`](../../03_diagrams/activity/UML-AC-14.puml)

## 1. الرسم بيجاوب على سؤال إيه؟

هل أصلًا مسموح لنا نشغل experiment على البيانات؟ وهل Oracle مستقل؟

**التفسير المسموح:** دراسة flow أو business semantic مشروطة بالمصدر. **غير مسموح:** التعامل مع الرسم كدليل نجاح أو موافقة من عميل أو اعتماد تقني Production.

## 2. Actors, responsibility & boundaries

الأدوار المتأثرة: Evaluator, Right-holder, Independent domain expert. هذه خريطة **عملية قرار** وليست استدعاءات APIs.

## 3. Trigger, preconditions, source and rights

تجربة مقترحة لا تملك بمجرد تسجيلها حق استخدام بيانات الشركة.

- **Trigger (scenario framing):** هل أصلًا مسموح لنا نشغل experiment على البيانات؟ وهل Oracle مستقل؟
- **Unverified dependencies:** Source access/rights, appropriate domain authority, accepted policy/oracle, and selected product scope are *not* proved by this diagram.
- **Postcondition validity:** Any positive branch yields at most its **explicit scoped observation**; it does not imply commercial/legal or physical truth.

## 4. الـHappy / Normal Flow — شرح خطوة بخطوة

- **1.** State narrowly testable research claim and failure costs.
- **2.** Qualify data rights, reuse, retention and provider processing.
- **3.** Separate Ground Truth creation from model outputs.

## 5. Decisions and alternative flows

### Decision gate — `Competent independent oracle and dataset approved for study?`

**YES:**
- Execute controlled AI vs deterministic comparison
- Record errors, uncertainty, cost and human burden

**NO / UNKNOWN:**
- Block study; document eligibility gaps without model claims

**بعد القرار (بصرف النظر عن النتيجة مع الحفاظ على القيود):**
- Revisit experiment design after human/rights validation

## 6. Negative paths, timeouts, revocations & unknowns

لا يُنقل أداء Synthetic benchmark لإنتاج فعلي.

عند اختلاف صلاحية المستند أو فقدان حقه أو تغير السياسة بين طلب العملية وتنفيذها، يعاد تقييم التأهيل في نقطة الأثر؛ لا تُعتبر نتيجة سابقة صالحة دائمًا. الـTimeout أو Pending لا يصنعان نجاحًا، ويلزم حفظ provenance/correlation/التاريخ فيما يخص هذا المسار. التدخل البشري هو صاحب القرار حيث يقتضي الاختصاص، وليس مجرد زر موافقة داخل النظام.

## 7. What the diagram deliberately does NOT assert

- لا يفترض Database Schema، ولا خدمات منشورة، ولا تكامل حكومي أو مزوّد بيانات حي.
- لا يعطي الـAI صلاحية اعتماد أو إفصاح أو إرسال إجراء تجاري.
- لا يرفع مستندًا أو مصدرًا أو Response إلى حالة `Verified` خارج نطاق إثبات مستقل.
- لا يختار SP-A / SP-B / SP-C / SP-D أو MVP أو بلد تشغيل.

## 8. Tests & independent review oracle

**Candidate test / challenge:** NT-13/14: no self-grading and no train/test contamination.

**Competent oracle:** يحدد المختص المعتمد ملاءمة الحالة والمستند/الولاية ونتيجتها المقبولة؛ هذه الوثيقة لا تدّعي وجود Oracle موقّع. مخرجات اختبار آلي للرسم ليست Oracle لصحة السياسة أو حقوق البيانات.

## 9. Open decisions / review questions

من يوقّع S2 Oracle وS3 حقوق الاختبار؟

## 9A. نص المتطلب الأصلي (حيث ورد معرّفه مباشرة)

لم يحتوِ مصدر SD-00 الخاص بالرسم على FR/QR/STQ مباشر؛ تظل مراجع HC/RJ/Gate كما هي ولا نخترع Requirement جديدًا.

## 10. Trace and change-control

- **Source provenance:** SD-00 Diagram Catalog, BA09-06, integrated semantics and related SD-01…SD-05 conceptual registers.
- **Cross-view consistency:** راجع الرسم المقابل في `02_catalog/DIAGRAM_RELATIONSHIPS.csv`؛ الرسومات الوظيفية المكملة لا تعني تنفيذًا مكررًا لنفس Business Scenario.
- **Change trigger:** تحديث source right/issuer, business authority, policy version, relevant decision, approved scope or independent evaluation evidence ⇒ re-review this diagram and dependent views.
- **Human review status:** Pending; record comments/assignees before advancing beyond exploration.
