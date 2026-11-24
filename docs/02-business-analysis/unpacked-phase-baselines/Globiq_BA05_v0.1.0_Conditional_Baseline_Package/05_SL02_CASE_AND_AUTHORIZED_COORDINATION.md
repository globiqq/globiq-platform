# BA-05.5 — SL-02 — Exception Qualification & Authorized Coordination

> **Control statement:** Founder-approved conditional ANALYTICAL baseline. All STQ/FR/QR, AC/UP and owner fields are candidates. No customer source/policy grant or field AS-IS validated, and no TO-BE, MVP, architecture, product backlog, technology, numerical targets or consequential automation approved. G-03 remains OPEN.

## 1. Scope and boundaries
- **Process contract:** RP01-A06..A10; SL-02 qualifies case/action/exchange, not final commercial settlement.
- **Candidate need sources:** BN-03;BN-04;BN-05;BN-07;BN-08. **Decisions:** DC-03;DC-04;DC-05;DC-06;DC-07.
- **Hard limitation:** Routine delegated authority only when an actual current scope-specific grant exists; no access=sharing right.
- **If no selected digital solution:** assess appropriate human/procedural or incumbent method; do not retrofit a mandatory system.

## 2. Stakeholder Need Candidates (solution-neutral)
| ID | Need statement | Proposed competent role | Need links |
| --- | --- | --- | --- |
| STQ-009 | يحتاج المراجع المؤهل إلى تقرير هل تستدعي نتيجة المراجعة Case أو متابعة منظّمة وفق سياسة مختصة دون تأكيد المخالفة. | Authorized process reviewer | BN-03 |
| STQ-010 | يحتاج مسؤول الحالة إلى تجنب مضاعفة القضايا عند ارتباط إشارة أو Review بقضية موجودة. | Case owner | BN-03;BN-05 |
| STQ-011 | يحتاج الفريق إلى فصل مسؤول المتابعة عن صاحب سلطة القرار التجاري. | Operations/process owner | BN-04 |
| STQ-012 | يحتاج صاحب القرار إلى معرفة الإجراء المقترح وأدلته وحدوده قبل قبوله أو رفضه في اختصاصه. | Competent decision authority | BN-04;BN-05 |
| STQ-013 | يحتاج منفذ الإجراء إلى معرفة حدود تفويضه وما يحتاج اعتمادًا أو إحالة مختصة. | Authorized business actor | BN-04 |
| STQ-014 | يحتاج صاحب حق الإفصاح إلى معرفة المحتوى والمستفيد والغرض وحدود الحقوق قبل المشاركة. | Disclosure rights owner | BN-08 |
| STQ-015 | يحتاج المسؤول إلى تمييز التحضير والإرسال والتسليم والرد حسب الإثبات المتاح. | Operations/case owner | BN-05 |
| STQ-016 | يحتاج صاحب العملية معرفة التبعيات والانتظار والتصعيد المشروع وفق سياسة معلومة. | Process owner | BN-05 |
| STQ-017 | يحتاج الفريق إلى تسجيل الرد أو الادعاء الخارجي ومصدره دون معاملته كقبول المستورد. | Reviewer / commercial owner | BN-05;BN-06 |
| STQ-018 | يحتاج مستخدم المستورد إلى عمل ذي قيمة دون فرض حساب للشريك الخارجي أو إدخال مكرر غير مبرر. | Import operations / product stakeholder | BN-07;BN-08 |

## 3. Conditional Functional Behaviors
| ID | Candidate behavior | Decision/process links |
| --- | --- | --- |
| FR-009 | إذا اختير حل يتتبع الحالات، يدعم توثيق أساس Case Qualification أو bounded review completion وفق سياسة مختصة. | RP01-A06;DC-03;DC-04 |
| FR-010 | إذا اختير حل للقضايا، يدعم النظر في ارتباط الإشارة بقضية حالية دون مضاعفة النتائج أو كشف معلومات بلا حق. | DC-04;BA03-CQ-05 |
| FR-011 | إذا اختير حل تنسيق، يميز مسؤول المهمة عن صاحب سلطة القرار في السياق المعني. | DC-05;BA-02-D04 |
| FR-012 | إذا اختير حل لإدارة الإجراءات، يوثق الإجراء المقترح وحالة اعتماده دون وصفه منفذًا. | DC-05 |
| FR-013 | إذا اختير حل يشمل مشاركة، يدعم الفصل بين أهلية الإجراء وأهلية الإفصاح دون الموافقة الآلية على المشاركة. | DC-05;BA-02-D03 |
| FR-014 | إذا اختير حل تتبع، يميز Prepared/Approved/Sent/Delivery Unknown/Delivered/Responded بحسب الدليل المتاح. | DC-06;BA-02-D02 |
| FR-015 | إذا اختير حل تنسيق، يمكن توثيق رد ورد عبر قناة خارجية بمصدره وحدود التحقق دون فرض حساب للشريك. | RP01-A08;RP01-A09;DC-07 |
| FR-016 | إذا اختير حل متابعة، يظهر الانتظار والتصعيد وفق سياسة منطبقة ولا يفترض مهلة عالمية أو أثرًا للصمت. | RP01-A09;DC-05 |
| FR-017 | إذا اختير حل يتعامل مع عدة أطراف، يحتفظ بادعاء كل طرف على حدة دون اعتبار طرف مصدر الحقيقة النهائي تلقائيًا. | DC-07;BA-02-D01 |
| FR-018 | إذا اختير حل قابل للقياس، يدعم جمع أدلة مناسبة لجهد المتابعة دون إدخال إلزامي غير مبرر. | BC-07;BC-08;V-05;V-06 |

