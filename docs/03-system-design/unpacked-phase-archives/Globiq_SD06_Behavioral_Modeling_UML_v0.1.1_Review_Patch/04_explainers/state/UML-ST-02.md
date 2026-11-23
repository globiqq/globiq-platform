# UML-ST-02 — External exchange observation status

**Kind:** State · **Layer:** External exchange · **Status:** `EXPLORATORY / CANDIDATE` · **Selected business alternative:** `NONE` · **Build authorized:** `NO` · **Owner:** System Architecture Review (proposed) · **Review date:** 2026-10-25

**Source anchors (inherited from SD-00):** `HC-06;FR-014;FR-015;QF-02`  
**Editable source:** [`UML-ST-02`](../../03_diagrams/state/UML-ST-02.puml)

## 1. الرسم بيجاوب على سؤال إيه؟

فصل Request vs Sent vs Ack vs Responded vs Unknown بدون استنتاج أثر رسمي.

**التفسير المسموح:** دراسة flow أو business semantic مشروطة بالمصدر. **غير مسموح:** التعامل مع الرسم كدليل نجاح أو موافقة من عميل أو اعتماد تقني Production.

## 2. Actors, responsibility & boundaries

Represented conceptual participants: Human operators, External stakeholders, Globiq candidate boundary. لا يجوز استنتاج توصيل تقني منفذ منها.

## 3. Trigger, preconditions, source and rights

مصادر الإرسال/الاستلام تختلف؛ ليس هناك متتبع authoritative عالمي.

- **Trigger (scenario framing):** فصل Request vs Sent vs Ack vs Responded vs Unknown بدون استنتاج أثر رسمي.
- **Unverified dependencies:** Source access/rights, appropriate domain authority, accepted policy/oracle, and selected product scope are *not* proved by this diagram.
- **Postcondition validity:** Any positive branch yields at most its **explicit scoped observation**; it does not imply commercial/legal or physical truth.

## 4. الـHappy / Normal Flow — شرح خطوة بخطوة

- **1.** Requested.
- **2.** Eligible for dispatch.
- **3.** Submitted to provider.
- **4.** Provider acknowledgment (if documented).
- **5.** Recipient response may arrive separately.
- **6.** Timeout yields effect unknown.
- **7.** Reconciliation uses qualified external evidence.

## 5. Decisions and alternative flows

### Alternative / source and competence limits

No automatic acceptance/retry when effect unknown.

## 6. Negative paths, timeouts, revocations & unknowns

No automatic acceptance/retry when effect unknown.

عند اختلاف صلاحية المستند أو فقدان حقه أو تغير السياسة بين طلب العملية وتنفيذها، يعاد تقييم التأهيل في نقطة الأثر؛ لا تُعتبر نتيجة سابقة صالحة دائمًا. الـTimeout أو Pending لا يصنعان نجاحًا، ويلزم حفظ provenance/correlation/التاريخ فيما يخص هذا المسار. التدخل البشري هو صاحب القرار حيث يقتضي الاختصاص، وليس مجرد زر موافقة داخل النظام.

## 7. What the diagram deliberately does NOT assert

- لا يفترض Database Schema، ولا خدمات منشورة، ولا تكامل حكومي أو مزوّد بيانات حي.
- لا يعطي الـAI صلاحية اعتماد أو إفصاح أو إرسال إجراء تجاري.
- لا يرفع مستندًا أو مصدرًا أو Response إلى حالة `Verified` خارج نطاق إثبات مستقل.
- لا يختار SP-A / SP-B / SP-C / SP-D أو MVP أو بلد تشغيل.

## 8. Tests & independent review oracle

**Candidate test / challenge:** Test duplicate response, timeout, unknown side-effect.

**Competent oracle:** يحدد المختص المعتمد ملاءمة الحالة والمستند/الولاية ونتيجتها المقبولة؛ هذه الوثيقة لا تدّعي وجود Oracle موقّع. مخرجات اختبار آلي للرسم ليست Oracle لصحة السياسة أو حقوق البيانات.

## 9. Open decisions / review questions

ما provider query semantics؟

## 9A. نص المتطلب الأصلي (حيث ورد معرّفه مباشرة)

- **FR-014 — Evidence-qualified exchange event**: إذا اختير حل تتبع، يميز Prepared/Approved/Sent/Delivery Unknown/Delivered/Responded بحسب الدليل المتاح.  \n  _Source: unchanged BA05 statement via BA09 crosswalk; build status NOT AUTHORIZED._
- **FR-015 — Externally-channelled response capture**: إذا اختير حل تنسيق، يمكن توثيق رد ورد عبر قناة خارجية بمصدره وحدود التحقق دون فرض حساب للشريك.  \n  _Source: unchanged BA05 statement via BA09 crosswalk; build status NOT AUTHORIZED._

## 10. Trace and change-control

- **Source provenance:** SD-00 Diagram Catalog, BA09-06, integrated semantics and related SD-01…SD-05 conceptual registers.
- **Cross-view consistency:** راجع الرسم المقابل في `02_catalog/DIAGRAM_RELATIONSHIPS.csv`؛ الرسومات الوظيفية المكملة لا تعني تنفيذًا مكررًا لنفس Business Scenario.
- **Change trigger:** تحديث source right/issuer, business authority, policy version, relevant decision, approved scope or independent evaluation evidence ⇒ re-review this diagram and dependent views.
- **Human review status:** Pending; record comments/assignees before advancing beyond exploration.
