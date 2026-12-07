"""Phase review of build phase 1A (foundation). Markdown rendered to HTML at build time. Edit here, then run build_docs.py."""

TITLE = ("Build phase 1A review", "مراجعة مرحلة البناء 1A")
DATE = ("7 Dec 2026", "7 ديسمبر 2026")

OUTCOME = r"""
## Outcome

Build phase 1A (foundation) is done. The senior full-stack engineer said **pass with changes**, and the
cybersecurity auditor said **pass with fixes**, with nothing critical or high. Every change they asked for that belongs
in 1A is applied and tested; four items move to the phase where they belong.

| Check | Result |
|---|---|
| Automated tests (real PostgreSQL, mock Microsoft sign-in) | 71 passing |
| Type check and lint | Clean |
| Known vulnerable dependencies | None |
| Compiled migration job on an empty server | Runs, and a second run changes nothing |

**What exists now:** one API with the platform, procurement and store modules, each with its own database and
database user; forward-only SQL migrations; the eight companies with their codes and versioned settings; users, roles
and companies with history; Microsoft 365 sign-in (tested against a mock provider until IT sets up the app);
the new-device email code and 30-day trusted devices; server-side sessions; email codes with every rule from PLT-08;
an insert-only, hash-chained audit log; business events with an ordered outbox and an inbox; settings, mailboxes,
departments and projects through the API; CI with dependency audit, secret scanning and CodeQL.

**Carried forward:** the daily anchor of the audit chain head and the outbox archive job (1C); real Entra and
Graph checks listed under 1B; the first CI run on GitHub, including gitleaks and CodeQL, which could not be run here.
"""

ENGINEER = r"""
| ID | Sev | Issue | Status |
|---|---|---|---|
| B1A-ENG-01 | Major | Outbox handlers ran inside the claiming transaction, loops could overlap, no order per aggregate. | Fixed: lease, handler outside the transaction with a timeout, one loop per database, order per aggregate; tests. |
| B1A-ENG-02 | Major | A second sign-in within 30 seconds left the browser with no valid code. | Fixed: codes chosen by their binding, send failures handled, status shown on the device-check page; test. |
| B1A-ENG-03 | Major | Code limits counted across purposes. | Fixed: 5 an hour per purpose, 15 an hour per user. |
| B1A-ENG-04 | Major | Dates in audit details broke the chain after the jsonb round trip. | Fixed: hash what is stored; canonical JSON refuses non-plain objects; test. |
| B1A-ENG-05 | Major | The compiled migration job could not find its files. | Fixed: folder found from source or build; compiled job runs in CI; Node 22.18 or later. |
| B1A-ENG-06 | Major | Settings, departments and projects had no API. | Fixed: versioned settings and mailboxes, departments and projects; tests. |
| B1A-ENG-07 | Major | Missing tests (wrong nonce, concurrent dispatch, re-sign-in, jsonb). | Added. |
| B1A-ENG-08 to 11 | Minor | Cookies not cleared, malformed Referer, unchecked ids, device verify not atomic. | Fixed. |
| B1A-ENG-12 | Minor | Chain head not anchored outside the database. | Moved to 1C with B1A-SEC-03. |
| B1A-ENG-13, 14, 17 | Minor | Frozen includes, no non-transactional migrations, RDS membership, app could edit migration records, shutdown. | Fixed. |
| B1A-ENG-15 | Minor | Outbox and inbox grow forever. | Moved to 1C (archive job). |
| B1A-ENG-16 | Minor | No static analysis; gitleaks action needs a licence. | Fixed: CodeQL and the gitleaks CLI. |
"""

SECURITY = r"""
| ID | Sev | Issue | Status |
|---|---|---|---|
| B1A-SEC-01 | Medium | No per-IP rate limit; the public callback could flood the audit chain. | Fixed: limits on sign-in and code routes; a missing state goes to the app log only; tests. |
| B1A-SEC-02 | Medium | The app could rewrite settings versions and migration records. | Fixed: column-level grants; test that fails if a history table becomes editable. |
| B1A-SEC-03 | Medium | Chain head not anchored off-platform. | Moved to 1C (needs the off-platform bucket). |
| B1A-SEC-04 | Medium | Codes go to an email the admin typed. | Fixed: group domains only, and the sign-in token's email must match the stored one. |
| B1A-SEC-05 | Medium | Trusting every proxy hop lets clients fake their IP. | Fixed: a hop count (Railway: 1). |
| B1A-SEC-06 | Low | Production guards incomplete for staging. | Fixed: APP_ENV, with staging and production refusing a mock provider, file mail and MFA off. |
| B1A-SEC-07 | Low | Malformed Referer gave a 500. | Fixed. |
| B1A-SEC-08 | Low | Pending sessions lived 12 hours; old session left live. | Fixed: 15 minutes; a new sign-in ends the old session. |
| B1A-SEC-09 | Low | Code limits shared across purposes. | Fixed with B1A-ENG-03. |
| B1A-SEC-10 | Low | Role passwords sent in clear to the server. | Fixed: SCRAM verifier computed by the set-up script. |
| B1A-SEC-11 | Low | Actions pinned by tag; no static analysis. | Fixed: pinned to commit SHAs; CodeQL. |
"""

