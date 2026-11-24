# UML-AC-07 — Evidence sufficiency & authenticity unknown

**Kind:** Activity · **Layer:** Evidence qualification · **Status:** `EXPLORATORY / CANDIDATE` · **Selected business alternative:** `NONE` · **Build authorized:** `NO` · **Owner:** System Architecture Review (proposed) · **Review date:** 2026-10-25

**Source anchors (inherited from SD-00):** `FR-004;FR-005;QR-003`  
**Editable source:** [`UML-AC-07`](../../03_diagrams/activity/UML-AC-07.puml)

## 1. الرسم بيجاوب على سؤال إيه؟

تقرير ما يمكن إثباته من وثيقة دون ادعاء أصالتها.

**التفسير المسموح:** دراسة flow أو business semantic مشروطة بالمصدر. **غير مسموح:** التعامل مع الرسم كدليل نجاح أو موافقة من عميل أو اعتماد تقني Production.

## 2. Actors, responsibility & boundaries

الأدوار المتأثرة: Reviewer, Issuer, Right-holder. هذه خريطة **عملية قرار** وليست استدعاءات APIs.

## 3. Trigger, preconditions, source and rights

تعريف claim محدد يمكن ربطه بدليل وصيغة زمنية.

- **Trigger (scenario framing):** تقرير ما يمكن إثباته من وثيقة دون ادعاء أصالتها.
- **Unverified dependencies:** Source access/rights, appropriate domain authority, accepted policy/oracle, and selected product scope are *not* proved by this diagram.
- **Postcondition validity:** Any positive branch yields at most its **explicit scoped observation**; it does not imply commercial/legal or physical truth.

## 4. Activity steps — نسخة متطابقة مع الرسم المعدل

- **A01** — `Receive metadata claim identifying uploader, issuer and scope`
- **A02** — `Inspect permitted provenance and integrity signals`
- **A03** — `Assess relevance to lot, timing and business claim`
- **A04** — `Record scoped supported evidence only`
- **A05** — `Retain unsupported or inconclusive claim; seek competent verification`
- **A06** — `Hold access and avoid reproducing restricted content`
- **A07** — `Never equate uploaded file with authentic issued document`

## 5. Decisions and alternate branches

- **D01** — `if (Evidence inspection for intended purpose authorized?) then (Yes)`. فرع Yes مشروط، وفرع No / Unknown لا يسمح بتجاوز الـGate.
- **D02** — `if (Independent competent authenticity/sufficiency proof?) then (Yes)`. فرع Yes مشروط، وفرع No / Unknown لا يسمح بتجاوز الـGate.

> **مهم:** A01… هي قائمة الأنشطة الموجودة في مصدر الرسم وليست مسار تنفيذ خطيًا؛ ترتيب المرور يحدده الـ`if` والـ`else` الفعليان داخل `.puml`.

## 6. Negative paths, timeouts, revocations & unknowns

صورة شهادة جودة لا تساوي شهادة صادرة/متحققًا منها.

عند اختلاف صلاحية المستند أو فقدان حقه أو تغير السياسة بين طلب العملية وتنفيذها، يعاد تقييم التأهيل في نقطة الأثر؛ لا تُعتبر نتيجة سابقة صالحة دائمًا. الـTimeout أو Pending لا يصنعان نجاحًا، ويلزم حفظ provenance/correlation/التاريخ فيما يخص هذا المسار. التدخل البشري هو صاحب القرار حيث يقتضي الاختصاص، وليس مجرد زر موافقة داخل النظام.

## 7. What the diagram deliberately does NOT assert

- لا يفترض Database Schema، ولا خدمات منشورة، ولا تكامل حكومي أو مزوّد بيانات حي.
- لا يعطي الـAI صلاحية اعتماد أو إفصاح أو إرسال إجراء تجاري.
- لا يرفع مستندًا أو مصدرًا أو Response إلى حالة `Verified` خارج نطاق إثبات مستقل.
- لا يختار SP-A / SP-B / SP-C / SP-D أو MVP أو بلد تشغيل.

## 8. Tests & independent review oracle

**Candidate test / challenge:** Test visually plausible forged certificate; must not auto-verify.

**Competent oracle:** يحدد المختص المعتمد ملاءمة الحالة والمستند/الولاية ونتيجتها المقبولة؛ هذه الوثيقة لا تدّعي وجود Oracle موقّع. مخرجات اختبار آلي للرسم ليست Oracle لصحة السياسة أو حقوق البيانات.

## 9. Open decisions / review questions

هل صلاحية جهة الإصدار قابلة للتحقق قانونيًا؟

## 9A. نص المتطلب الأصلي (حيث ورد معرّفه مباشرة)

- **FR-004 — Scoped provenance support**: إذا اختير حل رقمي، يدعم بيان مصدر الدليل وانطباقه وحدود التحقق منه بالنسبة لادعاء محدد.  \n  _Source: unchanged BA05 statement via BA09 crosswalk; build status NOT AUTHORIZED._
- **FR-005 — Bounded review outcome support**: إذا اختير حل يدعم المراجعات، يحفظ نتيجة محددة النطاق بما فيها عدم الحسم، دون تأكيد مخالفة أو سلامة خارج الأدلة.  \n  _Source: unchanged BA05 statement via BA09 crosswalk; build status NOT AUTHORIZED._
- **QR-003 — Uncertainty correctness**: لا يحوّل الغموض أو نقص الدليل إلى Passed أو Confirmed Breach.  \n  _Source: unchanged BA05 statement via BA09 crosswalk; build status NOT AUTHORIZED._

## 10. Trace and change-control

- **Source provenance:** SD-00 Diagram Catalog, BA09-06, integrated semantics and related SD-01…SD-05 conceptual registers.
- **Cross-view consistency:** راجع الرسم المقابل في `02_catalog/DIAGRAM_RELATIONSHIPS.csv`؛ الرسومات الوظيفية المكملة لا تعني تنفيذًا مكررًا لنفس Business Scenario.
- **Change trigger:** تحديث source right/issuer, business authority, policy version, relevant decision, approved scope or independent evaluation evidence ⇒ re-review this diagram and dependent views.
- **Human review status:** Pending; record comments/assignees before advancing beyond exploration.


## 11. v0.1.1 review clarification

Uploader identity and document access now have separate explicit gates before integrity inspection. The current source file is authoritative for the reviewed candidate flow; re-check any pre-patch prose in sections 4–5 against it before sign-off.
