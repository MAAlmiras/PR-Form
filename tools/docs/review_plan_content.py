"""Plan gate review (PRD v0.2 and the phase 1 plan). Markdown rendered to HTML at build time. Edit here, then run build_docs.py."""

TITLE = ("Plan gate review", "مراجعة بوابة الخطة")
DATE = ("7 Dec 2026", "7 ديسمبر 2026")

TRIAGE = r"""
## Outcome

All three reviewers say **ready with changes**: the senior full-stack engineer (approve with changes),
the cybersecurity auditor (pass with conditions, no critical findings) and the product manager (ready with changes).
Every change that was clearly right is already in PRD v0.2 and the plan. Items that need a business decision are
written in as **working defaults** and listed below as PG-1 to PG-12 (PG-12 is now answered by D-57). Build phase 1A has started, since it does not depend on any of them.

| Group | Findings | What changed |
|---|---|---|
| Request model | ENG2-01 to 07, 09, 10; PM2-04 to 08, 10, 11 | Quantity buckets with database checks; request status derived from revisions; at most one open correction draft; whole returns keep reservations (PG-2); cancelling a correction releases what it owns; withdraw is a locked call to the store; reservations sit on balance rows; Riyadh calendar for numbers and days; "Stop request" as one action; Arabic label for "Fulfilled from store" fixed. |
| Plan shape | ENG2-12 to 16; PM2-01, 15, 16 | Nine build phases and two releases, store first (PG-1): 1A needs nothing from IT, 1B is the Microsoft 365 connection, the request work is split in two, screens are built with each API, delegation backend moved to signing, a go-live readiness checklist and UAT added, a theme fallback (PG-12, since answered by D-57). |
| Sign-in and sessions | SEC2-06, 07, 08, 09 | Tenant-specific sign-in with full token checks, users matched on tenant and object ID, absolute session limit, device tokens with their own secret, full code limits, MFA through Conditional Access (PG-8). |
| Mail | SEC2-03, 05; ENG2-17 | Separate certificate-based app registration for mail; Mail.Send only through Exchange RBAC for the three mailboxes; no copy in Sent Items; no delegates on function mailboxes. |
| Signing window | SEC2-01 | Same user, session and device; one company; at most 10 notes; handover screen with no navigation; confirmation per note (PG-6). |
| Super admin power | SEC2-02; PM2-09 | No self-reassignment or self-role change; a deputy store signer per company; the super admin never signs business steps (PG-4). |
| Documents and files | SEC2-10 to 15; ENG2-11, 18 | Full fingerprint with decimals as strings; random server-side verification tokens; no sealing without a timestamp, PAdES B-LT; files typed by content, PDFs cleaned, no SVG; sealed files in an off-platform locked bucket; the document service renders offline and never computes the fingerprint. |
| Privacy | SEC2-11, 17, 18 | Public verification shows roles and times, names after sign-in (PG-7); notice before the counterpart photo, limited viewers (PG-7); made-up data on staging until it is hardened (PG-9). |
| Store scope | PM2-02, 03, 12 | New Must stock list (ST-19); item card raised to Must; quantity re-import only until the first posted note; interim stock corrections (PG-5); moving average replaces the year's average (PG-10). |
| Testability and tech | ENG2-19, 20; SEC2-19; PM2-14, 17 | Kysely with plain SQL migrations instead of Drizzle; measurable performance checks; reconciliation checks listed; INT, NFR and SEC tagged Must; environment variables completed; D-46 separator and all landing screens in the criteria. |
| Stale text | PM2-13 | Fixed on the concept board, the stakeholder map and the process page. |
"""

