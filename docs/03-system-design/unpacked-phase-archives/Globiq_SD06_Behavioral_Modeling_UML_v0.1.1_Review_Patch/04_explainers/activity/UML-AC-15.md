# UML-AC-15 — Source / policy version impact assessment

**Kind:** Activity · **Layer:** Design governance · **Status:** `EXPLORATORY / CANDIDATE` · **Selected business alternative:** `NONE` · **Build authorized:** `NO` · **Owner:** System Architecture Review (proposed) · **Review date:** 2026-10-25

**Source anchors (inherited from SD-00):** `BA09-06;QF-01;CP-01;CP-04`  
**Editable source:** [`UML-AC-15`](../../03_diagrams/activity/UML-AC-15.puml)

## 1. الرسم بيجاوب على سؤال إيه؟

لما تتغير سياسة أو مصدر أو قرار، نعرف أي رسومات واعتمادات تتأثر.

**التفسير المسموح:** دراسة flow أو business semantic مشروطة بالمصدر. **غير مسموح:** التعامل مع الرسم كدليل نجاح أو موافقة من عميل أو اعتماد تقني Production.

## 2. Actors, responsibility & boundaries

الأدوار المتأثرة: BA reviewer, Architect, Domain owner. هذه خريطة **عملية قرار** وليست استدعاءات APIs.

## 3. Trigger, preconditions, source and rights

الوثيقة لها Source ID وإصدار وموضع ربط قبل التحليل.

- **Trigger (scenario framing):** لما تتغير سياسة أو مصدر أو قرار، نعرف أي رسومات واعتمادات تتأثر.
- **Unverified dependencies:** Source access/rights, appropriate domain authority, accepted policy/oracle, and selected product scope are *not* proved by this diagram.
- **Postcondition validity:** Any positive branch yields at most its **explicit scoped observation**; it does not imply commercial/legal or physical truth.

## 4. الـHappy / Normal Flow — شرح خطوة بخطوة

- **1.** Capture change origin, authority and affected time range.
- **2.** Find referenced requirements, diagrams, tests and ADRs.
- **3.** Classify downstream decision as unchanged or needing review.

## 5. Decisions and alternative flows

### Decision gate — `Impacted authority/scope/rights can be revalidated?`

**YES:**
- Update candidate diagrams and trace map under review

**NO / UNKNOWN:**
- Mark affected models blocked and preserve previous version

**بعد القرار (بصرف النظر عن النتيجة مع الحفاظ على القيود):**
- Re-run QA and record reviewer plus change-log outcome

## 6. Negative paths, timeouts, revocations & unknowns

لا نعيد كتابة الـBA الأصلي بصمت؛ نفتح Change Proposal يختبر أثر الاختلاف.

عند اختلاف صلاحية المستند أو فقدان حقه أو تغير السياسة بين طلب العملية وتنفيذها، يعاد تقييم التأهيل في نقطة الأثر؛ لا تُعتبر نتيجة سابقة صالحة دائمًا. الـTimeout أو Pending لا يصنعان نجاحًا، ويلزم حفظ provenance/correlation/التاريخ فيما يخص هذا المسار. التدخل البشري هو صاحب القرار حيث يقتضي الاختصاص، وليس مجرد زر موافقة داخل النظام.

## 7. What the diagram deliberately does NOT assert

- لا يفترض Database Schema، ولا خدمات منشورة، ولا تكامل حكومي أو مزوّد بيانات حي.
- لا يعطي الـAI صلاحية اعتماد أو إفصاح أو إرسال إجراء تجاري.
- لا يرفع مستندًا أو مصدرًا أو Response إلى حالة `Verified` خارج نطاق إثبات مستقل.
- لا يختار SP-A / SP-B / SP-C / SP-D أو MVP أو بلد تشغيل.

## 8. Tests & independent review oracle

**Candidate test / challenge:** Change source rights -> UML-AC-09 and SQ-03 flagged for re-review.

**Competent oracle:** يحدد المختص المعتمد ملاءمة الحالة والمستند/الولاية ونتيجتها المقبولة؛ هذه الوثيقة لا تدّعي وجود Oracle موقّع. مخرجات اختبار آلي للرسم ليست Oracle لصحة السياسة أو حقوق البيانات.

## 9. Open decisions / review questions

من يوافق Change Proposal ومن يوقّع صلاحية الإصدار؟

## 9A. نص المتطلب الأصلي (حيث ورد معرّفه مباشرة)

لم يحتوِ مصدر SD-00 الخاص بالرسم على FR/QR/STQ مباشر؛ تظل مراجع HC/RJ/Gate كما هي ولا نخترع Requirement جديدًا.

## 10. Trace and change-control

- **Source provenance:** SD-00 Diagram Catalog, BA09-06, integrated semantics and related SD-01…SD-05 conceptual registers.
- **Cross-view consistency:** راجع الرسم المقابل في `02_catalog/DIAGRAM_RELATIONSHIPS.csv`؛ الرسومات الوظيفية المكملة لا تعني تنفيذًا مكررًا لنفس Business Scenario.
- **Change trigger:** تحديث source right/issuer, business authority, policy version, relevant decision, approved scope or independent evaluation evidence ⇒ re-review this diagram and dependent views.
- **Human review status:** Pending; record comments/assignees before advancing beyond exploration.
