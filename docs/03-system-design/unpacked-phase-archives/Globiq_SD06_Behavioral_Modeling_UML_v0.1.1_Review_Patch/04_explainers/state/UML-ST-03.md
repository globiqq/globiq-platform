# UML-ST-03 — Independent correction, case and business axes

**Kind:** State · **Layer:** Resolution · **Status:** `EXPLORATORY / CANDIDATE` · **Selected business alternative:** `NONE` · **Build authorized:** `NO` · **Owner:** System Architecture Review (proposed) · **Review date:** 2026-10-25

**Source anchors (inherited from SD-00):** `HC-07;FR-021;FR-023;FR-027`  
**Editable source:** [`UML-ST-03`](../../03_diagrams/state/UML-ST-03.puml)

## 1. الرسم بيجاوب على سؤال إيه؟

ثلاثة أبعاد مستمرة بشكل مستقل: تصحيح، وإغلاق إداري، ونتيجة تجارية.

**التفسير المسموح:** دراسة flow أو business semantic مشروطة بالمصدر. **غير مسموح:** التعامل مع الرسم كدليل نجاح أو موافقة من عميل أو اعتماد تقني Production.

## 2. Actors, responsibility & boundaries

Represented conceptual participants: Human operators, External stakeholders, Globiq candidate boundary. لا يجوز استنتاج توصيل تقني منفذ منها.

## 3. Trigger, preconditions, source and rights

ليس State Machine واحدة متوافقة مع جميع الشركات.

- **Trigger (scenario framing):** ثلاثة أبعاد مستمرة بشكل مستقل: تصحيح، وإغلاق إداري، ونتيجة تجارية.
- **Unverified dependencies:** Source access/rights, appropriate domain authority, accepted policy/oracle, and selected product scope are *not* proved by this diagram.
- **Postcondition validity:** Any positive branch yields at most its **explicit scoped observation**; it does not imply commercial/legal or physical truth.

## 4. الـHappy / Normal Flow — شرح خطوة بخطوة

- **1.** Correction can be submitted / verified / disputed.
- **2.** Case can be open / administratively closed.
- **3.** Business can be unresolved / partially supported / confirmed in scope.
- **4.** Administrative closure does not flip business status.

## 5. Decisions and alternative flows

### Alternative / source and competence limits

لا يحدث Corrected=Resolved=Closed في انتقال واحد.

## 6. Negative paths, timeouts, revocations & unknowns

لا يحدث Corrected=Resolved=Closed في انتقال واحد.

عند اختلاف صلاحية المستند أو فقدان حقه أو تغير السياسة بين طلب العملية وتنفيذها، يعاد تقييم التأهيل في نقطة الأثر؛ لا تُعتبر نتيجة سابقة صالحة دائمًا. الـTimeout أو Pending لا يصنعان نجاحًا، ويلزم حفظ provenance/correlation/التاريخ فيما يخص هذا المسار. التدخل البشري هو صاحب القرار حيث يقتضي الاختصاص، وليس مجرد زر موافقة داخل النظام.

## 7. What the diagram deliberately does NOT assert

- لا يفترض Database Schema، ولا خدمات منشورة، ولا تكامل حكومي أو مزوّد بيانات حي.
- لا يعطي الـAI صلاحية اعتماد أو إفصاح أو إرسال إجراء تجاري.
- لا يرفع مستندًا أو مصدرًا أو Response إلى حالة `Verified` خارج نطاق إثبات مستقل.
- لا يختار SP-A / SP-B / SP-C / SP-D أو MVP أو بلد تشغيل.

## 8. Tests & independent review oracle

**Candidate test / challenge:** Test closed-but-unresolved and partial correction.

**Competent oracle:** يحدد المختص المعتمد ملاءمة الحالة والمستند/الولاية ونتيجتها المقبولة؛ هذه الوثيقة لا تدّعي وجود Oracle موقّع. مخرجات اختبار آلي للرسم ليست Oracle لصحة السياسة أو حقوق البيانات.

## 9. Open decisions / review questions

ما سياسة إعادة فتح الحالة؟

## 9A. نص المتطلب الأصلي (حيث ورد معرّفه مباشرة)

- **FR-021 — Submitted versus verified correction**: إذا اختير حل رقمي، يميز مستند تصحيح مقدمًا عن تصحيح تم التحقق منه.  \n  _Source: unchanged BA05 statement via BA09 crosswalk; build status NOT AUTHORIZED._
- **FR-023 — Independent administrative lifecycle**: إذا اختير حل يتتبع القضايا، يمثّل وضع المتابعة الإداري بصورة لا تستبدل الوضع التجاري.  \n  _Source: unchanged BA05 statement via BA09 crosswalk; build status NOT AUTHORIZED._
- **FR-027 — Outcome measurement distinction**: إذا اختير حل تقارير، يفصل البيانات عن التسوية المؤكدة وعن الإغلاق الإداري غير المحسوم.  \n  _Source: unchanged BA05 statement via BA09 crosswalk; build status NOT AUTHORIZED._

## 10. Trace and change-control

- **Source provenance:** SD-00 Diagram Catalog, BA09-06, integrated semantics and related SD-01…SD-05 conceptual registers.
- **Cross-view consistency:** راجع الرسم المقابل في `02_catalog/DIAGRAM_RELATIONSHIPS.csv`؛ الرسومات الوظيفية المكملة لا تعني تنفيذًا مكررًا لنفس Business Scenario.
- **Change trigger:** تحديث source right/issuer, business authority, policy version, relevant decision, approved scope or independent evaluation evidence ⇒ re-review this diagram and dependent views.
- **Human review status:** Pending; record comments/assignees before advancing beyond exploration.
