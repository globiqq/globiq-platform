# UML-AC-11 — Competing positions reconciliation

**Kind:** Activity · **Layer:** Dispute management · **Status:** `EXPLORATORY / CANDIDATE` · **Selected business alternative:** `NONE` · **Build authorized:** `NO` · **Owner:** System Architecture Review (proposed) · **Review date:** 2026-10-25

**Source anchors (inherited from SD-00):** `FR-017;FR-024;HC-07`  
**Editable source:** [`UML-AC-11`](../../03_diagrams/activity/UML-AC-11.puml)

## 1. الرسم بيجاوب على سؤال إيه؟

إدارة ادعاءات متعارضة دون اختراع نتيجة قانونية أو فائز تلقائي.

**التفسير المسموح:** دراسة flow أو business semantic مشروطة بالمصدر. **غير مسموح:** التعامل مع الرسم كدليل نجاح أو موافقة من عميل أو اعتماد تقني Production.

## 2. Actors, responsibility & boundaries

الأدوار المتأثرة: Importer, Exporter, Competent mediator. هذه خريطة **عملية قرار** وليست استدعاءات APIs.

## 3. Trigger, preconditions, source and rights

وجود موقفين متناقضين أو أكثر حول كمية/تلف/مسؤولية.

- **Trigger (scenario framing):** إدارة ادعاءات متعارضة دون اختراع نتيجة قانونية أو فائز تلقائي.
- **Unverified dependencies:** Source access/rights, appropriate domain authority, accepted policy/oracle, and selected product scope are *not* proved by this diagram.
- **Postcondition validity:** Any positive branch yields at most its **explicit scoped observation**; it does not imply commercial/legal or physical truth.

## 4. الـHappy / Normal Flow — شرح خطوة بخطوة

- **1.** Record each party position with source and timestamp.
- **2.** Compare scope/lot and independent physical evidence.
- **3.** Identify missing evidence and competent adjudicator.

## 5. Decisions and alternative flows

### Decision gate — `Qualified agreed resolution or authoritative decision present?`

**YES:**
- Record resolved-in-scope claim with evidence

**NO / UNKNOWN:**
- Keep disputed / partial / pending as independent outcomes

**بعد القرار (بصرف النظر عن النتيجة مع الحفاظ على القيود):**
- Retain superseded positions and open obligations

## 6. Negative paths, timeouts, revocations & unknowns

الـAI ممكن يلخص حجج الأطراف لكنه مش حكم أو محكّم.

عند اختلاف صلاحية المستند أو فقدان حقه أو تغير السياسة بين طلب العملية وتنفيذها، يعاد تقييم التأهيل في نقطة الأثر؛ لا تُعتبر نتيجة سابقة صالحة دائمًا. الـTimeout أو Pending لا يصنعان نجاحًا، ويلزم حفظ provenance/correlation/التاريخ فيما يخص هذا المسار. التدخل البشري هو صاحب القرار حيث يقتضي الاختصاص، وليس مجرد زر موافقة داخل النظام.

## 7. What the diagram deliberately does NOT assert

- لا يفترض Database Schema، ولا خدمات منشورة، ولا تكامل حكومي أو مزوّد بيانات حي.
- لا يعطي الـAI صلاحية اعتماد أو إفصاح أو إرسال إجراء تجاري.
- لا يرفع مستندًا أو مصدرًا أو Response إلى حالة `Verified` خارج نطاق إثبات مستقل.
- لا يختار SP-A / SP-B / SP-C / SP-D أو MVP أو بلد تشغيل.

## 8. Tests & independent review oracle

**Candidate test / challenge:** Conflicting cargo inspection report and receipt must stay disputed.

**Competent oracle:** يحدد المختص المعتمد ملاءمة الحالة والمستند/الولاية ونتيجتها المقبولة؛ هذه الوثيقة لا تدّعي وجود Oracle موقّع. مخرجات اختبار آلي للرسم ليست Oracle لصحة السياسة أو حقوق البيانات.

## 9. Open decisions / review questions

من له ولاية تسوية النزاع؟

## 9A. نص المتطلب الأصلي (حيث ورد معرّفه مباشرة)

- **FR-017 — Competing claims preservation**: إذا اختير حل يتعامل مع عدة أطراف، يحتفظ بادعاء كل طرف على حدة دون اعتبار طرف مصدر الحقيقة النهائي تلقائيًا.  \n  _Source: unchanged BA05 statement via BA09 crosswalk; build status NOT AUTHORIZED._
- **FR-024 — Organization-source positions**: إذا اختير حل متعدد الأطراف، يحفظ المواقف المستقلة ويبيّن مصدر كل موقف وفق الحقوق.  \n  _Source: unchanged BA05 statement via BA09 crosswalk; build status NOT AUTHORIZED._

## 10. Trace and change-control

- **Source provenance:** SD-00 Diagram Catalog, BA09-06, integrated semantics and related SD-01…SD-05 conceptual registers.
- **Cross-view consistency:** راجع الرسم المقابل في `02_catalog/DIAGRAM_RELATIONSHIPS.csv`؛ الرسومات الوظيفية المكملة لا تعني تنفيذًا مكررًا لنفس Business Scenario.
- **Change trigger:** تحديث source right/issuer, business authority, policy version, relevant decision, approved scope or independent evaluation evidence ⇒ re-review this diagram and dependent views.
- **Human review status:** Pending; record comments/assignees before advancing beyond exploration.