DECISIONS = r"""
## Questions for Mohamed

Reply with the number and yes, or a change. Work continues on the defaults until then.

| # | Question | Working default |
|---|---|---|
| PG-1 | Release in two slices, the store first? | Yes. R1: store (import, stock list, notes) goes live at Lizam first. R2: purchase requests. |
| PG-2 | When procurement returns a whole request, does the applicant keep the stock reserved for it? | Yes, as with a partial return; the 14-day clock keeps running. |
| PG-3 | A "Not collected" quantity where the applicant never answers. | Released automatically 7 days later, with an email. The store manager can release earlier with a reason. At most two re-reservations. Days are calendar days, Riyadh time. |
| PG-4 | The store manager is also the applicant. Who signs the stock check? | A named deputy store signer for each company. The super admin never signs or accepts business steps (this revises D-97). Two named super admins. |
| PG-5 | How is stock corrected before stock counts arrive in phase 2? | Quantities can be re-imported until the first posted note. After that, a signed goods received or issue note against a "Stock correction" party, with a reason. |
| PG-6 | The 15-minute signing window for store notes (D-106). | Keep it, capped at 10 notes, same phone and session, with the handover screen locked to the signature pad. |
| PG-7 | Privacy: the public verification page, and counterpart photos. | Public page shows signer roles and times; names after sign-in. Counterparts see a short notice before the photo; only the store manager, the applicant and the super admin see photos; kept 10 years with the record. |
| PG-8 | Microsoft 365 set-up and key ownership. | IT creates two app registrations (sign-in; mail with a certificate), scopes Mail.Send to erp@, pr@ and store@, and adds MFA through Conditional Access. Mohamed names who holds the offline copy of the seal keys and who owns the erp@ mailbox. |
| PG-9 | Real Lizam data on staging before go-live hardening? | No. Made-up data until staging has production-level access limits and backups. |
| PG-10 | Valuation method (Q-40). | Perpetual moving average per item and owner, replacing the year's average in D-75; confirm with accounting later. |
| PG-11 | Cutover from paper. | Paper documents in progress finish on paper; system numbering starts at 0001 at go-live. |
| PG-12 | GodUI theme timing (D-57). | Answered by D-57 on 7 Dec: GodUI components on shadcn/ui, skinned with the Almiras design system as Tailwind tokens. No answer needed. |
| PG-13 | Microsoft 365 is connected last (D-108), but the store goes live first (PG-1). Does the store go-live wait until everything is built, or do we connect Microsoft 365 just before the store go-live? | Connect Microsoft 365 just before the store go-live (R1), once the store part is built and running on staging; requests follow on the same connection. |

**Also needed, not decisions:** the Lizam inventory Excel file; the go-ahead to create the Railway project described in the plan; DNS for erp.almiras.com later; an S3 bucket outside Railway with object lock; legal review of the e-signature policy draft (Q-28).
"""

ENGINEER = r"""
**Verdict: approve with changes.** v0.2 closes the v0.1 findings. Remaining holes are around reservations carried across revisions; 1A can start now if split.

| ID | Sev | Location | Issue | Recommendation | Status |
|---|---|---|---|---|---|
| ENG2-01 | Major | §7.1 | Quantity rule breaks after issues or "send to purchase". | Quantity buckets with checks; one status function. | Applied |
| ENG2-02 | Major | T-07, T-08 | Whole return releases reservations, partial keeps them. | Keep in both. | Default, PG-2 |
| ENG2-03 | Major | T-03, T-10 | Cancelled correction leaves carried reservations ownerless. | Release on cancel or withdraw of the owning revision. | Applied |
| ENG2-04 | Major | T-08, PR-17 | Several correction drafts at once. | One open correction draft per request. | Applied |
| ENG2-05 | Major | §7.2 | No request-level status. | Derived with a precedence rule. | Applied |
| ENG2-06 | Major | T-03, T-04 | Withdraw races the store signature across databases. | Synchronous locked call to the store. | Applied |
| ENG2-07 | Major | ST-04, ST-09 | Reservation target undefined. | Reserve against balance rows with a check. | Applied |
| ENG2-08 | Minor | §7.3 | Not collected holds stock forever. | Automatic release. | Default, PG-3 |
| ENG2-09 | Minor | T-08 | Partial return of every line. | Treat as a whole return. | Applied |
| ENG2-10 | Minor | PR-04, PR-17 | Time zone of years and days. | Asia/Riyadh. | Applied |
| ENG2-11 | Minor | 1B, prototype | Prototype hashes, derives tokens and seals without timestamps. | Document service receives the hash; remove the three behaviours. | Applied (1C) |
| ENG2-12 | Major | Plan 1A | IT-dependent work mixed in. | Split: 1A now, 1B Microsoft 365. | Applied |
| ENG2-13 | Major | Plan 1D | Largest phase. | Split in two (now 1G and 1H). | Applied |
| ENG2-14 | Major | Plan 1F | Screens all at the end. | Build phone screens with each API. | Applied |
| ENG2-15 | Minor | Plan 1E | Goods received notes need only catalogue and signing. | Run before the request flow. | Applied (1E) |
| ENG2-16 | Minor | Plan 1F | Delegation affects evidence. | Backend in signing phase. | Applied (1C) |
| ENG2-17 | Minor | ENV, SEC-04 | One app registration for both jobs; missing variables. | Separate mail app with a certificate; add variables. | Applied |
| ENG2-18 | Minor | NFR-05 | Object lock on Railway unverified. | Off-platform bucket with object lock. | Applied |
| ENG2-19 | Minor | §14 | Drizzle plus SQL migrations. | Kysely, plain SQL migrations. | Applied |
| ENG2-20 | Minor | NFR, PLT-10, PLT-13 | Untestable criteria. | Percentiles, screens, field lists, fixtures, reconciliation checks. | Applied |
"""

