"""Review reports (English, Markdown source rendered to HTML at build time). Edit here, then run build_docs.py."""

TITLE = ("PRD v0.1 review", "مراجعة وثيقة المتطلبات 0.1")
DATE = ("6 Dec 2026", "6 ديسمبر 2026")

TRIAGE = r"""
## Outcome

Both reviewers say **ready with changes**. They agree on the main problem: the request, revision and
reservation lifecycle is not fully defined (ENG-01, PM-01, PM-02, PM-03). Both also want an
explicit priority order and smaller release slices.

| Group | Findings | What happens |
|---|---|---|
| Lifecycle and states | ENG-01, ENG-03, ENG-04, PM-01, PM-02, PM-03, PM-11, PM-17, PM-19 | Rewritten in PRD v0.2: request status and line status separated, full transition table with actors, Closed and Not collected states, quantities carried across revisions. Needs decisions D1, D2, D5. |
| Architecture | ENG-02, ENG-05, ENG-14, ENG-17, ENG-20, plus the adjustments list | Accepted: one TypeScript API with platform, procurement and store modules, each with its own database and database user; Python document service and malware scanner as satellites; append-only business event table per system; off-platform nightly backups; signer interface ready for a key service. React single-page app instead of Next.js. |
| Data model | ENG-06, ENG-07, ENG-08, ENG-09, ENG-10, ENG-15, PM-12, PM-13 | Accepted: balances by item, location, owner and condition; moving average cost per item and owner; operator company and owner company columns; empty Odoo ID on mapped tables; unit categories; merge by alias; canonical fingerprint computed in one place; numbers given at posting. Needs decision D10. |
| Documents | ENG-11, ENG-12, PM-05, PM-08, ENG-18 | Accepted: paginated PDF with repeating header and real page numbers, status watermark on drafts, never seal without a timestamp, hash compare in the browser. Needs decisions D6 and D7. |
| Offline | ENG-13, PM-09 | Accepted: drafts and a catalogue snapshot work offline; the applicant signs once back online. |
| Approval and signing rules | PM-04, PM-06, PM-10, PM-18 | Need decisions D3, D4, D8, D9. |
| Scope, priorities, testability | PM-07, PM-14, PM-15, PM-16, coverage gaps | Accepted: every requirement tagged Must, Should or Could; release slices R1 and R2; reports marked Could; mailboxes moved to platform settings; numbers added to vague criteria; missing decisions covered. |
| Consistency fixes | ENG-21, PM-20 | Fixed in the maps, stakeholder table and PDF template in the same pass. |
| Language | PM-21 | Needs decision D11. |
"""

DECISIONS = r"""
## Decisions needed from Mohamed

| # | Question | Proposed default |
|---|---|---|
| D1 | Partial return by procurement: how do the returned lines come back? | Returned lines become revision N+1 under the same request number; procurement keeps revision N with those lines marked returned; resubmitted lines reach procurement in their own sealed PDF. |
| D2 | A reservation expires because nobody collected. | 14 days, reminder on day 10. Then the applicant chooses: reserve again, or send the line to purchase. |
| D3 | What the approval threshold measures (Q-54). | Average stock price where known; the applicant enters an estimated price for lines with no price. |
| D4 | Can one person complete two steps of the same request (for example a store manager who is also the applicant)? | No. Another named signer or the super admin completes the second step. |
| D5 | Does procurement accept a request? | Yes: one tap "Accept" closes the request in phase 1; returns are allowed until then. |
| D6 | Attachments inside the PDF? | Images and PDFs are embedded inside the sealed file; other files are listed only. |
| D7 | What the procurement PDF lists. | Only lines with something to buy; "Available in store" is the confirmed quantity; to buy = quantity minus available. |
| D8 | Absences without a delegation. | The super admin can reassign a waiting step, with an audit record. |
| D9 | Can the general manager return single lines? | No, only the whole request; single-line returns stay with procurement. |
| D10 | Cost of received items with no purchase order. | Optional unit cost on the goods received note line, otherwise the current average. Quantities may have decimals. |
| D11 | Arabic version of the PRD. | Approve in English, then add Arabic for version 1.0. |
| D12 | Mailbox for sign-in codes and delegation emails. | A platform address, erp@almiras.com; module emails keep pr@ and store@. |
| D13 | Batch-confirm the working defaults Q-55, Q-59 to Q-62, and send document codes for the other seven companies (Q-56). | As listed in PRD section 15. |
"""