OUTCOME_AR = r"""
## النتيجة

اكتملت مرحلة البناء 1A (الأساس). رأى المهندس الأول أنها **تجتاز بتعديلات**، ورأى مدقق الأمن السيبراني أنها
**تجتاز بإصلاحات**، دون أي ملاحظة حرجة أو عالية. وطُبّق واختُبر كل ما طلباه مما يخص 1A، وانتقلت أربعة بنود إلى المراحل التي تخصها.

| الفحص | النتيجة |
|---|---|
| الاختبارات الآلية (PostgreSQL حقيقية، ودخول Microsoft تجريبي) | 71 اختبارًا ناجحًا |
| التحقق من الأنواع والفحص | سليم |
| حزم معروفة بثغرات | لا يوجد |
| مهمة الترحيل المبنية على خادم فارغ | تعمل، والتشغيل الثاني لا يغيّر شيئًا |

**ما أصبح موجودًا:** واجهة برمجية واحدة فيها وحدات المنصة والمشتريات والمستودع، لكل منها قاعدة بيانات ومستخدم خاص،
وترحيلات SQL تسير إلى الأمام فقط، والشركات الثماني برموزها وإعداداتها بإصدارات، والمستخدمون والأدوار والشركات مع سجلها،
والدخول بحساب Microsoft 365 (مختبرًا مع مزود تجريبي حتى تُعدّ تقنية المعلومات التطبيق)، ورمز البريد للجهاز الجديد
واعتماد الجهاز ثلاثين يومًا، والجلسات في الخادم، ورموز البريد بكل قواعد PLT-08، وسجل تدقيق يقبل الإضافة فقط بسلسلة
بصمات، والأحداث التشغيلية مع صادر مرتّب وصندوق وارد، والإعدادات وصناديق البريد والإدارات والمشاريع عبر الواجهة البرمجية،
وتكامل مستمر يفحص الحزم والأسرار ويحلل الشيفرة بأداة CodeQL.

**ما انتقل إلى ما بعد:** التثبيت اليومي لرأس سلسلة التدقيق ومهمة أرشفة الصادر (1C)، وفحوص Entra وGraph الفعلية
المذكورة تحت 1B، وأول تشغيل للتكامل المستمر على GitHub ومعه gitleaks وCodeQL، إذ تعذّر تشغيلهما هنا.
"""