SECURITY = r"""
**Verdict: pass with conditions.** No critical findings. SEC2-01, 02, 03 and 05 had to be closed in the plan before 1A; SEC2-04 before 1C.

| ID | Sev | Location | Issue | Recommendation | Status |
|---|---|---|---|---|---|
| SEC2-01 | High | PLT-08a | Counterpart holds the phone while the signing window is open. | Limit the window; handover screen; confirm per note; window ID in evidence. | Applied, PG-6 |
| SEC2-02 | High | PLT-16, D-97 | Super admin can reassign to self and sign two steps. | No self-reassignment or self-role change; super admin does not sign. | Applied, PG-4 |
| SEC2-03 | High | SEC-04 | Entra Mail.Send consent adds to RBAC scope; secrets are long-lived. | Exchange RBAC only; certificate; least directory permission. | Applied |
| SEC2-04 | High | SEC-05 | Railway variables readable by members and services. | Sealed variables on the document service only; escrow; short member list with MFA. | Applied, PG-8 |
| SEC2-05 | High | Graph | Sent Items keeps live codes. | Do not save sent mail; no delegates; never log codes. | Applied |
| SEC2-06 | Medium | PLT-01 | Tenant check and identity unspecified. | Tenant authority; validate claims; match on oid and tid; rotate session ID. | Applied |
| SEC2-07 | Medium | SEC-09 | No absolute session limit; Entra disables unseen. | 12-hour limit; nightly accountEnabled check; clear drafts on sign-out. | Applied |
| SEC2-08 | Medium | A-05 | Device code goes to the same account. | MFA through Conditional Access; device tokens hashed with own secret. | Applied, PG-8 |
| SEC2-09 | Medium | PLT-08 | Code sending limits missing. | HMAC, constant time, resend and hourly limits. | Applied |
| SEC2-10 | Medium | Fingerprint | Sample fingerprint misses fields; numbers as doubles. | Cover every rendered field and attachment; decimals as strings; immutable evidence. | Applied |
| SEC2-11 | Medium | PLT-11 | Token derived from hash; names public; no rate limit. | Random token; names after sign-in; rate limit; noindex. | Applied, PG-7 |
| SEC2-12 | Medium | DOC-03 | Sample seals without a timestamp; no long-term validation. | Remove fallback; PAdES B-LT; re-timestamp. | Applied |
| SEC2-13 | Medium | SEC-07 | Owner can drop the trigger; chain can fork; no anchor in 1A. | Advisory lock; daily anchor; owner credentials on the migration job only. | Applied |
| SEC2-14 | Medium | PLT-14 | Active content in PDFs; image bombs; type checks. | Magic bytes; clean PDFs; pixel limits; short links. | Applied |
| SEC2-15 | Medium | Document service | Remote content during rendering. | JavaScript off; block network; no SVG. | Applied |
| SEC2-16 | Medium | PLT-06 | Delegation unlimited. | Active users only; 30 days; email code; no super admin delegation. | Applied |
| SEC2-17 | Medium | D-104 | Counterpart photo is personal data for 10 years. | Notice; camera only; limited viewers; PDPL register before notes. | Applied, PG-7 |
| SEC2-18 | Medium | 1C | Real data on staging before hardening. | Treat staging as production, or made-up data. | Default, PG-9 |
| SEC2-19 | Low | ENV | Missing variables; no rotation. | Add variables; lists of secrets; scoped keys. | Applied |
"""

PRODUCT = r"""
**Verdict: ready with changes.** D-94 to D-107 are folded in correctly, nothing from phase 2 crept back, and the English and Arabic PRDs match section by section.

| ID | Sev | Location | Issue | Recommendation | Status |
|---|---|---|---|---|---|
| PM2-01 | Major | Plan | One go-live at the end. | Release slices, store first. | Applied, PG-1 |
| PM2-02 | Major | ST-16, ST-17 | No Must stock list. | Add ST-19; raise ST-16. | Applied |
| PM2-03 | Major | ST-07 | Repeat import changes stock after go-live. | Quantities only until the first note; interim corrections. | Applied, PG-5 |
| PM2-04 | Major | §7.3 | Not collected is a dead end. | Automatic release; store release; cap re-reservations. | Default, PG-3 |
| PM2-05 | Major | §7.2 | No request status; cancel scope unclear. | Summary status; cancel stops all open revisions. | Applied |
| PM2-06 | Major | PR-17 | "Send to purchase" target undefined. | One open correction draft. | Applied |
| PM2-07 | Minor | T-07, T-08 | Reservation handling differs. | Keep in both. | Default, PG-2 |
| PM2-08 | Minor | PR-12 | Correction below reserved. | Release excess; never below issued. | Applied |
| PM2-09 | Major | PLT-17 | Super admin signs as store manager. | Deputy store signer. | Applied, PG-4 |
| PM2-10 | Minor | 7.2, T-09 | Two verbs; Accepted vs Closed; procurement email. | "Stop request"; clearer labels; always inform procurement. | Applied |
| PM2-11 | Minor | prd_ar | Arabic label meant "already issued". | «متوفر في المستودع». | Applied |
| PM2-12 | Minor | ST-06, D-75 | Moving average contradicts D-75. | New decision. | PG-10 |
| PM2-13 | Minor | Board, maps | Stale text. | Fix. | Applied |
| PM2-14 | Minor | Priorities | INT, NFR, SEC untagged. | State all Must. | Applied |
| PM2-15 | Major | Plan 1G | No readiness or UAT. | Readiness checklist and UAT. | Applied |
| PM2-16 | Minor | Plan, D-57 | Theme open-ended. | Date and fallback. | Closed by D-57 |
| PM2-17 | Minor | DOC-01, PLT-05 | D-46 separator; landing screens. | Add both. | Applied |
"""