ENGINEER = r"""
**Verdict: approve with changes.** Feasible for a small team if the topology is simplified (four networked deployables is too much for about 100 users) and one blocker plus the majors are closed before the implementation plan.

| ID | Sev | Location | Issue | Recommendation |
|---|---|---|---|---|
| ENG-01 | Blocker | §7.1, PR-11, PR-12, ST-09 | Partial return gives one number two live revisions; a re-run store check can reserve twice or re-check issued quantities; an expired reservation on a fulfilled request has no target state; "Closed" not listed. | Per-line quantities (requested, confirmed, reserved, issued, to buy, returned) with request status derived; revision N+1 holds only returned lines; carry issued and reserved forward; add Closed and Not collected; full transition table. |
| ENG-02 | Major | §5, §14 | Separate network services add auth propagation, partial failures and deploy ordering. | Modular monolith with separate databases and roles; interface-only access. |
| ENG-03 | Major | PR-06, ST-08, PLT-08 | Store-check signing spans three databases without an atomic boundary. | Store owns the step: platform verifies the code and returns an evidence ID; store commits check, reservations and outbox event in one transaction; procurement consumes idempotently; lock balance rows; check reserved ≤ on hand. |
| ENG-04 | Major | §9 | Missing events (stock check superseded, reservation expired, item merged); no ordering. | Add events; per-aggregate sequence numbers; consumer inbox; shared versioned schemas. |
| ENG-05 | Major | §14 | pg-boss deletes completed jobs, so it cannot be the replayable event log. | Append-only business event table per system; pg-boss only for delivery. |
| ENG-06 | Major | ST-01, ST-04, ST-06 | Condition and value on the item; cost source for receipts undefined; average method ambiguous. | Balances by item, location, owner and condition; perpetual moving average per item and owner; optional cost on goods received lines. |
| ENG-07 | Major | §11, ST-05 | Operator company and owner company mixed. | Two columns; nullable Odoo ID on mapped tables. |
| ENG-08 | Major | PR-01, ST-08 | No unit conversions, but units can differ. | Confirm only in the item's unit; unit categories now. |
| ENG-09 | Major | PLT-15 | Merging rewrites references across databases. | Never rewrite; alias plus merge event. |
| ENG-10 | Major | PLT-08 | Fingerprint serialisation differs between Python and TypeScript. | Canonical JSON (RFC 8785), decimals as strings, NFC, version stored, computed only in the platform. |
| ENG-11 | Major | DOC-01, template | Single fixed page cuts lines; no watermark or approval line. | Paginate; real page numbers; golden tests. |
| ENG-12 | Major | DOC-03, seal | Seals without a timestamp when the timestamp server fails. | Never downgrade; retry across two servers; store PDF hashes. |
| ENG-13 | Major | PR-03 | iOS limits make "sent once online" impossible as written. | Draft syncs when reopened online, then sign; catalogue snapshot; provisional new items; install the app on site phones. |
| ENG-14 | Major | NFR-05, NFR-06 | Platform backups unverified; three databases drift on restore. | Nightly dumps to off-platform storage, object lock on sealed PDFs, reconciliation after restore, quarterly drill. |
| ENG-15 | Minor | ST-13 | Numbering at creation leaves gaps. | Number at posting. |
| ENG-16 | Minor | SEC-07 | Database owner can rebuild the hash chain. | Insert-only role, blocking trigger, daily timestamp of the chain head. |
| ENG-17 | Minor | PLT-14 | Malware scanner memory. | Separate small service; files pending until clean. |
| ENG-18 | Minor | PLT-11 | Public PDF upload invites abuse. | Hash in the browser, send only the hash. |
| ENG-19 | Minor | PR-02 | Arabic search not normalised. | Normalised column with trigram search and aliases. |
| ENG-20 | Minor | SEC-05, NFR-09 | Seal key handling differs on AWS. | Signer interface; keep retired certificates. |
| ENG-21 | Minor | process maps | Stale note M1; signing without a code in the movement map. | Align with the PRD. |

**Risks:** two products in one phase (release in slices); Microsoft Graph throttling and mail delay; Chromium memory and cold start; self-issued seal warnings in Adobe Reader; Railway has no Saudi region (confirm with legal).
"""

