# BA-06.03 — DA-01 Decision-to-Information Mapping and Contracts

> **CONTROL — CONDITIONAL ANALYTICAL BASELINE:** Founder approval applies only to BA-06-D01…D04 analytical strategy and controlled documentation. All IR/DS/DQ/AO/GT/EV/NT/UP/OD, rights, policies, datasets and test outcomes remain unvalidated candidates. Inherited G-03 and BA-04/05 gates open. No models, agents, tech architecture, MVP, accuracy targets, live automated actions or verified client permissions.



## 1. Five independent questions per information item

Identify **(1)** the named decision and claim; **(2)** source/issuer/version/lot; **(3)** verification/sufficiency for this decision; **(4)** permitted access/use/disclosure (qualify before processing); **(5)** effective-time competent authority. No single document-level Verified bit can represent all five.

## 2. Decision coverage summary

| Decision | Business question | Candidate IR span | Related BA-05 IDs |
| --- | --- | --- | --- |
| DC-01 | Contextual Comparability | IR-001…008 | STQ-001…003;FR-001…003;QR-001/002/003/005 |
| DC-02 | Evidence Sufficiency & Provenance | IR-009…016 | STQ-004/005;FR-004/005;QR-002/003 |
| DC-03 | Context-sensitive Materiality | IR-017…022 | STQ-005/009;FR-005/009;QR-003/012 |
| DC-04 | Qualified Case Promotion | IR-023…028 | STQ-006/009/010;FR-006/009/010;QR-012 |
| DC-05 | Authorized Next Action | IR-029…034 | STQ-011/012/013;FR-011/012/013;QR-009/015 |
| DC-06 | Scoped Disclosure | IR-035…040 | STQ-014;FR-013;QR-004/010/024 |
| DC-07 | External Response & Decision Effect | IR-041…046 | STQ-015/016/017/019/020;FR-014/015/019/020;QR-011/013/017/018 |
| DC-08 | Resolution, Disposition & Closure | IR-047…052 | STQ-021…028;FR-021…028;QR-019…024 |


## 3. All 52 candidate IRs and their failure boundaries