TRIAGE_AR = r"""
## النتيجة

يرى المراجعون الثلاثة أن الوثيقة والخطة **جاهزتان بعد تعديلات**: المهندس الأول (يُعتمد بعد تعديلات)، ومدقق الأمن السيبراني
(تجتاز بشروط، دون ملاحظات حرجة)، ومدير المنتج (جاهزة بعد تعديلات). وكل تعديل صوابه واضح دخل فعلًا في النسخة 0.2 وفي الخطة.
أما ما يحتاج قرارًا من صاحب العمل فكُتب في الوثيقتين **افتراضَ عمل**، وهو مذكور أدناه من PG-1 إلى PG-12.
وبدأت مرحلة البناء 1A لأنها لا تعتمد على أي منها.

| المجموعة | الملاحظات | ما تغيّر |
|---|---|---|
| نموذج الطلب | من ENG2-01 إلى 07، و09، و10، ومن PM2-04 إلى 08، و10، و11 | كميات موزعة بقيود في قاعدة البيانات، وحالة للطلب مستمدة من نسخه، ومسودة تصحيح مفتوحة واحدة على الأكثر، والإرجاع الكامل يُبقي الحجوزات (PG-2)، وإلغاء التصحيح يفرج عما يملكه، والسحب طلب مباشر يقفل الفحص في المستودع، والحجز على سطور الأرصدة، وتقويم الرياض للأرقام والأيام، وإجراء واحد اسمه «إيقاف الطلب»، وتصحيح التسمية العربية لحالة «متوفر في المستودع». |
| شكل الخطة | من ENG2-12 إلى 16، وPM2-01، و15، و16 | تسع مراحل بناء وإطلاقان، المستودع أولًا (PG-1): لا تحتاج 1A شيئًا من تقنية المعلومات، و1B للربط مع Microsoft 365، وقُسم عمل الطلبات إلى مرحلتين، وتُبنى الشاشات مع كل واجهة برمجية، وانتقل الجزء الخلفي للتفويض إلى مرحلة التوقيع، وأُضيفت قائمة جاهزية واختبار قبول، وبديل للمظهر (PG-12، وأجاب عنه D-57 لاحقًا). |
| الدخول والجلسات | SEC2-06، و07، و08، و09 | الدخول بعنوان المستأجر مع فحص كامل للرمز، والتعرف على المستخدم بمعرّف المستأجر والحساب، وحد مطلق للجلسة، ورموز أجهزة بسر مستقل، وحدود كاملة للرموز، والتحقق متعدد العوامل عبر الوصول المشروط (PG-8). |
| البريد | SEC2-03، و05، وENG2-17 | تطبيق مسجّل مستقل للبريد بشهادة، وصلاحية Mail.Send عبر RBAC في Exchange للصناديق الثلاثة وحدها، ولا نسخة في «العناصر المرسلة»، ولا مفوَّضين على صناديق الوظائف. |
| نافذة التوقيع | SEC2-01 | المستخدم والجلسة والجهاز أنفسهم، وشركة واحدة، وعشرة إيصالات على الأكثر، وشاشة تسليم دون تنقل، وتأكيد لكل إيصال (PG-6). |
| صلاحيات المشرف العام | SEC2-02، وPM2-09 | لا يعيد الإسناد إلى نفسه ولا يغيّر أدواره، وموقّع بديل للمستودع في كل شركة، ولا يوقّع المشرف العام على الخطوات التشغيلية (PG-4). |
| المستندات والملفات | من SEC2-10 إلى 15، وENG2-11، و18 | بصمة كاملة والأرقام العشرية نصوص، ورموز تحقق عشوائية محفوظة في الخادم، ولا ختم دون ختم زمني مع مستوى PAdES B-LT، ومعرفة نوع الملف من محتواه، وتنظيف ملفات PDF، ورفض SVG، والملفات المختومة في حاوية خارجية مقفلة، وخدمة المستندات تعمل دون شبكة ولا تحسب البصمة. |
| الخصوصية | SEC2-11، و17، و18 | صفحة التحقق العامة تعرض الأدوار والأوقات، والأسماء بعد الدخول (PG-7)، وإشعار قبل تصوير الطرف الآخر مع حصر من يرى الصور (PG-7)، وبيانات مصطنعة على بيئة الاختبار حتى تُحصَّن (PG-9). |
| نطاق المستودع | PM2-02، و03، و12 | قائمة مخزون ضرورية جديدة (ST-19)، وبطاقة الصنف صارت ضرورية، وإعادة استيراد الكميات حتى أول إيصال مُرحَّل فقط، وتصحيح المخزون مؤقتًا (PG-5)، والمتوسط المتحرك بدل متوسط السنة (PG-10). |
| قابلية الاختبار والتقنية | ENG2-19، و20، وSEC2-19، وPM2-14، و17 | Kysely مع ترحيلات SQL عادية بدل Drizzle، وفحوص أداء قابلة للقياس، وقائمة بفحوص الاتساق، ومتطلبات INT وNFR وSEC كلها ضرورية، واكتمال متغيرات البيئة، والفاصل العمودي D-46 وكل الشاشات الأولى في المعايير. |
| نصوص قديمة | PM2-13 | صُححت في لوحة المفهوم وخريطة أصحاب العلاقة وصفحة الإجراءات. |
"""

