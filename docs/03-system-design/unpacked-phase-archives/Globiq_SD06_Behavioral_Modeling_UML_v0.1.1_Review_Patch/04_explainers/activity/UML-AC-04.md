# UML-AC-04 — SP-C+ optional collaborator eligibility

**Kind:** Activity · **Layer:** Collaboration variant · **Status:** `EXPLORATORY / CANDIDATE` · **Selected business alternative:** `NONE` · **Build authorized:** `NO` · **Owner:** System Architecture Review (proposed) · **Review date:** 2026-10-25

**Source anchors (inherited from SD-00):** `SP-C+;HC-09;QR-014;V-06`  
**Editable source:** [`UML-AC-04`](../../03_diagrams/activity/UML-AC-04.puml)

## 1. الرسم بيجاوب على سؤال إيه؟

هل دخول الشريك الاختياري مناسب وهل الStandalone value قائمة لو رفض؟

**التفسير المسموح:** دراسة flow أو business semantic مشروطة بالمصدر. **غير مسموح:** التعامل مع الرسم كدليل نجاح أو موافقة من عميل أو اعتماد تقني Production.

## 2. Actors, responsibility & boundaries

الأدوار المتأثرة: Customer, Partner, Rights holder. هذه خريطة **عملية قرار** وليست استدعاءات APIs.

## 3. Trigger, preconditions, source and rights

القيمة التعاونية لم تثبت؛ الشريك ممكن يرفض Platform.

- **Trigger (scenario framing):** هل دخول الشريك الاختياري مناسب وهل الStandalone value قائمة لو رفض؟
- **Unverified dependencies:** Source access/rights, appropriate domain authority, accepted policy/oracle, and selected product scope are *not* proved by this diagram.
- **Postcondition validity:** Any positive branch yields at most its **explicit scoped observation**; it does not imply commercial/legal or physical truth.

## 4. الـHappy / Normal Flow — شرح خطوة بخطوة

- **1.** Document invited partner role and exact purpose.
- **2.** Separate sharing consent from action authority.
- **3.** Offer optional qualified channel.

## 5. Decisions and alternative flows

### Decision gate — `Partner accepts within scoped permission?`

**YES:**
- Use collaboration channel and log its limits
- Maintain independent business authority

**NO / UNKNOWN:**
- Continue standalone workflow with manual/external confirmation

**بعد القرار (بصرف النظر عن النتيجة مع الحفاظ على القيود):**
- Measure onboarding effort and alternate-channel delays

## 6. Negative paths, timeouts, revocations & unknowns

رفض الشريك لا يجب أن يلغي العملية الأساسية إن لم توجد حاجة قانونية حقيقية لعضويته.

عند اختلاف صلاحية المستند أو فقدان حقه أو تغير السياسة بين طلب العملية وتنفيذها، يعاد تقييم التأهيل في نقطة الأثر؛ لا تُعتبر نتيجة سابقة صالحة دائمًا. الـTimeout أو Pending لا يصنعان نجاحًا، ويلزم حفظ provenance/correlation/التاريخ فيما يخص هذا المسار. التدخل البشري هو صاحب القرار حيث يقتضي الاختصاص، وليس مجرد زر موافقة داخل النظام.

## 7. What the diagram deliberately does NOT assert

- لا يفترض Database Schema، ولا خدمات منشورة، ولا تكامل حكومي أو مزوّد بيانات حي.
- لا يعطي الـAI صلاحية اعتماد أو إفصاح أو إرسال إجراء تجاري.
- لا يرفع مستندًا أو مصدرًا أو Response إلى حالة `Verified` خارج نطاق إثبات مستقل.
- لا يختار SP-A / SP-B / SP-C / SP-D أو MVP أو بلد تشغيل.

## 8. Tests & independent review oracle

**Candidate test / challenge:** QR-014: negative case partner declines; standalone remains usable.

**Competent oracle:** يحدد المختص المعتمد ملاءمة الحالة والمستند/الولاية ونتيجتها المقبولة؛ هذه الوثيقة لا تدّعي وجود Oracle موقّع. مخرجات اختبار آلي للرسم ليست Oracle لصحة السياسة أو حقوق البيانات.

## 9. Open decisions / review questions

هل يظهر أثر network effects فعليًا؟

## 9A. نص المتطلب الأصلي (حيث ورد معرّفه مباشرة)

- **QR-014 — Standalone adoption ability**: تُختبر القيمة المستقلة دون فرض انضمام الطرف الخارجي عندما لا تستلزمه العملية.  \n  _Source: unchanged BA05 statement via BA09 crosswalk; build status NOT AUTHORIZED._

## 10. Trace and change-control

- **Source provenance:** SD-00 Diagram Catalog, BA09-06, integrated semantics and related SD-01…SD-05 conceptual registers.
- **Cross-view consistency:** راجع الرسم المقابل في `02_catalog/DIAGRAM_RELATIONSHIPS.csv`؛ الرسومات الوظيفية المكملة لا تعني تنفيذًا مكررًا لنفس Business Scenario.
- **Change trigger:** تحديث source right/issuer, business authority, policy version, relevant decision, approved scope or independent evaluation evidence ⇒ re-review this diagram and dependent views.
- **Human review status:** Pending; record comments/assignees before advancing beyond exploration.
