# UML-UC-02 — RJ-02 existing trade goals

**Kind:** UseCase · **Layer:** Trade execution · **Status:** `EXPLORATORY / CANDIDATE` · **Selected business alternative:** `NONE` · **Build authorized:** `NO` · **Owner:** System Architecture Review (proposed) · **Review date:** 2026-10-25

**Source anchors (inherited from SD-00):** `RJ-02;HC-01;HC-04`  
**Editable source:** [`UML-UC-02`](../../03_diagrams/usecase/UML-UC-02.puml)

## 1. الرسم بيجاوب على سؤال إيه؟

تجهيز Review/Case/Coordination داخل علاقة تجارية قائمة بغض النظر عن RJ-01.

**التفسير المسموح:** دراسة flow أو business semantic مشروطة بالمصدر. **غير مسموح:** التعامل مع الرسم كدليل نجاح أو موافقة من عميل أو اعتماد تقني Production.

## 2. Actors, responsibility & boundaries

Represented conceptual participants: Human operators, External stakeholders, Globiq candidate boundary. لا يجوز استنتاج توصيل تقني منفذ منها.

## 3. Trigger, preconditions, source and rights

كل مؤسسة ترى فقط بياناتها المصرح بها؛ الأطراف الخارجية غير ملزمة بالاشتراك.

- **Trigger (scenario framing):** تجهيز Review/Case/Coordination داخل علاقة تجارية قائمة بغض النظر عن RJ-01.
- **Unverified dependencies:** Source access/rights, appropriate domain authority, accepted policy/oracle, and selected product scope are *not* proved by this diagram.
- **Postcondition validity:** Any positive branch yields at most its **explicit scoped observation**; it does not imply commercial/legal or physical truth.

## 4. الـHappy / Normal Flow — شرح خطوة بخطوة

- **1.** Operator registers existing context.
- **2.** Reviewer analyzes applicable evidence.
- **3.** Case owner reviews exception.
- **4.** Authorized representative makes decisions.
- **5.** External parties may respond outside platform.

## 5. Decisions and alternative flows

### Alternative / source and competence limits

لا نخلط Role actor مع legal authorizer أو mandatory user.

## 6. Negative paths, timeouts, revocations & unknowns

لا نخلط Role actor مع legal authorizer أو mandatory user.

عند اختلاف صلاحية المستند أو فقدان حقه أو تغير السياسة بين طلب العملية وتنفيذها، يعاد تقييم التأهيل في نقطة الأثر؛ لا تُعتبر نتيجة سابقة صالحة دائمًا. الـTimeout أو Pending لا يصنعان نجاحًا، ويلزم حفظ provenance/correlation/التاريخ فيما يخص هذا المسار. التدخل البشري هو صاحب القرار حيث يقتضي الاختصاص، وليس مجرد زر موافقة داخل النظام.

## 7. What the diagram deliberately does NOT assert

- لا يفترض Database Schema، ولا خدمات منشورة، ولا تكامل حكومي أو مزوّد بيانات حي.
- لا يعطي الـAI صلاحية اعتماد أو إفصاح أو إرسال إجراء تجاري.
- لا يرفع مستندًا أو مصدرًا أو Response إلى حالة `Verified` خارج نطاق إثبات مستقل.
- لا يختار SP-A / SP-B / SP-C / SP-D أو MVP أو بلد تشغيل.

## 8. Tests & independent review oracle

**Candidate test / challenge:** Test RJ-02 standalone and partner refusal.

**Competent oracle:** يحدد المختص المعتمد ملاءمة الحالة والمستند/الولاية ونتيجتها المقبولة؛ هذه الوثيقة لا تدّعي وجود Oracle موقّع. مخرجات اختبار آلي للرسم ليست Oracle لصحة السياسة أو حقوق البيانات.

## 9. Open decisions / review questions

ما المسؤوليات التعاقدية والحقوق لكل Customer؟

## 9A. نص المتطلب الأصلي (حيث ورد معرّفه مباشرة)

لم يحتوِ مصدر SD-00 الخاص بالرسم على FR/QR/STQ مباشر؛ تظل مراجع HC/RJ/Gate كما هي ولا نخترع Requirement جديدًا.

## 10. Trace and change-control

- **Source provenance:** SD-00 Diagram Catalog, BA09-06, integrated semantics and related SD-01…SD-05 conceptual registers.
- **Cross-view consistency:** راجع الرسم المقابل في `02_catalog/DIAGRAM_RELATIONSHIPS.csv`؛ الرسومات الوظيفية المكملة لا تعني تنفيذًا مكررًا لنفس Business Scenario.
- **Change trigger:** تحديث source right/issuer, business authority, policy version, relevant decision, approved scope or independent evaluation evidence ⇒ re-review this diagram and dependent views.
- **Human review status:** Pending; record comments/assignees before advancing beyond exploration.