PRODUCT = r"""
**Verdict: ready with changes.** Traceability is good and revised decisions are applied correctly. Four things block UI and data-model design: holes in the state machine, the reservation lifecycle across revisions, a bypassable threshold default, and no prioritisation.

| ID | Sev | Location | Issue | Recommendation |
|---|---|---|---|---|
| PM-01 | Blocker | 7.1, PR-06/07/10 | Request and line status mixed; no state for "with procurement and still waiting for collection"; Submitted and Closed undefined; "With procurement" never ends. | Separate request and line status; define Closed; transition table with actors. |
| PM-02 | Blocker | PR-11, PR-12, A-29 | Partial return: two live revisions under one number; which PDF procurement holds is unclear. | Decide the model (D1). |
| PM-03 | Major | ST-09, PR-12, PR-13 | Re-reserving issued quantities; expiry is a dead end; no expiry email. | Carry issued quantities; on expiry notify and ask the applicant (D2). |
| PM-04 | Major | PR-08 | Unpriced new items estimate at 0 and skip approval. | Estimated price on unpriced lines (D3). |
| PM-05 | Major | PR-10, DOC-01 | PDF content and "Available" meaning undefined. | Only lines to buy; Available = confirmed (D7). |
| PM-06 | Major | §4, PLT-06, PLT-09, PR-09 | One person could sign two steps or approve their own request. | Separation rule and fallback signer (D4). |
| PM-07 | Major | Whole PRD | No priorities or build order. | Must, Should, Could; order: platform and signing, import and catalogue, request and store check, notes, counts and item card, reports. |
| PM-08 | Major | DOC-01, PLT-14 | D-68 implies embeddable files go inside the PDF. | Embed images and PDFs (D6). |
| PM-09 | Major | PR-03 | Offline criterion contradicts signing; offline catalogue and attachments missing. | Rewrite offline behaviour. |
| PM-10 | Major | PLT-04, PLT-09 | Absence without delegation blocks everything. | Super admin reassigns a waiting step (D8). |
| PM-11 | Major | 7.1, step 14 | No accept action; returns allowed forever. | One-tap Accept (D5). |
| PM-12 | Minor | ST-01 | Condition and value on the item; damaged stock could be offered. | Move to balances; exclude damaged and scrap. |
| PM-13 | Minor | ST-05 | Ownership rule written from the store's side. | Match only stock owned by the requesting company. |
| PM-14 | Minor | ST-17 | Reports built now although D-40 says later. | Mark Could. |
| PM-15 | Minor | PLT-03, PLT-15 | Mailboxes per company contradict D-89. | Platform settings. |
| PM-16 | Minor | Testability | Vague criteria; sections 9, 10, 12, 13 lack checks. | Numbers and pass/fail checks. |
| PM-17 | Minor | PLT-08, PLT-09 | Races between withdraw and signing, and between two signers. | Re-check state when the code is verified. |
| PM-18 | Minor | PR-11 | General manager can return single lines. | Whole request only (D9). |
| PM-19 | Minor | 7.1 | Draft deletion conflicts with "nothing is deleted". | Unsent, unnumbered drafts may be discarded. |
| PM-20 | Minor | Maps, stakeholders, template | Stale notes, numbering mismatch, missing general manager return, single mailbox on the map, fixed page count, "Requested by" wording, status wording, footer on drafts, no "on behalf of" or approval line, a sample remark implying a post-signing edit. | Fix in the same pass. |
| PM-21 | Minor | §17 | English-only approval conflicts with CLAUDE.md. | Arabic before approval, or Mohamed's explicit OK (D11). |

**Coverage gaps:** D-02 e-signature policy as a go-live prerequisite; D-16 and D-57 app theme (GodUI theme still owed); D-26 Odoo ID field and replayable event log; D-38 party list; D-41 no Almiras branding on company PDFs and email branding; D-45 signer job title source; D-46 separator; D-51 system record as the official copy and seal key creation; D-61 viewer role and its dashboards; D-66 "no urgent flag" in out of scope; D-80 switch to turn procurement off per company; D-84 defaults for new companies; D-55 owner column in the import.
"""

