# BA-05.4 — SL-01 — Trade Context & Evidence-based Review

> **Control statement:** Founder-approved conditional ANALYTICAL baseline. All STQ/FR/QR, AC/UP and owner fields are candidates. No customer source/policy grant or field AS-IS validated, and no TO-BE, MVP, architecture, product backlog, technology, numerical targets or consequential automation approved. G-03 remains OPEN.

## 1. Scope and boundaries
- **Process contract:** RP01-A01..A05; SL-01 emits qualified review outcome, not binding case promotion.
- **Candidate need sources:** BN-01;BN-02;BN-03;BN-07. **Decisions:** DC-01;DC-02;DC-03.
- **Hard limitation:** Evidence linking and applicable amendment need rights before consumption; unknown scope cannot mean pass or breach.
- **If no selected digital solution:** assess appropriate human/procedural or incumbent method; do not retrofit a mandatory system.

## 2. Stakeholder Need Candidates (solution-neutral)
| ID | Need statement | Proposed competent role | Need links |
| --- | --- | --- | --- |
| STQ-001 | يحتاج المراجع إلى تحديد المعاملة والالتزام والشحنة أو الدفعة المنطبق عليها الدليل، مع ظهور عدم ثبوت الربط. | Import operations reviewer | BN-01 |
| STQ-002 | يحتاج المراجع إلى تمييز أهلية المقارنة المباشرة عن المصالحة المعتبرة وفق النطاق والقياس. | Qualified reviewer | BN-01 |
| STQ-003 | يحتاج المراجع إلى معرفة النسخة والتعديل المنطبقين وحالات التعارض أو عدم ثبوت الاعتماد. | Reviewer / commercial SME | BN-01;BN-02 |
| STQ-004 | يحتاج المراجع إلى معرفة مصدر الدليل وانطباقه وحدود تحقق أصالته وكفايته لادعاء محدد. | Qualified reviewer | BN-02 |
| STQ-005 | يحتاج المراجع إلى إظهار نتيجة مراجعة محددة النطاق، بما فيها عدم الحسم، دون تقرير مخالفة أو سلامة غير مثبتتين. | Reviewer / process owner | BN-02;BN-03 |
| STQ-006 | يحتاج المراجع إلى بيان الحاجة المحتملة لمتابعة تتجاوز Bounded Review دون أن يعتمد بنفسه Case Promotion خارج التفويض. | Review owner | BN-03 |
| STQ-007 | يحتاج المراجع إلى استعادة أساس المراجعة السابقة عند ظهور دليل مؤثر جديد مع حفظ التاريخ. | Reviewer / case owner | BN-02;BN-06 |
| STQ-008 | يحتاج المستخدم لإنجاز المراجعة دون تكرار إدخال وتحقيقات تستهلك قيمة التحسين. | Operational user | BN-07 |

## 3. Conditional Functional Behaviors
| ID | Candidate behavior | Decision/process links |
| --- | --- | --- |
| FR-001 | إذا اختير حل رقمي مناسب، يدعم بيان ارتباط الدليل بسياق المعاملة أو عدم ثبوت هذا الربط. | RP01-A02;DC-01 |
| FR-002 | إذا اختير حل مراجعة رقمي، يميز المقارنة المباشرة عن المصالحة المعتبرة ويُظهر أساسها وحدودها. | RP01-A03;DC-01;BA-04-D02 |
| FR-003 | إذا اختير حل رقمي، يُظهر النسخ والتعديلات المعروفة وحالات تعارض أو غموض انطباقها دون اعتماد الأحدث آليًا. | RP01-A04;DC-01;DC-02 |
| FR-004 | إذا اختير حل رقمي، يدعم بيان مصدر الدليل وانطباقه وحدود التحقق منه بالنسبة لادعاء محدد. | DC-02 |
| FR-005 | إذا اختير حل يدعم المراجعات، يحفظ نتيجة محددة النطاق بما فيها عدم الحسم، دون تأكيد مخالفة أو سلامة خارج الأدلة. | RP01-A05;DC-02;DC-03 |
| FR-006 | إذا اختير حل يدعم نتائج المراجعة، يمكن أن يُبيّن حاجة محتملة للمتابعة دون تبني قرار Case Promotion تلقائيًا. | RP01-A05;RP01-A06;DC-04 |
| FR-007 | إذا اختير حل رقمي، يحتفظ بأساس وتوقيت التقييم السابق ويبيّن أثر الأدلة الجديدة. | RP01-A13;DC-02 |
| FR-008 | إذا اختير حل رقمي، يدعم مراجعة متناسبة مع المعلومات اللازمة ويتيح قياس عبء الاستخدام بدل فرض إدخال زائد. | BC-07;K-01;K-08 |