| IR | Information concern | Business meaning | Candidate source classes | Failure case to guard |
| --- | --- | --- | --- | --- |
| IR-001 | Transaction & Obligation Identity | هوية المعاملة والالتزام المنطبق على الأدلة | DS-01/02/03/04 | Wrong transaction attached to review |
| IR-002 | Shipment / Lot / Scope Alignment | معرفة الشحنة والدفعة ونطاق الكمية في كل مصدر | DS-01/02/03/04 | Whole PO compared with one shipment |
| IR-003 | Measurement Semantics | تمييز نوع الكمية/الوزن والقياس مثل Net/Gross أو shipped/ordered | DS-01/02/03/04 | Gross-versus-net conflation |
| IR-004 | Unit & Representation Context | الوحدة ومصدر التحويل المعتبر وأساس التمثيل | DS-01/02/03/04 | Unverified conversion |
| IR-005 | Temporal & Revision Applicability | النسخة والتعديل وفترة انطباق المستند أو الشرط | DS-01/02/03/04 | Latest upload treated as accepted amendment |
| IR-006 | Qualified Reconciliation Basis | أساس معتبر لمصالحة نطاقات مختلفة إن وجد | DS-01/02/03/04 | Partial shipment falsely labeled shortage |
| IR-007 | Claim-to-Source Location | موضع الرقم في مصدره والانتقال من القيمة إلى الصفحة/الحقل | DS-01/02/03/04 | OCR value from wrong line |
| IR-008 | Comparison Limitation & Reason | نتيجة أهلية المقارنة وأسباب عدم الحسم أو التعارض | DS-01/02/03/04 | Undetermined represented as confirmed difference |
| IR-009 | Named Claim / Intended Decision | ادعاء أو قرار محدد يُطلب من الدليل دعمه | DS-01/02/03/04/06 | Generic document-valid label |
| IR-010 | Evidence Identity & Source | المصدر والنسخة المحددان للدليل | DS-01/02/03/04/06 | Source substitution or untraceable excerpt |
| IR-011 | Provenance & Attribution | الجهة المنسوب إليها الإصدار/النقل/الرفع وحدود تحقق النسبة | DS-01/02/03/04/06 | Uploader treated as issuer |
| IR-012 | Verification Basis & Coverage | ما جرى فحصه وطريقته ونتيجته وصاحبه | DS-01/02/03/04/06 | Upload treated as verification |
| IR-013 | Decision-specific Applicability | انطباق الدليل على الادعاء والتوقيت والشحنة | DS-01/02/03/04/06 | Authentic evidence wrong lot |
| IR-014 | Corroboration & Conflict | الأدلة المؤيدة والمتعارضة ونطاق كل منها | DS-01/02/03/04/06 | Newest claim overrides unresolved conflict |
| IR-015 | Applicable Sufficiency Standard | قاعدة كفاية دليل مختصة ومصدرها وفترة سريانها | DS-01/02/03/04/06 | AI confidence treated as acceptance standard |
| IR-016 | Bounded Evidence Assessment | نتيجة الدعم المحدود، ونقص الإثبات وطلب مراجعة مختصة | DS-01/02/03/04/06 | Supplier claim used as importer approval |
| IR-017 | Obligation & Stage Scope | الالتزام والمرحلة ونطاق تقييم الأهمية | DS-01/02/04/05/06/08 | Generalized materiality outside scope |
| IR-018 | Supported Actual Impact | دليل الأثر التجاري الذي وقع فعليًا إن وُجد | DS-01/02/04/05/06/08 | Potential impact reported as actual |
| IR-019 | Credible Potential Impact | مسار الضرر المحتمل وأساسه وعدم اليقين | DS-01/02/04/05/06/08 | Unknown impact treated as zero |
| IR-020 | Time Sensitivity & Reversibility | التوقيت وإمكانية معالجة الأثر وحدود ذلك | DS-01/02/04/05/06/08 | Late alert falsely declared harmless |
| IR-021 | Applicable Materiality Policy | السياسة المنطبقة ونسختها ومصدرها ونطاقها | DS-01/02/04/05/06/08 | Invented universal severity score |
| IR-022 | Competent Materiality Authority | صاحب صلاحية التقييم وحدود سلطته | DS-01/02/04/05/06/08 | AI outcome used as binding policy decision |
| IR-023 | Bounded Review Outcome | نتيجة Review والحدود والأدلة المتاحة | DS-02/05/06/11 | Review closure misreported as case resolution |
| IR-024 | Impact & Evidence Gap | خطورة فجوة الدليل والأثر المحتمل | DS-02/05/06/11 | Weak evidence implies no case |
| IR-025 | Coordination and Follow-up Need | الحاجة إلى تنسيق/قرار/متابعة خارج Review محدودة | DS-02/05/06/11 | Every signal promoted automatically |
| IR-026 | Existing Case Linkage | وجود مراجعة/قضية ذات صلة وحقوق الربط | DS-02/05/06/11 | Duplicate cases, duplicate ROI counts |
| IR-027 | Applicable Case Qualification Policy | قاعدة فتح/ربط Case وصاحب السلطة | DS-02/05/06/11 | Universal auto-promotion threshold |
| IR-028 | Qualification Reason & Work Burden | سبب الترشيح أو عدمه وكلفة المراجعة | DS-02/05/06/11 | Non-cases disappear from effort denominator |
| IR-029 | Proposed Action & Purpose | وصف الإجراء والهدف والنطاق والمستفيد | DS-05/06/08/09 | Recommendation silently executes |
| IR-030 | Applicable Action Policy | سياسة الإجراء وموانعه واعتماداته المختصة | DS-05/06/08/09 | Urgency bypasses applicable rule |
| IR-031 | Actor/Organization & Delegation | المنفذ والمؤسسة ومجال التفويض | DS-05/06/08/09 | Assignee treated as commercial approver |
| IR-032 | Effective-time Grant Status | فترة السريان والسحب ومراجعة الصلاحية وقت الفعل | DS-05/06/08/09 | Prepared before expiry sent after expiry |
| IR-033 | Scoped Competent Approval | موافقة صادرة من صاحب الاختصاص بنطاق محدد | DS-05/06/08/09 | Approval applied to different action |
| IR-034 | Actual Execution Evidence | ما حدث فعليًا والدليل والتكرار/الفشل الجزئي | DS-05/06/08/09 | Approved equals executed or settled |
| IR-035 | Content Identity & Sensitivity | البيانات الأصلية والمشتقات وتصنيف حساسيتها بقدر مبرر | DS-03/07/08/09 | AI summary stripped of source restrictions |
| IR-036 | Underlying Disclosure Rights Basis | صاحب الحق والأساس المنطبق على غرض المشاركة | DS-03/07/08/09 | Possession treated as redistribution license |
| IR-037 | Recipient Identity & Scope | هوية المؤسسة/المستفيد ودرجة تحققها | DS-03/07/08/09 | Wrong recipient sensitive send |
| IR-038 | Purpose & Minimization Context | غرض المشاركة والنطاق المناسب؛ لا حذف عالمي | DS-03/07/08/09 | All-case grant assumed from narrow purpose |
| IR-039 | Actor Delegation & Special Approval | حق المنفذ واعتماد صاحب الاختصاص عند الحاجة | DS-03/07/08/09 | Action approval assumed disclosure approval |
| IR-040 | Channel/Retention/Derivative Restrictions | حقوق المعالجة والنقل والاحتفاظ والنسخ المشتقة | DS-03/07/08/09 | Cache and external processor assumed permitted |
| IR-041 | Exchange Event & Proof | حدث Prepared/Sent/Delivered/Responded ودليله | DS-01/03/05/06/09/10 | Sent reported Delivered |
| IR-042 | Sender/Recipient Attribution | مصدر الرد وتحقق نسبة المراسلة | DS-01/03/05/06/09/10 | Forwarded email seen as authenticated sender |
| IR-043 | Response Claim & Evidence | الادعاء داخل الرد والأدلة المؤيدة له | DS-01/03/05/06/09/10 | Supplier claim = importer decision |
| IR-044 | Competent External Effect Basis | مصدر اختصاص الجهة والقواعد ونطاق أثر القرار | DS-01/03/05/06/09/10 | Forwarder says customs approved = official fact |
| IR-045 | Organization-specific Positions | مواقف المؤسسات ومصادرها والاختلاف بينها | DS-01/03/05/06/09/10 | Latest writer wins |
| IR-046 | Silence/Time Limit Policy | القواعد المعتبرة للمهل أو الصمت والاتصال | DS-01/03/05/06/09/10 | No response = acceptance by default |
| IR-047 | Issue & Obligation Scope | المشكلة والبنود التي ينطبق عليها التقييم | DS-01/04/05/06/11 | Partial settlement closes whole issue |
| IR-048 | Correction Submission & Verification | تمييز التصحيح المقدم عما ثبت نجاحه | DS-01/04/05/06/11 | Correction uploaded = verified |
| IR-049 | Competent Outcome Decision & Basis | صاحب القرار ودليل التسوية أو القبول ونطاقه | DS-01/04/05/06/11 | Reply or task closed = business settlement |
| IR-050 | Administrative Closure Basis | سبب الإغلاق الإداري وسلطته وتوقيته | DS-01/04/05/06/11 | Admin closed = resolved |
| IR-051 | Residual Issue & Accountability | النزاع أو البنود غير المحسومة والمسؤوليات المتبقية | DS-01/04/05/06/11 | Unresolved obligation hidden |
| IR-052 | Historical Outcome & Measurement Basis | لقطات أدلة القرار والنتائج لاحقًا وفئات القياس | DS-01/04/05/06/11 | Reassessment rewrites history or inflates K-03 |


## 4. Information contract, not implementation schema

Each IR is scoped to its target decision and expected business effect, with a qualified source, a time-relevant revision, an explicit unknown/conflict result and a proposed competent owner. The same source may support several IRs with **different** sufficiency tests. A trade-document parser's extracted numeric values cannot decide whether a partial shipment is a breach. Some decisions need policy or authorization sources, not documents. A schema/table/API choice is intentionally deferred.

## 5. RP-01 cross-IR scenario

PO states 20,000 kg and Packing List states 19,500 kg. IR-001/002 must establish correct trade context, IR-003/004 must disambiguate measurement, IR-005/006 must assess revision and partial allocation, and IR-007/008 must preserve the source location and reason for uncertainty. IR-009…016 separately assess whether evidence establishes a supplier claim, an importer acceptance, or neither. **Synthetic scenario only; no observed customer shortfall established.**

## 6. Required handoff

Product/BA receives missing business questions and owners; ML/Data receives potential extraction/grounding targets; QA receives negative cases; Security receives scoped data-use threats. All must treat information requirements as **not implementation-ready**.