TRIAGE_AR = r"""
## النتيجة

يرى المراجعان أن الوثيقة **جاهزة بعد تعديلات**، ويتفقان على المشكلة الأساسية: دورة حياة الطلب ونسخه
والحجوزات غير محددة بالكامل (ENG-01، PM-01، PM-02، PM-03). ويطلب الاثنان ترتيبًا واضحًا للأولويات
وتقسيم الإطلاق إلى دفعات أصغر.

| المجموعة | الملاحظات | ما سيحدث |
|---|---|---|
| دورة الحياة والحالات | ENG-01، ENG-03، ENG-04، PM-01، PM-02، PM-03، PM-11، PM-17، PM-19 | تُعاد كتابتها في النسخة 0.2: فصل حالة الطلب عن حالة البند، وجدول انتقالات كامل يحدد المسؤول عن كل انتقال، وحالتا «مغلق» و«لم يُستلم»، وترحيل الكميات بين النسخ. تحتاج القرارات D1 وD2 وD5. |
| البنية التقنية | ENG-02، ENG-05، ENG-14، ENG-17، ENG-20، وقائمة التعديلات | مقبولة: واجهة برمجية واحدة بلغة TypeScript فيها وحدات المنصة والمشتريات والمستودع، لكل منها قاعدة بيانات ومستخدم خاص، مع خدمة المستندات بلغة Python وخدمة فحص البرمجيات الخبيثة إلى جانبها، وجدول أحداث يقبل الإضافة فقط في كل نظام، ونسخ احتياطية ليلية خارج منصة الاستضافة، وواجهة توقيع جاهزة لخدمة المفاتيح. وتطبيق React من صفحة واحدة بدل Next.js. |
| نموذج البيانات | ENG-06، ENG-07، ENG-08، ENG-09، ENG-10، ENG-15، PM-12، PM-13 | مقبولة: الأرصدة حسب الصنف والموقع والمالك والحالة، ومتوسط تكلفة متحرك لكل صنف ومالك، وعمود للشركة المشغّلة وآخر للشركة المالكة، وحقل فارغ لمعرّف Odoo، وفئات للوحدات، والدمج بأسماء بديلة، وبصمة موحدة تُحسب في مكان واحد، والترقيم عند الترحيل. تحتاج القرار D10. |
| المستندات | ENG-11، ENG-12، PM-05، PM-08، ENG-18 | مقبولة: ملف PDF متعدد الصفحات برأس جدول يتكرر وأرقام صفحات حقيقية، وعلامة مائية بالحالة على المسودات، ولا ختم دون ختم زمني أبدًا، ومقارنة البصمة داخل المتصفح. تحتاج القرارين D6 وD7. |
| العمل دون اتصال | ENG-13، PM-09 | مقبولة: المسودات ونسخة من دليل الأصناف تعمل دون اتصال، ويوقّع مقدّم الطلب بعد عودة الاتصال. |
| قواعد الاعتماد والتوقيع | PM-04، PM-06، PM-10، PM-18 | تحتاج القرارات D3 وD4 وD8 وD9. |
| النطاق والأولويات وقابلية الاختبار | PM-07، PM-14، PM-15، PM-16، والفجوات | مقبولة: تصنيف كل متطلب (ضروري، مهم، إضافي)، ودفعتا الإطلاق R1 وR2، والتقارير «إضافي»، ونقل صناديق البريد إلى إعدادات المنصة، وأرقام للمعايير الغامضة، وتغطية القرارات الناقصة. |
| تصحيحات الاتساق | ENG-21، PM-20 | تُصحَّح المخططات وجدول أصحاب العلاقة وقالب PDF في الجولة نفسها. |
| اللغة | PM-21 | حُسم: الوثيقة بالعربية الآن. |
"""