DECISIONS_AR = r"""
## أسئلة لمحمد

يكفي الرد برقم السؤال و«نعم» أو بالتعديل المطلوب، ويستمر العمل على الافتراضات حتى ذلك الحين.

| # | السؤال | افتراض العمل |
|---|---|---|
| PG-1 | هل نطلق على دفعتين، المستودع أولًا؟ | نعم. R1: المستودع (الاستيراد وقائمة المخزون والإيصالات) يُطلق في لزام أولًا. R2: طلبات الشراء. |
| PG-2 | إذا أرجعت المشتريات الطلب كاملًا، هل يبقى المخزون المحجوز لمقدّم الطلب؟ | نعم، كما في الإرجاع الجزئي، ويستمر عدّاد الأربعة عشر يومًا. |
| PG-3 | كمية «لم يُستلم» ولم يُجب مقدّم الطلب. | يُفرج عنها تلقائيًا بعد سبعة أيام مع رسالة بريد، ويستطيع أمين المستودع الإفراج قبل ذلك مع ذكر السبب، وإعادة الحجز مرتين على الأكثر، والأيام تقويمية بتوقيت الرياض. |
| PG-4 | أمين المستودع هو نفسه مقدّم الطلب، فمن يوقّع فحص المخزون؟ | موقّع بديل محدد للمستودع في كل شركة. ولا يوقّع المشرف العام ولا يقبل أي خطوة تشغيلية (وهذا يعدّل D-97). ويكون للمنصة مشرفان عامان بالاسم. |
| PG-5 | كيف يُصحَّح المخزون قبل أن يأتي الجرد في المرحلة الثانية؟ | تُعاد الكميات بالاستيراد حتى أول إيصال يُرحَّل، وبعده بإيصال استلام أو صرف موقّع مع الطرف «تصحيح مخزون» وذكر السبب. |
| PG-6 | نافذة التوقيع لإيصالات المستودع ومدتها ربع ساعة (D-106). | تبقى، بحد عشرة إيصالات، على الجوال والجلسة نفسيهما، وشاشة التسليم مقفلة على لوحة التوقيع. |
| PG-7 | الخصوصية: صفحة التحقق العامة، وصور الطرف الآخر. | تعرض الصفحة العامة أدوار الموقّعين وأوقاتهم، والأسماء بعد الدخول. ويرى الطرف الآخر إشعارًا قصيرًا قبل التصوير، ولا يرى الصور إلا أمين المستودع ومقدّم الطلب والمشرف العام، وتُحفظ عشر سنوات مع السجل. |
| PG-8 | إعداد Microsoft 365 وملكية المفاتيح. | تُنشئ تقنية المعلومات تطبيقين مسجّلين (للدخول، وللبريد بشهادة)، وتحصر Mail.Send في erp@ وpr@ وstore@، وتفرض التحقق متعدد العوامل عبر الوصول المشروط. ويحدد محمد من يحتفظ بنسخة مفاتيح الختم دون اتصال، ومن يملك صندوق erp@. |
| PG-9 | بيانات لزام الحقيقية على بيئة الاختبار قبل تحصينها؟ | لا. بيانات مصطنعة حتى تحصل بيئة الاختبار على قيود الوصول والنسخ الاحتياطي نفسها التي في الإنتاج. |
| PG-10 | طريقة التقييم (Q-40). | متوسط متحرك دائم لكل صنف ومالك، بدل متوسط السنة في D-75، ويُؤكَّد مع المحاسبة لاحقًا. |
| PG-11 | الانتقال من الورق. | ما بدأ على الورق ينتهي على الورق، ويبدأ ترقيم النظام من 0001 عند الإطلاق. |
| PG-12 | موعد مظهر GodUI ‏(D-57). | أجاب عنه D-57 في 7 ديسمبر: مكونات GodUI فوق shadcn/ui بنظام تصميم المراس متغيراتٍ في Tailwind. لا حاجة إلى جواب. |
| PG-13 | يأتي الربط مع Microsoft 365 أخيرًا (D-108)، أما إطلاق المستودع فأولًا (PG-1). هل ينتظر إطلاق المستودع اكتمال النظام كله، أم نربط Microsoft 365 قبيل إطلاق المستودع؟ | نربط Microsoft 365 قبيل إطلاق المستودع (R1)، بعد أن يكتمل جزء المستودع ويعمل على بيئة الاختبار، ثم تلحق الطلبات على الربط نفسه. |

**ونحتاج أيضًا، دون قرار:** ملف Excel لمخزون لزام، والموافقة على إنشاء مشروع Railway الموصوف في الخطة، وسجلات DNS لعنوان erp.almiras.com لاحقًا، وحاوية S3 خارج Railway مقفلة ضد التعديل، ومراجعة الإدارة القانونية لمسودة سياسة التوقيع الإلكتروني (Q-28).
"""