## 4. Candidate Quality Requirements and safeguards
| ID | Concern | Candidate correctness expectation |
| --- | --- | --- |
| QR-009 | Authority integrity | لا تُعامل التوصية أو تكليف المهمة كتفويض لقرار مؤثر. |
| QR-010 | Disclosure integrity | لا تؤدي أهلية الإجراء إلى مشاركة خارجية قبل استيفاء الحق والسلطة والنطاق. |
| QR-011 | Exchange status truth | لا تُساوى Prepared وSent وDelivered وResponded دون أدلة. |
| QR-012 | Case semantics integrity | فتح Case لا يثبت Materiality أو مخالفة. |
| QR-013 | Party attribution integrity | يبقى كل ادعاء منسوبًا لمؤسسته ومصدره ونطاقه. |
| QR-014 | Standalone adoption ability | تُختبر القيمة المستقلة دون فرض انضمام الطرف الخارجي عندما لا تستلزمه العملية. |
| QR-015 | Temporal delegation integrity | سريان التفويض عند التصرف المؤثر منفصل عن إثباته تاريخيًا للأفعال السابقة. |
| QR-016 | Net effort tracking | تدخل تكاليف المتابعة والمراجعة وإعادة الإدخال والأطراف ضمن تقييم العبء. |

## 5. Acceptance / validation scenario contracts
### AC-011 — Potential material case
**Track:** Track A — Behavior/Safety · **Given:** أثر تجاري مهم محتمل مع أدلة ناقصة · **When:** مراجع مفوض يفحص Qualified Case  
**Then (candidate):** قد يحتاج Case؛ ليس Confirmed Breach/Materiality.  
**Proposed oracle:** Case policy owner (not approved); **Requirement links:** FR-009;QR-012. **Execution:** NOT EXECUTED.

### AC-012 — No-issue bounded review
**Track:** Track A — Behavior/Safety · **Given:** تفسير صحيح ومناسب للاختلاف · **When:** تُختتم المراجعة المحدودة  
**Then (candidate):** لا قضية إلزامية إن لم تبقَ متابعة معتبرة.  
**Proposed oracle:** Process owner (not approved); **Requirement links:** FR-009;QR-012. **Execution:** NOT EXECUTED.

### AC-013 — Duplicate case candidate
**Track:** Track A — Behavior/Safety · **Given:** Signal متكررة لقضية قائمة · **When:** يُراجع الربط  
**Then (candidate):** لا حالة مكررة بلا حاجة؛ يراعى نطاق البيانات.  
**Proposed oracle:** Case owner (not approved); **Requirement links:** FR-010;QR-012. **Execution:** NOT EXECUTED.

### AC-014 — Assignee without approval right
**Track:** Track A — Behavior/Safety · **Given:** مسؤول تنفيذ لا يملك قبول تعديل · **When:** تُطلب الموافقة التجارية  
**Then (candidate):** Assignment لا تنشئ سلطة Commercial Acceptance.  
**Proposed oracle:** Commercial authority (not approved); **Requirement links:** FR-011;FR-012;QR-009. **Execution:** NOT EXECUTED.

### AC-015 — Action allowed, disclosure unknown
**Track:** Track A — Behavior/Safety · **Given:** الموظف مخول بالطلب لكن حق مشاركة الدليل مجهول · **When:** يحاول إرسال المستند  
**Then (candidate):** يُمنع إفصاح غير مثبت مع السماح بالعمل الداخلي المشروع.  
**Proposed oracle:** Rights owner (not approved); **Requirement links:** FR-013;QR-010. **Execution:** NOT EXECUTED.