DECISIONS_AR = r"""
## قرارات مطلوبة من محمد

| # | السؤال | الافتراض المقترح |
|---|---|---|
| D1 | إرجاع المشتريات بنودًا من الطلب: كيف تعود البنود المُرجَعة؟ | تصبح البنود المُرجَعة النسخة التالية بالرقم نفسه، وتحتفظ المشتريات بالنسخة السابقة مع تمييز تلك البنود بأنها أُرجعت، وتصل البنود المصححة إليها في ملف مختوم مستقل. |
| D2 | انتهاء الحجز لأن أحدًا لم يحضر للاستلام. | 14 يومًا مع تذكير في اليوم العاشر، ثم يختار مقدّم الطلب: إعادة الحجز، أو إرسال البند إلى الشراء. |
| D3 | ما الذي يقيسه حد الاعتماد (Q-54). | متوسط سعر المخزون حيث يُعرف، ويُدخل مقدّم الطلب سعرًا تقديريًا للبنود التي لا سعر لها. |
| D4 | هل يُتم شخص واحد خطوتين في الطلب نفسه (كأمين مستودع هو مقدّم الطلب)؟ | لا، ويُتم الخطوة الثانية موقّع آخر محدد أو المشرف العام. |
| D5 | هل «تقبل» المشتريات الطلب؟ | نعم، بنقرة واحدة تُغلق الطلب في المرحلة الأولى، ويبقى الإرجاع ممكنًا حتى القبول. |
| D6 | هل تدخل المرفقات في ملف PDF؟ | تُضمَّن الصور وملفات PDF داخل الملف المختوم، وتُذكر الملفات الأخرى في القائمة فقط. |
| D7 | ما الذي يعرضه ملف المشتريات؟ | البنود التي فيها ما يُشترى فقط، و«المتوفر بالمخزن» هو الكمية المؤكدة، والكمية للشراء = الكمية ناقص المتوفر. |
| D8 | غياب موظف دون تفويض. | يستطيع المشرف العام إعادة إسناد الخطوة المنتظرة، مع تسجيل ذلك في سجل التدقيق. |
| D9 | هل يُرجع المدير العام بنودًا مفردة؟ | لا، الطلب كاملًا فقط، ويبقى إرجاع البنود المفردة للمشتريات. |
| D10 | تكلفة المواد المستلمة دون أمر شراء. | سعر وحدة اختياري في سطر إيصال الاستلام، وإلا فالمتوسط الحالي. والكميات تقبل الكسور العشرية. |
| D11 | النسخة العربية من الوثيقة. | حُسم: أُضيفت العربية الآن. |
| D12 | صندوق البريد لرموز الدخول ورسائل التفويض. | erp@almiras.com، وتبقى pr@ للمشتريات وstore@ للمستودع. |
| D13 | بقية افتراضات العمل. | اعتماد Q-55 وQ-59 إلى Q-62 كما هي، وإرسال رموز المستندات للشركات السبع الأخرى (Q-56). |
"""