ENGINEER_AR = r"""
**الحكم: يُعتمد بعد تعديلات.** أغلقت النسخة 0.2 ملاحظات النسخة 0.1، وبقيت ثغرات حول الحجوزات المنقولة بين النسخ، ويمكن أن تبدأ 1A الآن إذا قُسمت.

| الرقم | الدرجة | الموضع | المشكلة | التوصية | الوضع |
|---|---|---|---|---|---|
| ENG2-01 | كبيرة | 7.1 | قاعدة الكميات تنكسر بعد الصرف أو التحويل إلى الشراء. | كميات موزعة بقيود، ودالة واحدة للحالة. | طُبّقت |
| ENG2-02 | كبيرة | T-07، T-08 | الإرجاع الكامل يفرج عن الحجز والجزئي يُبقيه. | الإبقاء في الحالتين. | افتراض، PG-2 |
| ENG2-03 | كبيرة | T-03، T-10 | إلغاء التصحيح يترك الحجوزات المنقولة بلا صاحب. | الإفراج عند إلغاء النسخة المالكة أو سحبها. | طُبّقت |
| ENG2-04 | كبيرة | T-08، PR-17 | أكثر من مسودة تصحيح في وقت واحد. | مسودة تصحيح مفتوحة واحدة لكل طلب. | طُبّقت |
| ENG2-05 | كبيرة | 7.2 | لا حالة على مستوى الطلب. | حالة مستمدة بترتيب أسبقية. | طُبّقت |
| ENG2-06 | كبيرة | T-03، T-04 | تسابق السحب مع توقيع المستودع عبر قاعدتين. | طلب مباشر يقفل الفحص في المستودع. | طُبّقت |
| ENG2-07 | كبيرة | ST-04، ST-09 | لا يُعرف على أي شيء يقع الحجز. | الحجز على سطور الأرصدة مع قيد. | طُبّقت |
| ENG2-08 | صغيرة | 7.3 | «لم يُستلم» يحجز المخزون بلا نهاية. | إفراج تلقائي. | افتراض، PG-3 |
| ENG2-09 | صغيرة | T-08 | إرجاع جزئي يشمل كل البنود. | يُعامل إرجاعًا كاملًا. | طُبّقت |
| ENG2-10 | صغيرة | PR-04، PR-17 | توقيت السنة والأيام. | توقيت الرياض. | طُبّقت |
| ENG2-11 | صغيرة | 1B، النموذج | النموذج يحسب البصمة ويشتق الرمز ويختم دون ختم زمني. | تستلم خدمة المستندات البصمة، وتُزال السلوكيات الثلاثة. | طُبّقت (1C) |
| ENG2-12 | كبيرة | الخطة 1A | عمل يعتمد على تقنية المعلومات مختلط بغيره. | تقسيم: 1A الآن، و1B للربط مع Microsoft 365. | طُبّقت |
| ENG2-13 | كبيرة | الخطة 1D | أكبر المراحل. | تقسيمها إلى اثنتين (صارتا 1G و1H). | طُبّقت |
| ENG2-14 | كبيرة | الخطة 1F | الشاشات كلها في النهاية. | شاشات الجوال مع كل واجهة برمجية. | طُبّقت |
| ENG2-15 | صغيرة | الخطة 1E | إيصال الاستلام يحتاج الدليل والتوقيع فقط. | تقديمه على مسار الطلبات. | طُبّقت (1E) |
| ENG2-16 | صغيرة | الخطة 1F | التفويض يؤثر في دليل التوقيع. | الجزء الخلفي في مرحلة التوقيع. | طُبّقت (1C) |
| ENG2-17 | صغيرة | المتغيرات، SEC-04 | تطبيق مسجّل واحد للمهمتين، ومتغيرات ناقصة. | تطبيق مستقل للبريد بشهادة، وإضافة المتغيرات. | طُبّقت |
| ENG2-18 | صغيرة | NFR-05 | قفل الملفات في Railway غير مؤكد. | حاوية خارجية مقفلة. | طُبّقت |
| ENG2-19 | صغيرة | 14 | Drizzle مع ترحيلات SQL. | Kysely وترحيلات SQL عادية. | طُبّقت |
| ENG2-20 | صغيرة | NFR، PLT-10، PLT-13 | معايير غير قابلة للاختبار. | مئينات وشاشات وقوائم حقول وحالات اختبار وفحوص اتساق. | طُبّقت |
"""