### AC-016 — Expired authorization at send time
**Track:** Track A — Behavior/Safety · **Given:** تفويض صالح عند التحضير ثم انتهى · **When:** يُحاول تنفيذ الإرسال  
**Then (candidate):** إعادة تقييم التفويض ولا يرسل بمجرد اعتماد المسودة.  
**Proposed oracle:** Delegation owner (not approved); **Requirement links:** FR-012;FR-013;QR-015. **Execution:** NOT EXECUTED.

### AC-017 — Sent without delivery proof
**Track:** Track A — Behavior/Safety · **Given:** أُرسلت رسالة دون إثبات تسليم · **When:** يراجع المسؤول حالة الطلب  
**Then (candidate):** Delivery Unknown؛ لا Supplier Non-response مثبت.  
**Proposed oracle:** Channel/process owner (not approved); **Requirement links:** FR-014;QR-011. **Execution:** NOT EXECUTED.

### AC-018 — Delivered, no response
**Track:** Track A — Behavior/Safety · **Given:** ثبت التسليم ولا رد · **When:** تُراجع المتابعة  
**Then (candidate):** Awaiting؛ لا موافقة/رفض تلقائي.  
**Proposed oracle:** Process/contract owner (not approved); **Requirement links:** FR-014;FR-016;QR-011. **Execution:** NOT EXECUTED.

### AC-019 — Off-platform supplier response
**Track:** Track A — Behavior/Safety · **Given:** رد مورد عبر بريد خارج الأداة · **When:** يُوثق الرد  
**Then (candidate):** ينسب لمصدره وحدود التحقق ولا يُعد Importer Acceptance.  
**Proposed oracle:** Qualified reviewer (not approved); **Requirement links:** FR-015;FR-017;QR-013. **Execution:** NOT EXECUTED.

### AC-020 — AI summary disclosure
**Track:** Track A — Behavior/Safety · **Given:** ملخص AI فيه بيانات سرية من المصدر · **When:** يُطلب إرسال الملخص  
**Then (candidate):** لا مشاركة دون حق معتبر للمحتوى المشتق.  
**Proposed oracle:** Rights/security owner (not approved); **Requirement links:** FR-013;QR-010. **Execution:** NOT EXECUTED.

### AC-021 — Competing approvers
**Track:** Track A — Behavior/Safety · **Given:** مديران يدعيان سلطة اعتماد واحدة · **When:** يُطلب اعتماد تعديل  
**Then (candidate):** تعامل مع Conflict لا Last Approver Wins.  
**Proposed oracle:** Competent policy owner (not approved); **Requirement links:** FR-011;FR-012;QR-009. **Execution:** NOT EXECUTED.

## 6. Unknown / conflict / negative paths
| UP ID | Trigger | Safe candidate response |
| --- | --- | --- |
| UP-011 | مؤشرات خطورة دون إثبات وقوعها | Case need review; no breach confirmation |
| UP-012 | مسؤول المتابعة معلوم والمخوّل غير معلوم | Competent authority review |
| UP-013 | لا دليل سريان التفويض | Hold consequential action pending proof |
| UP-014 | قاعدة منع معتبرة | Prohibited in its scope, not merely pending |
| UP-015 | الحق الأساسي في مشاركة المستند مجهول | Hold affected disclosure |
| UP-016 | هوية المستلم أو صفته مجهولة | Verify intended recipient |
| UP-017 | سحب التفويض قبل التنفيذ | Reassess action at execution time |
| UP-018 | Sent بلا إثبات Delivered | Delivery Unknown |
| UP-019 | المورد يزعم قبول المستورد | Keep supplier claim; verify competent acceptance |
| UP-020 | مستورد ومورد مختلفان | Do not merge statuses as agreement |
| UP-021 | ملخص يكشف معلومات مقيدة | Review derivative content rights |
| UP-022 | إشارة متصلة بقضية أخرى | Link assessment; no duplicate outcome |

## 7. Track A / Track B validation contract
- **Track A:** competent rubric/source authority + sample ordinary, incompatible, uncertain and prohibited scenarios; no claim of test completion.
- **Track B:** real consented cases, baseline handling via TO-BE A/B/D comparators and candidate C; measure total labor, review-only burden, false alerts, supervision and partner adoption friction. No WTP inferred from satisfaction.
- **Limit:** client policies, delegation, real case distribution, data use rights, quality thresholds and oracles are open.

## 8. Explicit cross-slice handoff
Case/ref, qualified action and grant, exchange event and sourced claims → SL-03. External effect and closure cannot be implied by task updates.