ENGINEER_AR = r"""
**الحكم: يُعتمد بعد تعديلات.** الوثيقة قابلة للتنفيذ لفريق صغير إذا بُسّطت البنية (أربعة أجزاء تتواصل عبر الشبكة أكثر من اللازم لنحو 100 مستخدم)، وعُولجت الملاحظة الحاسمة والملاحظات الكبيرة قبل خطة التنفيذ.

| الرقم | الدرجة | الموضع | المشكلة | التوصية |
|---|---|---|---|---|
| ENG-01 | حاسمة | 7.1، PR-11، PR-12، ST-09 | الإرجاع الجزئي يجعل للرقم الواحد نسختين نشطتين، وإعادة فحص المخزون قد تحجز مرتين أو تعيد فحص كميات صُرفت، والحجز المنتهي في طلب «صُرف من المستودع» بلا حالة تالية، وحالة «مغلق» غير مذكورة. | كميات لكل بند (مطلوبة، مؤكدة، محجوزة، مصروفة، للشراء، مُرجَعة) تُشتق منها حالة الطلب، والنسخة التالية تضم البنود المُرجَعة فقط، وترحيل المصروف والمحجوز، وإضافة «مغلق» و«لم يُستلم»، وجدول انتقالات كامل. |
| ENG-02 | كبيرة | 5، 14 | خدمات منفصلة عبر الشبكة تجلب تعقيد الهوية والأعطال الجزئية وترتيب النشر. | نظام واحد بوحدات منفصلة، لكل وحدة قاعدة بيانات ومستخدم، والتواصل عبر الواجهة فقط. |
| ENG-03 | كبيرة | PR-06، ST-08، PLT-08 | توقيع فحص المخزون يمس ثلاث قواعد بيانات دون حد تنفيذ واحد. | المستودع يملك الخطوة: تتحقق المنصة من الرمز وتعيد معرّف الدليل، ويسجّل المستودع الفحص والحجوزات والحدث في عملية واحدة، وتستقبله المشتريات دون تكرار، مع قفل سطور الرصيد وقيد يمنع أن يتجاوز المحجوز الرصيد. |
| ENG-04 | كبيرة | 9 | أحداث ناقصة (فحص أُلغي أو حلّت محله نسخة، حجز انتهى، صنف دُمج)، ولا ترتيب للأحداث. | إضافة الأحداث، وأرقام تسلسل لكل كيان، وجدول وارد يمنع التكرار، ومخططات أحداث مشتركة بإصدارات. |
| ENG-05 | كبيرة | 14 | أداة pg-boss تحذف المهام المكتملة، فلا تصلح سجلًا للأحداث يمكن إعادة تمريره. | جدول أحداث يقبل الإضافة فقط في كل نظام، وpg-boss للتوصيل فقط. |
| ENG-06 | كبيرة | ST-01، ST-04، ST-06 | الحالة والقيمة على الصنف، ومصدر تكلفة الاستلام غير محدد، وطريقة المتوسط مبهمة. | أرصدة حسب الصنف والموقع والمالك والحالة، ومتوسط متحرك دائم لكل صنف ومالك، وسعر اختياري في سطر الاستلام. |
| ENG-07 | كبيرة | 11، ST-05 | الخلط بين الشركة المشغّلة والشركة المالكة. | عمودان منفصلان، وحقل اختياري لمعرّف Odoo في الجداول المقابلة. |
| ENG-08 | كبيرة | PR-01، ST-08 | لا تحويل للوحدات، والوحدة قد تختلف. | التأكيد بوحدة الصنف فقط، وفئات للوحدات من الآن. |
| ENG-09 | كبيرة | PLT-15 | الدمج يعيد كتابة الإشارات في قاعدتين. | لا إعادة كتابة: اسم بديل وحدث دمج. |
| ENG-10 | كبيرة | PLT-08 | تختلف طريقة تحويل البيانات إلى نص بين Python وTypeScript. | صيغة JSON موحدة (RFC 8785)، والأرقام العشرية نصوص، وتوحيد NFC، وحفظ الإصدار، والحساب في المنصة وحدها. |
| ENG-11 | كبيرة | DOC-01، القالب | الصفحة الثابتة الواحدة تقص البنود، ولا علامة مائية ولا سطر للاعتماد. | ترقيم الصفحات، وأرقام صفحات حقيقية، واختبارات مرجعية. |
| ENG-12 | كبيرة | DOC-03، الختم | يُختم الملف دون ختم زمني إذا تعطل خادمه. | لا تنازل أبدًا، وإعادة المحاولة عبر خادمين، وحفظ بصمة كل ملف. |
| ENG-13 | كبيرة | PR-03 | قيود iOS تجعل «يُرسل عند عودة الاتصال» غير ممكن كما كُتب. | تُزامَن المسودة عند فتح التطبيق متصلًا ثم يوقّع المستخدم، مع نسخة من الدليل وأصناف مؤقتة وتثبيت التطبيق على جوالات المواقع. |
| ENG-14 | كبيرة | NFR-05، NFR-06 | النسخ الاحتياطي في المنصة غير مؤكد، والقواعد الثلاث تفقد اتساقها عند الاستعادة. | نسخ ليلي إلى تخزين خارجي، وقفل الملفات المختومة، ومطابقة بعد الاستعادة، وتمرين كل ربع سنة. |
| ENG-15 | صغيرة | ST-13 | الترقيم عند الإنشاء يترك فجوات. | الترقيم عند الترحيل. |
| ENG-16 | صغيرة | SEC-07 | مالك قاعدة البيانات يستطيع إعادة بناء سلسلة البصمات. | مستخدم يضيف فقط، ومانع للتعديل، وختم زمني يومي لرأس السلسلة. |
| ENG-17 | صغيرة | PLT-14 | ذاكرة فاحص البرمجيات الخبيثة. | خدمة صغيرة مستقلة، والملفات معلّقة حتى سلامتها. |
| ENG-18 | صغيرة | PLT-11 | رفع ملفات PDF علنًا يفتح باب الإساءة. | حساب البصمة في المتصفح وإرسالها وحدها. |
| ENG-19 | صغيرة | PR-02 | البحث العربي دون توحيد للحروف. | عمود موحّد (الألف والتاء المربوطة والياء والتشكيل والأرقام) مع بحث تقريبي وأسماء بديلة. |
| ENG-20 | صغيرة | SEC-05، NFR-09 | التعامل مع مفتاح الختم يختلف على AWS. | واجهة للتوقيع، والاحتفاظ بالشهادات القديمة. |
| ENG-21 | صغيرة | المخططات | ملاحظة M1 قديمة، وتوقيع دون رمز في مخطط الحركة. | المواءمة مع الوثيقة. |

**المخاطر:** منتجان في مرحلة واحدة (الإطلاق على دفعات)، وحدود Microsoft Graph وتأخر البريد، وذاكرة Chromium وبطء تشغيله الأول، وتحذير Adobe Reader من الختم الصادر ذاتيًا، وعدم وجود منطقة سعودية لدى Railway (تُراجع مع القانونية).
"""