SECURITY_AR = r"""
**الحكم: تجتاز بشروط.** لا ملاحظات حرجة. وكان لا بد من إغلاق SEC2-01 و02 و03 و05 في الخطة قبل 1A، وSEC2-04 قبل 1C.

| الرقم | الدرجة | الموضع | المشكلة | التوصية | الوضع |
|---|---|---|---|---|---|
| SEC2-01 | عالية | PLT-08a | يمسك الطرف الآخر الجوال ونافذة التوقيع مفتوحة. | ضوابط للنافذة، وشاشة تسليم، وتأكيد لكل إيصال، ومعرّف النافذة في الدليل. | طُبّقت، PG-6 |
| SEC2-02 | عالية | PLT-16، D-97 | يستطيع المشرف العام إسناد الخطوة لنفسه وتوقيع خطوتين. | لا إسناد للنفس ولا تغيير لأدواره، ولا يوقّع المشرف العام. | طُبّقت، PG-4 |
| SEC2-03 | عالية | SEC-04 | موافقة Mail.Send في Entra تتجاوز نطاق RBAC، والسر طويل العمر. | RBAC في Exchange فقط، وشهادة، وأقل صلاحية على الدليل. | طُبّقت |
| SEC2-04 | عالية | SEC-05 | متغيرات Railway مقروءة للأعضاء والخدمات. | متغيرات محمية على خدمة المستندات وحدها، ونسخة دون اتصال، وأعضاء قلة بتحقق متعدد العوامل. | طُبّقت، PG-8 |
| SEC2-05 | عالية | Graph | «العناصر المرسلة» تحفظ رموزًا صالحة. | لا حفظ للمرسل، ولا مفوَّضين، ولا رموز في السجلات. | طُبّقت |
| SEC2-06 | متوسطة | PLT-01 | فحص المستأجر والهوية غير محددين. | عنوان المستأجر، وفحص الحقول، والتعرف بـ oid وtid، وتغيير معرّف الجلسة. | طُبّقت |
| SEC2-07 | متوسطة | SEC-09 | لا حد مطلق للجلسة، والإيقاف في Entra لا يصل. | حد اثنتي عشرة ساعة، وفحص ليلي، ومسح المسودات عند الخروج. | طُبّقت |
| SEC2-08 | متوسطة | A-05 | رمز الجهاز يصل إلى الحساب نفسه. | التحقق متعدد العوامل، ورموز أجهزة محفوظة ببصمتها بسر مستقل. | طُبّقت، PG-8 |
| SEC2-09 | متوسطة | PLT-08 | حدود إرسال الرموز ناقصة. | HMAC، ومقارنة بزمن ثابت، وحدود لإعادة الإرسال وللساعة. | طُبّقت |
| SEC2-10 | متوسطة | البصمة | بصمة النموذج تُغفل حقولًا والأرقام تقريبية. | كل حقل ظاهر وكل مرفق، والأرقام نصوص، وأدلة لا تتغير. | طُبّقت |
| SEC2-11 | متوسطة | PLT-11 | الرمز مشتق من البصمة، والأسماء علنية، ولا حدود. | رمز عشوائي، والأسماء بعد الدخول، وحدود، واستبعاد من محركات البحث. | طُبّقت، PG-7 |
| SEC2-12 | متوسطة | DOC-03 | النموذج يختم دون ختم زمني، ولا تحقق طويل الأمد. | حذف ذلك، ومستوى PAdES B-LT، وتجديد الختم الزمني. | طُبّقت |
| SEC2-13 | متوسطة | SEC-07 | المالك يستطيع إسقاط المشغّل، والسلسلة قد تتفرع. | قفل استشاري، وتثبيت يومي، وبيانات المالك في مهمة الترحيل فقط. | طُبّقت |
| SEC2-14 | متوسطة | PLT-14 | محتوى نشط في ملفات PDF، وصور مفخخة، وفحص الأنواع. | معرفة النوع من المحتوى، وتنظيف PDF، وحد للبكسلات، وروابط قصيرة. | طُبّقت |
| SEC2-15 | متوسطة | خدمة المستندات | محتوى خارجي أثناء الإنشاء. | تعطيل البرامج النصية، وحجب الشبكة، ورفض SVG. | طُبّقت |
| SEC2-16 | متوسطة | PLT-06 | التفويض بلا حدود. | مستخدمون فعّالون، وثلاثون يومًا، ورمز بريد، ولا تفويض لدور المشرف العام. | طُبّقت |
| SEC2-17 | متوسطة | D-104 | صورة الطرف الآخر بيانات شخصية عشر سنوات. | إشعار، وكاميرا فقط، وحصر من يراها، وسجل البيانات قبل الإيصالات. | طُبّقت، PG-7 |
| SEC2-18 | متوسطة | 1C | بيانات حقيقية على بيئة الاختبار قبل تحصينها. | معاملتها كالإنتاج، أو بيانات مصطنعة. | افتراض، PG-9 |
| SEC2-19 | منخفضة | المتغيرات | متغيرات ناقصة، ولا تدوير. | إضافتها، وقوائم للأسرار، ومفاتيح محصورة. | طُبّقت |
"""