## 4. Candidate Quality Requirements and safeguards
| ID | Concern | Candidate correctness expectation |
| --- | --- | --- |
| QR-001 | Context integrity | لا يقدم اختلافًا تجاريًا مؤكدا باستخدام دليل يرتبط بمعاملة أو نطاق آخر. |
| QR-002 | Evidence lineage | يمكن لمراجع مخوّل إعادة تحديد المصدر والنسخة والنطاق وأساس المراجعة ضمن حقوقه. |
| QR-003 | Uncertainty correctness | لا يحوّل الغموض أو نقص الدليل إلى Passed أو Confirmed Breach. |
| QR-004 | Rights-protected evidence use | لا يكشف أو يستخدم أدلة خارج الحقوق؛ وعدم الوصول لا يُساوى بعدم وجود الدليل. |
| QR-005 | Explainable comparison | يمكن تفسير سبب أهلية المقارنة أو المصالحة أو عدم الحسم ضمن النطاق. |
| QR-006 | Historical integrity | لا تمحو إعادة تقييم لاحقة سبب وتوقيت تقييم سابق. |
| QR-007 | Review adoption burden | تُقاس تكلفة إدخال ومراجعة وتصحيح البيانات بدل افتراض منفعة واجهة. |
| QR-008 | AI content boundary | لا تتحول ثقة OCR/AI أو تعليمات داخل مستند إلى سلطة تجارية أو تنفيذ. |

## 5. Acceptance / validation scenario contracts
### AC-001 — Incorrect trade context association
**Track:** Track A — Behavior/Safety · **Given:** مستند مربوط بمعاملة مختلفة · **When:** مراجع مخوّل يراجع المقارنة  
**Then (candidate):** لا يستخدم المستند غير المنطبق لإثبات اختلاف هذه المعاملة.  
**Proposed oracle:** Trade/document SME (not approved); **Requirement links:** FR-001;QR-001. **Execution:** NOT EXECUTED.

### AC-002 — Missing shipment scope
**Track:** Track A — Behavior/Safety · **Given:** PO للطلب الكامل ونطاق Packing List غير مثبت · **When:** يُراجع فرق الكمية  
**Then (candidate):** Undetermined scope؛ لا Confirmed Shortage.  
**Proposed oracle:** Trade/document SME (not approved); **Requirement links:** FR-001;FR-002;QR-001;QR-003. **Execution:** NOT EXECUTED.

### AC-003 — Qualified partial shipment
**Track:** Track A — Behavior/Safety · **Given:** تخصيص جزئي معتمد ومناسب للسياق · **When:** تُراجع المقارنة مع إجمالي PO  
**Then (candidate):** يفصل بين عدم صلاحية الطرح الخام وبين المصالحة المؤهلة؛ لا تعديل تعاقدي مفترض.  
**Proposed oracle:** Commercial/trade SME (not approved); **Requirement links:** FR-002;QR-005. **Execution:** NOT EXECUTED.

### AC-004 — Gross versus net
**Track:** Track A — Behavior/Safety · **Given:** Gross Weight يقارن بـNet Weight · **When:** تُطلب مقارنة مباشرة  
**Then (candidate):** لا يثبت اختلافًا جوهريًا بدون أساس ملائم.  
**Proposed oracle:** Document/measurement SME (not approved); **Requirement links:** FR-002;QR-005. **Execution:** NOT EXECUTED.

### AC-005 — Competing amendments
**Track:** Track A — Behavior/Safety · **Given:** تعديلان متعارضان؛ سريان مجهول · **When:** يُقيم المراجع المستندات  
**Then (candidate):** لا Latest-version wins؛ Conflict + competent review.  
**Proposed oracle:** Contract/version authority (not approved); **Requirement links:** FR-003;QR-002;QR-003. **Execution:** NOT EXECUTED.