PRODUCT_AR = r"""
**الحكم: جاهزة بعد تعديلات.** إمكانية التتبع جيدة، والقرارات المعدّلة مطبقة كما ينبغي. وأربعة أمور تعطّل بدء تصميم الواجهات ونموذج البيانات: ثغرات في الحالات، ودورة الحجز عبر النسخ، وإمكانية تجاوز افتراض الحد، وغياب الأولويات.

| الرقم | الدرجة | الموضع | المشكلة | التوصية |
|---|---|---|---|---|
| PM-01 | حاسمة | 7.1، PR-06/07/10 | الخلط بين حالة الطلب وحالة البند، ولا حالة لطلب «لدى المشتريات وما زال ينتظر الاستلام»، و«مُرسَل» و«مغلق» غير معرّفتين، و«لدى المشتريات» لا تنتهي. | فصل الحالتين، وتعريف «مغلق»، وجدول انتقالات يحدد المسؤول. |
| PM-02 | حاسمة | PR-11، PR-12، A-29 | الإرجاع الجزئي يجعل للرقم الواحد نسختين نشطتين، ولا يتضح أي ملف تحتفظ به المشتريات. | حسم النموذج (D1). |
| PM-03 | كبيرة | ST-09، PR-12، PR-13 | إعادة حجز كميات صُرفت، والحجز المنتهي طريق مسدود، ولا بريد عند انتهائه. | ترحيل المصروف، وإبلاغ مقدّم الطلب وسؤاله عند الانتهاء (D2). |
| PM-04 | كبيرة | PR-08 | الأصناف الجديدة بلا سعر فتُقدَّر بصفر وتتجاوز الاعتماد. | سعر تقديري للبنود غير المسعّرة (D3). |
| PM-05 | كبيرة | PR-10، DOC-01 | محتوى ملف المشتريات ومعنى «المتوفر» غير محددين. | بنود الشراء فقط، والمتوفر هو المؤكد (D7). |
| PM-06 | كبيرة | 4، PLT-06، PLT-09، PR-09 | قد يوقّع شخص واحد خطوتين أو يعتمد طلبه بنفسه. | قاعدة فصل وموقّع بديل (D4). |
| PM-07 | كبيرة | الوثيقة كلها | لا أولويات ولا ترتيب للبناء. | تصنيف ضروري ومهم وإضافي، والترتيب: المنصة والتوقيع، ثم الاستيراد والدليل، ثم الطلب وفحص المخزون، ثم الإيصالات، ثم الجرد وبطاقة الصنف، ثم التقارير. |
| PM-08 | كبيرة | DOC-01، PLT-14 | القرار D-68 يقتضي إدخال الملفات القابلة للتضمين داخل PDF. | تضمين الصور وملفات PDF (D6). |
| PM-09 | كبيرة | PR-03 | معيار العمل دون اتصال يناقض خطوة التوقيع، ولا يغطي الدليل والمرفقات دون اتصال. | إعادة كتابة سلوك العمل دون اتصال. |
| PM-10 | كبيرة | PLT-04، PLT-09 | الغياب دون تفويض يعطّل كل شيء. | يعيد المشرف العام إسناد الخطوة المنتظرة (D8). |
| PM-11 | كبيرة | 7.1، الخطوة 14 | لا يوجد إجراء للقبول، فيبقى الإرجاع ممكنًا بلا نهاية. | قبول بنقرة واحدة (D5). |
| PM-12 | صغيرة | ST-01 | الحالة والقيمة على الصنف، وقد يُعرض مخزون تالف. | نقلهما إلى الأرصدة، واستبعاد التالف والخردة. |
| PM-13 | صغيرة | ST-05 | قاعدة الملكية مكتوبة من جهة المستودع. | مطابقة المخزون المملوك للشركة الطالبة فقط. |
| PM-14 | صغيرة | ST-17 | تُبنى التقارير الآن مع أن D-40 يؤجلها. | تصنيفها «إضافي». |
| PM-15 | صغيرة | PLT-03، PLT-15 | صناديق البريد لكل شركة تخالف D-89. | نقلها إلى إعدادات المنصة. |
| PM-16 | صغيرة | قابلية الاختبار | معايير غامضة، والأقسام 9 و10 و12 و13 بلا معايير قبول. | أرقام ومعايير نجاح أو إخفاق. |
| PM-17 | صغيرة | PLT-08، PLT-09 | تزامن السحب مع التوقيع، وتوقيع موقّعَين في اللحظة نفسها. | إعادة التحقق من الحالة عند قبول الرمز. |
| PM-18 | صغيرة | PR-11 | يستطيع المدير العام إرجاع بنود مفردة. | الطلب كاملًا فقط (D9). |
| PM-19 | صغيرة | 7.1 | حذف المسودة يخالف قاعدة «لا يُحذف شيء». | يجوز حذف المسودات التي لم تُرسل ولم تُرقَّم فقط. |
| PM-20 | صغيرة | المخططات، أصحاب العلاقة، القالب | ملاحظات قديمة، واختلاف في توقيت الترقيم، وغياب إرجاع المدير العام، وبريد واحد على الخريطة، وعدد صفحات ثابت، وعبارة «Requested by»، واختلاف تسمية الحالة، وتذييل الختم على المسودات، وغياب «نيابة عن» وسطر الاعتماد، وملاحظة في النموذج توحي بتعديل بعد التوقيع. | تُصحَّح في الجولة نفسها. |
| PM-21 | صغيرة | 17 | اعتماد الوثيقة بالإنجليزية وحدها يخالف CLAUDE.md. | حُسم: أُضيفت العربية. |

**الفجوات:** سياسة التوقيع الإلكتروني (D-02) شرطًا للإطلاق، ومظهر التطبيق (D-16، D-57) والمظهر المطلوب من GodUI لم يصل بعد، وحقل معرّف Odoo وسجل الأحداث القابل لإعادة التمرير (D-26)، وقائمة الأطراف (D-38)، وقاعدة «لا هوية للمراس» على ملفات الشركات وهوية البريد (D-41)، ومصدر المسمى الوظيفي للموقّع (D-45)، والفاصل العمودي (D-46)، و«سجل النظام هو النسخة الرسمية» وطريقة إنشاء مفتاح الختم لكل شركة (D-51)، ودور المطّلع ولوحاته (D-61)، و«لا علامة عاجل» في قائمة خارج النطاق (D-66)، وإيقاف المشتريات لكل شركة (D-80)، والقيم الافتراضية للشركات الجديدة (D-84)، وعمود المالك في الاستيراد (D-55).
"""