ENGINEER_AR = r"""
| الرقم | الدرجة | المشكلة | الوضع |
|---|---|---|---|
| B1A-ENG-01 | كبيرة | معالجات الصادر تعمل داخل عملية الحجز، وقد تتداخل الحلقات، ولا ترتيب لأحداث الكيان الواحد. | أُصلحت: حجز بمهلة، والمعالج خارج العملية بحد زمني، وحلقة واحدة لكل قاعدة، وترتيب لكل كيان، مع اختبارات. |
| B1A-ENG-02 | كبيرة | الدخول الثاني خلال ثلاثين ثانية يترك المتصفح دون رمز صالح. | أُصلحت: يُختار الرمز بارتباطه، ويُعالج فشل الإرسال، وتظهر الحالة في صفحة التحقق من الجهاز، مع اختبار. |
| B1A-ENG-03 | كبيرة | حدود الرموز تُحسب لكل الأغراض معًا. | أُصلحت: خمسة في الساعة لكل غرض، وخمسة عشر في الساعة لكل مستخدم. |
| B1A-ENG-04 | كبيرة | التواريخ في تفاصيل التدقيق تكسر السلسلة بعد حفظها في jsonb. | أُصلحت: تُحسب البصمة على ما يُحفظ فعلًا، ويرفض JSON الموحّد الكائنات غير البسيطة، مع اختبار. |
| B1A-ENG-05 | كبيرة | مهمة الترحيل المبنية لا تجد ملفاتها. | أُصلحت: يُعثر على المجلد من المصدر أو من البناء، وتعمل المهمة المبنية في التكامل المستمر، وNode 22.18 فما بعد. |
| B1A-ENG-06 | كبيرة | لا واجهة للإعدادات والإدارات والمشاريع. | أُصلحت: إعدادات وصناديق بريد بإصدارات، وإدارات ومشاريع، مع اختبارات. |
| B1A-ENG-07 | كبيرة | اختبارات ناقصة (nonce خاطئ، وإرسال متزامن، ودخول ثانٍ، وjsonb). | أُضيفت. |
| من B1A-ENG-08 إلى 11 | صغيرة | ملفات تعريف لا تُمسح، وترويسة Referer معطوبة، ومعرّفات دون فحص، وتأكيد الجهاز ليس عملية واحدة. | أُصلحت. |
| B1A-ENG-12 | صغيرة | رأس السلسلة غير مثبّت خارج القاعدة. | انتقل إلى 1C مع B1A-SEC-03. |
| B1A-ENG-13، 14، 17 | صغيرة | الملفات المضمّنة، والترحيلات خارج العمليات، وعضوية RDS، وقدرة التطبيق على تعديل سجل الترحيلات، والإيقاف. | أُصلحت. |
| B1A-ENG-15 | صغيرة | الصادر والوارد يكبران بلا نهاية. | انتقل إلى 1C (مهمة أرشفة). |
| B1A-ENG-16 | صغيرة | لا تحليل للشيفرة، وأداة gitleaks تحتاج ترخيصًا. | أُصلحت: CodeQL وأداة gitleaks من سطر الأوامر. |
"""

SECURITY_AR = r"""
| الرقم | الدرجة | المشكلة | الوضع |
|---|---|---|---|
| B1A-SEC-01 | متوسطة | لا حد للمحاولات لكل عنوان IP، ورابط العودة العام قد يُغرق سلسلة التدقيق. | أُصلحت: حدود على مسارات الدخول والرموز، وغياب state يُسجَّل في سجل التطبيق وحده، مع اختبارات. |
| B1A-SEC-02 | متوسطة | يستطيع التطبيق تعديل إصدارات الإعدادات وسجل الترحيلات. | أُصلحت: صلاحيات على مستوى العمود، واختبار يفشل إذا صار جدول سجل قابلًا للتعديل. |
| B1A-SEC-03 | متوسطة | رأس السلسلة غير مثبّت خارج المنصة. | انتقل إلى 1C (يحتاج الحاوية الخارجية). |
| B1A-SEC-04 | متوسطة | تصل الرموز إلى بريد كتبه المشرف. | أُصلحت: نطاقات المجموعة فقط، ويجب أن يطابق البريد في رمز الدخول البريد المحفوظ. |
| B1A-SEC-05 | متوسطة | الوثوق بكل الوكلاء يسمح بتزوير عنوان IP. | أُصلحت: عدد محدد من الوكلاء (Railway: ‏1). |
| B1A-SEC-06 | منخفضة | ضوابط الإنتاج لا تشمل بيئة الاختبار. | أُصلحت: APP_ENV، وترفض بيئتا الاختبار والإنتاج المزود التجريبي والبريد في ملفات وإيقاف التحقق متعدد العوامل. |
| B1A-SEC-07 | منخفضة | ترويسة Referer معطوبة تعطي خطأ 500. | أُصلحت. |
| B1A-SEC-08 | منخفضة | الجلسة المنتظرة تعيش اثنتي عشرة ساعة، والجلسة القديمة تبقى. | أُصلحت: ربع ساعة، والدخول الجديد ينهي الجلسة القديمة. |
| B1A-SEC-09 | منخفضة | حدود الرموز مشتركة بين الأغراض. | أُصلحت مع B1A-ENG-03. |
| B1A-SEC-10 | منخفضة | كلمات مرور الأدوار تصل إلى الخادم مكشوفة. | أُصلحت: يحسب سكربت الإعداد صيغة SCRAM. |
| B1A-SEC-11 | منخفضة | الإجراءات مثبتة بالوسوم، ولا تحليل للشيفرة. | أُصلحت: التثبيت على معرّفات الإصدارات، وCodeQL. |
"""
