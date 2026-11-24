# UML-AC-09 — Independent action versus disclosure eligibility

**Kind:** Activity · **Layer:** Rights governance · **Status:** `EXPLORATORY / CANDIDATE` · **Selected business alternative:** `NONE` · **Build authorized:** `NO` · **Owner:** System Architecture Review (proposed) · **Review date:** 2026-10-25

**Source anchors (inherited from SD-00):** `HC-05;QR-004;QR-010;QR-024`  
**Editable source:** [`UML-AC-09`](../../03_diagrams/activity/UML-AC-09.puml)

## 1. الرسم بيجاوب على سؤال إيه؟

التأكد من شرطين مستقلين قبل تنفيذ Action يتضمن مشاركة بيانات.

**التفسير المسموح:** دراسة flow أو business semantic مشروطة بالمصدر. **غير مسموح:** التعامل مع الرسم كدليل نجاح أو موافقة من عميل أو اعتماد تقني Production.

## 2. Actors, responsibility & boundaries

الأدوار المتأثرة: Actor, Business authority, Rights holder. هذه خريطة **عملية قرار** وليست استدعاءات APIs.

## 3. Trigger, preconditions, source and rights

المستفيد والغرض والمحتوى والإجراء معروفون.

- **Trigger (scenario framing):** التأكد من شرطين مستقلين قبل تنفيذ Action يتضمن مشاركة بيانات.
- **Unverified dependencies:** Source access/rights, appropriate domain authority, accepted policy/oracle, and selected product scope are *not* proved by this diagram.
- **Postcondition validity:** Any positive branch yields at most its **explicit scoped observation**; it does not imply commercial/legal or physical truth.

## 4. الـHappy / Normal Flow — شرح خطوة بخطوة

- **1.** Identify action principal, delegation and scope.
- **2.** Check who holds each source/derivative right.
- **3.** Evaluate action authority and disclosure permission separately.

## 5. Decisions and alternative flows

### Decision gate — `Both permissions current, specific and evidenced?`

**YES:**
- Permit scoped candidate effect for next gate

**NO / UNKNOWN:**
- Hold action; show limited missing-eligibility reason

**بعد القرار (بصرف النظر عن النتيجة مع الحفاظ على القيود):**
- Recheck at actual dispatch and preserve audit metadata

## 6. Negative paths, timeouts, revocations & unknowns

لمجرد إن المراجع يستطيع رؤية الملف، لا يصبح من حقه إرسال ملخص لجهة ثالثة.

عند اختلاف صلاحية المستند أو فقدان حقه أو تغير السياسة بين طلب العملية وتنفيذها، يعاد تقييم التأهيل في نقطة الأثر؛ لا تُعتبر نتيجة سابقة صالحة دائمًا. الـTimeout أو Pending لا يصنعان نجاحًا، ويلزم حفظ provenance/correlation/التاريخ فيما يخص هذا المسار. التدخل البشري هو صاحب القرار حيث يقتضي الاختصاص، وليس مجرد زر موافقة داخل النظام.

## 7. What the diagram deliberately does NOT assert

- لا يفترض Database Schema، ولا خدمات منشورة، ولا تكامل حكومي أو مزوّد بيانات حي.
- لا يعطي الـAI صلاحية اعتماد أو إفصاح أو إرسال إجراء تجاري.
- لا يرفع مستندًا أو مصدرًا أو Response إلى حالة `Verified` خارج نطاق إثبات مستقل.
- لا يختار SP-A / SP-B / SP-C / SP-D أو MVP أو بلد تشغيل.

## 8. Tests & independent review oracle

**Candidate test / challenge:** QR-004 QR-024: deny derivative disclosure when any source disallows.

**Competent oracle:** يحدد المختص المعتمد ملاءمة الحالة والمستند/الولاية ونتيجتها المقبولة؛ هذه الوثيقة لا تدّعي وجود Oracle موقّع. مخرجات اختبار آلي للرسم ليست Oracle لصحة السياسة أو حقوق البيانات.

## 9. Open decisions / review questions

كيف نعالج mixed-rights derivatives؟

## 9A. نص المتطلب الأصلي (حيث ورد معرّفه مباشرة)

- **QR-004 — Rights-protected evidence use**: لا يكشف أو يستخدم أدلة خارج الحقوق؛ وعدم الوصول لا يُساوى بعدم وجود الدليل.  \n  _Source: unchanged BA05 statement via BA09 crosswalk; build status NOT AUTHORIZED._
- **QR-010 — Disclosure integrity**: لا تؤدي أهلية الإجراء إلى مشاركة خارجية قبل استيفاء الحق والسلطة والنطاق.  \n  _Source: unchanged BA05 statement via BA09 crosswalk; build status NOT AUTHORIZED._
- **QR-024 — Rights-aware outcome reporting**: التقارير والملخصات لا تتجاوز حقوق الوصول والإفصاح.  \n  _Source: unchanged BA05 statement via BA09 crosswalk; build status NOT AUTHORIZED._

## 10. Trace and change-control

- **Source provenance:** SD-00 Diagram Catalog, BA09-06, integrated semantics and related SD-01…SD-05 conceptual registers.
- **Cross-view consistency:** راجع الرسم المقابل في `02_catalog/DIAGRAM_RELATIONSHIPS.csv`؛ الرسومات الوظيفية المكملة لا تعني تنفيذًا مكررًا لنفس Business Scenario.
- **Change trigger:** تحديث source right/issuer, business authority, policy version, relevant decision, approved scope or independent evaluation evidence ⇒ re-review this diagram and dependent views.
- **Human review status:** Pending; record comments/assignees before advancing beyond exploration.