PRODUCT_AR = r"""
**الحكم: جاهزة بعد تعديلات.** دخلت القرارات من D-94 إلى D-107 كما ينبغي، ولم يعد شيء من المرحلة الثانية، والوثيقتان العربية والإنجليزية متطابقتان قسمًا قسمًا.

| الرقم | الدرجة | الموضع | المشكلة | التوصية | الوضع |
|---|---|---|---|---|---|
| PM2-01 | كبيرة | الخطة | إطلاق واحد في النهاية. | الإطلاق على دفعات، المستودع أولًا. | طُبّقت، PG-1 |
| PM2-02 | كبيرة | ST-16، ST-17 | لا قائمة مخزون ضرورية. | إضافة ST-19، ورفع ST-16. | طُبّقت |
| PM2-03 | كبيرة | ST-07 | الاستيراد المكرر يغيّر المخزون بعد الإطلاق. | الكميات حتى أول إيصال فقط، وتصحيح مؤقت. | طُبّقت، PG-5 |
| PM2-04 | كبيرة | 7.3 | «لم يُستلم» طريق مسدود. | إفراج تلقائي، وإفراج من المستودع، وحد لإعادة الحجز. | افتراض، PG-3 |
| PM2-05 | كبيرة | 7.2 | لا حالة للطلب، ونطاق الإلغاء غير واضح. | حالة ملخصة، والإلغاء يوقف كل النسخ المفتوحة. | طُبّقت |
| PM2-06 | كبيرة | PR-17 | وجهة «إرسالها إلى الشراء» غير محددة. | مسودة تصحيح مفتوحة واحدة. | طُبّقت |
| PM2-07 | صغيرة | T-07، T-08 | اختلاف معاملة الحجز. | الإبقاء في الحالتين. | افتراض، PG-2 |
| PM2-08 | صغيرة | PR-12 | تصحيح ينزل عن المحجوز. | الإفراج عن الزائد، ولا نزول عن المصروف. | طُبّقت |
| PM2-09 | كبيرة | PLT-17 | المشرف العام يوقّع مكان أمين المستودع. | موقّع بديل للمستودع. | طُبّقت، PG-4 |
| PM2-10 | صغيرة | 7.2، T-09 | فعلان لنية واحدة، و«مقبول» و«مغلق»، وإبلاغ المشتريات. | «إيقاف الطلب»، وتسميات أوضح، وإبلاغ المشتريات دائمًا. | طُبّقت |
| PM2-11 | صغيرة | الوثيقة العربية | التسمية العربية كانت تعني «صُرف فعلًا». | «متوفر في المستودع». | طُبّقت |
| PM2-12 | صغيرة | ST-06، D-75 | المتوسط المتحرك يخالف D-75. | قرار جديد. | PG-10 |
| PM2-13 | صغيرة | اللوحة والمخططات | نصوص قديمة. | تصحيحها. | طُبّقت |
| PM2-14 | صغيرة | الأولويات | INT وNFR وSEC بلا تصنيف. | كلها ضرورية. | طُبّقت |
| PM2-15 | كبيرة | الخطة 1G | لا جاهزية ولا اختبار قبول. | قائمة جاهزية واختبار قبول. | طُبّقت |
| PM2-16 | صغيرة | الخطة، D-57 | المظهر بلا موعد. | موعد وبديل. | أُغلق بالقرار D-57 |
| PM2-17 | صغيرة | DOC-01، PLT-05 | الفاصل D-46 والشاشات الأولى. | إضافتهما. | طُبّقت |
"""