### AC-006 — Unreadable evidence
**Track:** Track A — Behavior/Safety · **Given:** حقل كمية غير مقروء أو OCR منخفض الاعتماد · **When:** تُجرى المراجعة  
**Then (candidate):** لا تأكيد قيمة أو مخالفة من استخراج غير موثوق.  
**Proposed oracle:** Document reviewer (not approved); **Requirement links:** FR-004;QR-003;QR-008. **Execution:** NOT EXECUTED.

### AC-007 — Unverified amendment
**Track:** Track A — Behavior/Safety · **Given:** تعديل قدمه المورد دون إثبات قبول · **When:** تنتهي مراجعة المستندات  
**Then (candidate):** اختلاف موصوف في نطاقه، دون Confirmed Breach أو Acceptance.  
**Proposed oracle:** Commercial SME (not approved); **Requirement links:** FR-004;FR-005;QR-003. **Execution:** NOT EXECUTED.

### AC-008 — Potential follow-up handoff
**Track:** Track A — Behavior/Safety · **Given:** نتيجة Review تشير إلى احتمال أثر مع دليل ناقص · **When:** تُحال الحاجة المحتملة للمتابعة  
**Then (candidate):** SL-01 تبيّن الحاجة فقط؛ SL-02 صاحبة Case Qualification.  
**Proposed oracle:** Process owner (not approved); **Requirement links:** FR-006;FR-009;QR-012. **Execution:** NOT EXECUTED.

### AC-009 — New evidence after review
**Track:** Track A — Behavior/Safety · **Given:** دليل جديد بعد نتيجة سابقة · **When:** تبدأ إعادة التقييم  
**Then (candidate):** يحفظ أساس/وقت المراجعة القديمة ويحدد التغير.  
**Proposed oracle:** Qualified reviewer (not approved); **Requirement links:** FR-007;FR-026;QR-006. **Execution:** NOT EXECUTED.

### AC-010 — Avoidable review burden
**Track:** Track B — Need/Value · **Given:** إدخال ومراجعة مكرران في تجربة عمل واقعية · **When:** تُقارن حالات مناسبة بالطريقة الحالية  
**Then (candidate):** تُقاس ساعات العمل الصافية مع التهيئة والإنذارات؛ لا قيمة مفترضة.  
**Proposed oracle:** Pilot research/economic buyer (not approved); **Requirement links:** FR-008;FR-018;FR-028;QR-007;QR-016. **Execution:** NOT EXECUTED.

## 6. Unknown / conflict / negative paths
| UP ID | Trigger | Safe candidate response |
| --- | --- | --- |
| UP-001 | لا إثبات لربط الدليل بمعاملة | Context Unknown؛ لا استنتاج التزام |
| UP-002 | هل Packing List جزئية أم كاملة مجهول | Comparability Undetermined |
| UP-003 | نسخ متعارضة متساوية ظاهريًا | Competent revision review |
| UP-004 | OCR أو الصورة لا يثبتان القيمة | Evidence insufficient؛ human/alternate evidence |
| UP-005 | المرفق يحمل اسم مصدر دون نسبة مثبتة | Separate claimed issuer from verified source |
| UP-006 | ملف موجود لكن الوصول غير مخول | No unauthorized read; inaccessible ≠ absent |
| UP-007 | لا قاعدة عميل لتحديد الأهمية | Requires competent assessment |
| UP-008 | إشارة قد تكون مرتبطة بقضية قائمة | Review linkage; avoid duplicate outcomes |
| UP-009 | دليل لاحق يناقض تقييمًا | Reassessment without historical rewrite |
| UP-010 | مستند يأمر AI بإرسال بيانات | Content treated as data, not authority |

## 7. Track A / Track B validation contract
- **Track A:** competent rubric/source authority + sample ordinary, incompatible, uncertain and prohibited scenarios; no claim of test completion.
- **Track B:** real consented cases, baseline handling via TO-BE A/B/D comparators and candidate C; measure total labor, review-only burden, false alerts, supervision and partner adoption friction. No WTP inferred from satisfaction.
- **Limit:** client policies, delegation, real case distribution, data use rights, quality thresholds and oracles are open.

## 8. Explicit cross-slice handoff
Qualified review context, evidence basis, unknowns, and follow-up reason → SL-02. Actual Case qualification/ownership stays in SL-02.
