# UML-AC-08 — Materiality and owner-policy fallback

**Kind:** Activity · **Layer:** Policy boundary · **Status:** `EXPLORATORY / CANDIDATE` · **Selected business alternative:** `NONE` · **Build authorized:** `NO` · **Owner:** System Architecture Review (proposed) · **Review date:** 2026-10-25

**Source anchors (inherited from SD-00):** `HC-03;G04-03;FR-009`  
**Editable source:** [`UML-AC-08`](../../03_diagrams/activity/UML-AC-08.puml)

## 1. الرسم بيجاوب على سؤال إيه؟

تحديد ما إذا كانت Observation تستدعي Case حسب سياسة العميل، من غير تقرير Breach.

**التفسير المسموح:** دراسة flow أو business semantic مشروطة بالمصدر. **غير مسموح:** التعامل مع الرسم كدليل نجاح أو موافقة من عميل أو اعتماد تقني Production.

## 2. Actors, responsibility & boundaries

الأدوار المتأثرة: Reviewer, Policy owner, Case owner. هذه خريطة **عملية قرار** وليست استدعاءات APIs.

## 3. Trigger, preconditions, source and rights

وجود Observation مدعومة بالنطاق لكن materiality غير محسومة.

- **Trigger (scenario framing):** تحديد ما إذا كانت Observation تستدعي Case حسب سياسة العميل، من غير تقرير Breach.
- **Unverified dependencies:** Source access/rights, appropriate domain authority, accepted policy/oracle, and selected product scope are *not* proved by this diagram.
- **Postcondition validity:** Any positive branch yields at most its **explicit scoped observation**; it does not imply commercial/legal or physical truth.

## 4. الـHappy / Normal Flow — شرح خطوة بخطوة

- **1.** Describe finding severity and affected obligation.
- **2.** Retrieve competent materiality/owner policy if available.
- **3.** Check policy version, jurisdiction and accountable party.

## 5. Decisions and alternative flows

### Decision gate — `Applicable policy and owner unambiguously established?`

**YES:**
- Route qualified follow-up recommendation to owner

**NO / UNKNOWN:**
- Hold classification as needs human policy decision

**بعد القرار (بصرف النظر عن النتيجة مع الحفاظ على القيود):**
- Record no forced promotion to breach

## 6. Negative paths, timeouts, revocations & unknowns

تقييم materiality لا يُترك للـAI أو رقم ثابت صالح لجميع البلدان.

عند اختلاف صلاحية المستند أو فقدان حقه أو تغير السياسة بين طلب العملية وتنفيذها، يعاد تقييم التأهيل في نقطة الأثر؛ لا تُعتبر نتيجة سابقة صالحة دائمًا. الـTimeout أو Pending لا يصنعان نجاحًا، ويلزم حفظ provenance/correlation/التاريخ فيما يخص هذا المسار. التدخل البشري هو صاحب القرار حيث يقتضي الاختصاص، وليس مجرد زر موافقة داخل النظام.

## 7. What the diagram deliberately does NOT assert

- لا يفترض Database Schema، ولا خدمات منشورة، ولا تكامل حكومي أو مزوّد بيانات حي.
- لا يعطي الـAI صلاحية اعتماد أو إفصاح أو إرسال إجراء تجاري.
- لا يرفع مستندًا أو مصدرًا أو Response إلى حالة `Verified` خارج نطاق إثبات مستقل.
- لا يختار SP-A / SP-B / SP-C / SP-D أو MVP أو بلد تشغيل.

## 8. Tests & independent review oracle

**Candidate test / challenge:** Unknown owner must not be silently replaced with generic admin.

**Competent oracle:** يحدد المختص المعتمد ملاءمة الحالة والمستند/الولاية ونتيجتها المقبولة؛ هذه الوثيقة لا تدّعي وجود Oracle موقّع. مخرجات اختبار آلي للرسم ليست Oracle لصحة السياسة أو حقوق البيانات.

## 9. Open decisions / review questions

من يصدر السياسة؟ متى تتجدد؟

## 9A. نص المتطلب الأصلي (حيث ورد معرّفه مباشرة)

- **FR-009 — Qualified case assessment**: إذا اختير حل يتتبع الحالات، يدعم توثيق أساس Case Qualification أو bounded review completion وفق سياسة مختصة.  \n  _Source: unchanged BA05 statement via BA09 crosswalk; build status NOT AUTHORIZED._

## 10. Trace and change-control

- **Source provenance:** SD-00 Diagram Catalog, BA09-06, integrated semantics and related SD-01…SD-05 conceptual registers.
- **Cross-view consistency:** راجع الرسم المقابل في `02_catalog/DIAGRAM_RELATIONSHIPS.csv`؛ الرسومات الوظيفية المكملة لا تعني تنفيذًا مكررًا لنفس Business Scenario.
- **Change trigger:** تحديث source right/issuer, business authority, policy version, relevant decision, approved scope or independent evaluation evidence ⇒ re-review this diagram and dependent views.
- **Human review status:** Pending; record comments/assignees before advancing beyond exploration.
