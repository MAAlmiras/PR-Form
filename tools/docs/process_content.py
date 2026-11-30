"""Procurement process maps (BPMN 2.0), English and Arabic. Edit here, then run build_docs.py."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "bpmn"))
from bpmn_gen import Process  # noqa: E402

REQ = ("Requester", "مقدّم الطلب")
SYS = ("PR system", "نظام الطلبات")
STORE = ("Store manager", "أمين المستودع")
PROC = ("Procurement", "المشتريات")


def purchase_request() -> Process:
    p = Process("Process_PR", ("Internal purchase request", "طلب الشراء الداخلي"), [
        ("Lane_Req", REQ, 1), ("Lane_Sys", SYS, 1), ("Lane_Store", STORE, 1), ("Lane_Proc", PROC, 1)])
    n = p.node
    sign = {"calledElement": "Process_Sign"}
    n("S1", "startEvent", ("Materials needed", "الحاجة إلى مواد"), "Lane_Req", 0)
    n("T1", "userTask", ("1. Fill in purchase request", "١. تعبئة طلب الشراء"), "Lane_Req", 1)
    n("T2", "callActivity", ("2. Sign request (email code)", "٢. توقيع الطلب برمز البريد"), "Lane_Req", 2, attrs=sign)
    n("T3", "serviceTask", ("3. Number request, notify store manager", "٣. ترقيم الطلب وتنبيه أمين المستودع"), "Lane_Sys", 3)
    n("T4", "userTask", ("4. Check stock, enter quantity available", "٤. فحص المخزون وإدخال الكمية المتوفرة"), "Lane_Store", 4)
    n("G1", "exclusiveGateway", ("5. Request OK?", "٥. هل الطلب سليم؟"), "Lane_Store", 5)
    n("T5", "callActivity", ("6. Sign stock check (email code)", "٦. توقيع فحص المخزون برمز البريد"), "Lane_Store", 6, attrs=sign)
    n("T6", "userTask", ("7. Review request and stock check", "٧. مراجعة الطلب ونتيجة فحص المخزون"), "Lane_Proc", 7)
    n("G2", "exclusiveGateway", ("8. Approve?", "٨. هل يُعتمد؟"), "Lane_Proc", 8)
    n("T7", "callActivity", ("9. Sign approval (email code)", "٩. توقيع الاعتماد برمز البريد"), "Lane_Proc", 9, attrs=sign)
    n("T8", "serviceTask", ("10. Generate PDF, seal, time-stamp, email signers", "١٠. إنشاء ملف PDF وختمه وتوقيته وإرساله للموقّعين"), "Lane_Sys", 10)
    n("P1", "subProcess", ("11. Procurement cycle (to be modelled)", "١١. دورة المشتريات (لم تُرسم بعد)"), "Lane_Proc", 11)
    n("E1", "endEvent", ("Materials ordered", "طُلبت المواد من المورد"), "Lane_Proc", 12)
    n("TV", "serviceTask", ("R1. Void signatures, notify requester with reason", "ر١. إلغاء التواقيع وإبلاغ مقدّم الطلب بالسبب"), "Lane_Sys", 6, ret=True)
    n("TR", "userTask", ("R2. Revise request", "ر٢. تعديل الطلب"), "Lane_Req", 4, ret=True)

    f = p.flow
    yes, no = ("Yes", "نعم"), ("No: return", "لا: إرجاع")
    f("F1", "S1", "T1"); f("F2", "T1", "T2")
    f("F3", "T2", "T3", route="vh"); f("F4", "T3", "T4", route="vh"); f("F5", "T4", "G1")
    f("F6", "G1", "T5", yes)
    f("F7", "G1", "TV", no, route="vh", ret=True)
    f("F8", "T5", "T6", route="vh"); f("F9", "T6", "G2")
    f("F10", "G2", "T7", yes)
    f("F11", "G2", "TV", no, route="vh", ret=True)
    f("F12", "TV", "TR", route="vh", ret=True)
    f("F13", "TR", "T2", ret=True)
    f("F14", "T7", "T8", route="vh"); f("F15", "T8", "P1", route="vh"); f("F16", "P1", "E1")

    p.note("N1", ("Project, items, units, quantities, required-by date", "المشروع والأصناف والوحدات والكميات وتاريخ الحاجة"), "T1", dx=-40, dy=95, w=190, h=44)
    p.note("N2", ("Whole cycle restarts; earlier signatures are voided (D-08)", "تبدأ الدورة من أولها وتُلغى التواقيع السابقة، انظر D-08"), "TR", dx=-30, dy=95, w=200, h=44)
    p.note("N3", ("Open: if everything is in stock, does the request stop here? (Q-08)", "سؤال مفتوح: إذا توفر كل شيء في المستودع، هل يتوقف الطلب هنا؟ انظر Q-08"), "G1", dx=-60, dy=120, w=210, h=48)
    return p


def sign_with_code() -> Process:
    p = Process("Process_Sign", ("Sign with email code", "التوقيع برمز البريد"), [
        ("Lane_Signer", ("Signer", "الموقّع"), 1), ("Lane_Sys2", SYS, 2)])
    n = p.node
    n("SS", "startEvent", ("Signer taps Sign", "يضغط الموقّع «توقيع»"), "Lane_Signer", 0)
    n("A1", "userTask", ("1. Confirm statement, check saved signature", "١. تأكيد الإقرار والتحقق من التوقيع المحفوظ"), "Lane_Signer", 1)
    n("A2", "sendTask", ("2. Email 6-digit code from shared mailbox", "٢. إرسال رمز من ست خانات من البريد المشترك"), "Lane_Sys2", 2)
    n("A3", "userTask", ("3. Enter code", "٣. إدخال الرمز"), "Lane_Signer", 3)
    n("G3", "exclusiveGateway", ("4. Code correct and not expired?", "٤. هل الرمز صحيح وما زال صالحًا؟"), "Lane_Sys2", 4)
    n("A4", "serviceTask", ("5. Record signature: fingerprint, time, IP, device, image", "٥. تسجيل التوقيع: البصمة والوقت وعنوان IP والجهاز والصورة"), "Lane_Sys2", 5)
    n("ES", "endEvent", ("Signed", "اكتمل التوقيع"), "Lane_Sys2", 6)
    n("G4", "exclusiveGateway", ("6. Fewer than 5 wrong tries?", "٦. هل المحاولات الخاطئة أقل من خمس؟"), "Lane_Sys2", 4, row=1, label="below")
    n("A5", "serviceTask", ("7. Lock signing for 15 minutes, alert user", "٧. إيقاف التوقيع ربع ساعة وتنبيه المستخدم"), "Lane_Sys2", 5, row=1, ret=True)
    n("EF", "endEvent", ("Not signed", "لم يكتمل التوقيع"), "Lane_Sys2", 6, row=1)

    f = p.flow
    f("H1", "SS", "A1"); f("H2", "A1", "A2", route="vh"); f("H3", "A2", "A3", route="vh")
    f("H4", "A3", "G3", route="hv")
    f("H5", "G3", "A4", ("Yes", "نعم")); f("H6", "A4", "ES")
    f("H7", "G3", "G4", ("No", "لا"), ret=True)
    f("H8", "G4", "A3", ("Yes: try again", "نعم: إعادة المحاولة"), route="hv", ret=True)
    f("H9", "G4", "A5", ("No", "لا"), ret=True); f("H10", "A5", "EF", ret=True)

    p.note("M1", ("No saved signature image: block or use typed name? (Q-25)", "لا توجد صورة توقيع محفوظة: نمنع التوقيع أم نستخدم الاسم مطبوعًا؟ انظر Q-25"), "A1", dx=-150, dy=95, w=210, h=48)
    p.note("M2", ("Code valid 10 minutes; 5 wrong tries lock signing for 15 minutes (Q-24)", "الرمز صالح عشر دقائق، وخمس محاولات خاطئة توقف التوقيع ربع ساعة، انظر Q-24"), "A2", dx=-75, dy=110, w=220, h=48)
    return p


# (step, name_en, name_ar, who_en, who_ar, what_en, what_ar, refs)
PR_STEPS = [
    ("1", "Fill in purchase request", "تعبئة طلب الشراء", "Requester", "مقدّم الطلب",
     "Chooses the project, adds items with unit and quantity, required-by date and notes. Mobile-first form.",
     "يختار المشروع، ويضيف الأصناف بوحداتها وكمياتها، وتاريخ الحاجة والملاحظات، من نموذج مصمم للجوال أولًا.", "D-13, D-14, Q-04, Q-05, Q-18, Q-19, Q-20, Q-21"),
    ("2", "Sign request", "توقيع الطلب", "Requester", "مقدّم الطلب",
     "Signs with a 6-digit email code (see diagram 2). Their saved signature image is placed on the PDF.",
     "يوقّع برمز من ست خانات يصله بالبريد (المخطط ٢)، وتظهر صورة توقيعه المحفوظة على ملف PDF.", "D-03, D-06"),
    ("3", "Number request, notify store manager", "ترقيم الطلب وتنبيه أمين المستودع", "PR system", "نظام الطلبات",
     "Gives the PR its number, records the signature and content fingerprint, emails the store manager from the shared mailbox.",
     "يمنح الطلب رقمه، ويسجّل التوقيع وبصمة المحتوى، ويرسل تنبيهًا إلى أمين المستودع من البريد المشترك.", "D-09, A-09"),
    ("4", "Check stock, enter quantity available", "فحص المخزون وإدخال الكمية المتوفرة", "Store manager", "أمين المستودع",
     "Enters the quantity available in store for every line before anything is bought.",
     "يدخل الكمية المتوفرة في المستودع لكل بند قبل شراء أي شيء.", "D-07, A-07, Q-09"),
    ("5", "Request OK?", "هل الطلب سليم؟", "Store manager", "أمين المستودع",
     "Decision. No: returns the request with a reason. Yes: signs.",
     "نقطة قرار: إن لم يكن سليمًا يُرجَع مع ذكر السبب، وإن كان سليمًا يوقّع أمين المستودع.", "D-08, Q-08, Q-10, Q-11"),
    ("6", "Sign stock check", "توقيع فحص المخزون", "Store manager", "أمين المستودع",
     "Signs with an email code.", "يوقّع برمز البريد.", "D-03"),
    ("7", "Review request and stock check", "مراجعة الطلب ونتيجة فحص المخزون", "Procurement", "المشتريات",
     "Reviews the lines, the quantities available and what remains to buy.",
     "تراجع البنود والكميات المتوفرة وما بقي للشراء.", "D-07"),
    ("8", "Approve?", "هل يُعتمد؟", "Procurement", "المشتريات",
     "Decision. No: returns the request with a reason. Yes: signs.",
     "نقطة قرار: إن لم يُعتمد يُرجَع مع ذكر السبب، وإن اعتُمد توقّع المشتريات.", "D-08, Q-12, Q-14"),
    ("9", "Sign approval", "توقيع الاعتماد", "Procurement", "المشتريات",
     "Signs with an email code. The request is now approved.", "توقّع برمز البريد، وبذلك يصبح الطلب معتمدًا.", "D-03"),
    ("10", "Generate PDF, seal, time-stamp, email signers", "إنشاء ملف PDF وختمه وإرساله", "PR system", "نظام الطلبات",
     "Builds the PDF from the company template, applies the digital seal and timestamp, emails it to everyone on the request.",
     "ينشئ ملف PDF من قالب الشركة، ويضع عليه الختم الرقمي والختم الزمني، ثم يرسله إلى كل من شارك في الطلب.", "D-01, D-10, D-11"),
    ("11", "Procurement cycle", "دورة المشتريات", "Procurement", "المشتريات",
     "Quotations, purchase order, receipt, supplier invoice and the year-end output for accounting. Not modelled yet: next to describe.",
     "عروض الأسعار وأمر الشراء والاستلام وفاتورة المورد ومخرجات نهاية السنة للمحاسبة. لم تُرسم بعد، وهي الخطوة التالية في الوصف.", "D-21, D-23, Q-15"),
    ("R1", "Void signatures, notify requester", "إلغاء التواقيع وإبلاغ مقدّم الطلب", "PR system", "نظام الطلبات",
     "On any return: clears every signature on this revision, keeps them in the history, emails the requester with the reason.",
     "عند أي إرجاع يلغي النظام كل تواقيع هذه النسخة ويحتفظ بها في السجل، ثم يبلغ مقدّم الطلب بالسبب عبر البريد.", "D-08"),
    ("R2", "Revise request", "تعديل الطلب", "Requester", "مقدّم الطلب",
     "Edits the request; it becomes a new revision and goes back to step 2, so the whole cycle restarts.",
     "يعدّل الطلب فيصبح نسخة جديدة تعود إلى الخطوة ٢، وتبدأ الدورة من أولها.", "D-08"),
]

SIGN_STEPS = [
    ("1", "Confirm statement, check saved signature", "تأكيد الإقرار والتحقق من التوقيع المحفوظ", "Signer", "الموقّع",
     "Ticks the statement (for example \"I confirm the quantities available in store are correct\"). The app checks a signature image is saved.",
     "يؤشر على الإقرار، مثل «أقر بأن الكميات المتوفرة في المستودع صحيحة»، ويتحقق التطبيق من وجود صورة توقيع محفوظة.", "D-06, Q-25"),
    ("2", "Email 6-digit code", "إرسال رمز من ست خانات", "PR system", "نظام الطلبات",
     "Sends a one-time code to the signer's Microsoft 365 address from the shared mailbox.",
     "يرسل رمزًا لمرة واحدة إلى بريد الموقّع في Microsoft 365 من صندوق البريد المشترك.", "D-03, D-09, Q-24"),
    ("3", "Enter code", "إدخال الرمز", "Signer", "الموقّع", "Types or pastes the code.", "يكتب الرمز أو يلصقه.", "D-03"),
    ("4", "Code correct and not expired?", "هل الرمز صحيح وما زال صالحًا؟", "PR system", "نظام الطلبات",
     "Checks the code and its 10-minute validity.", "يتحقق من الرمز ومن أنه ما زال ضمن مدة الصلاحية، وهي عشر دقائق.", "Q-24"),
    ("5", "Record signature", "تسجيل التوقيع", "PR system", "نظام الطلبات",
     "Stores the content fingerprint, time, IP address, device and signature image against this revision.",
     "يحفظ بصمة المحتوى والوقت وعنوان IP والجهاز وصورة التوقيع مرتبطة بهذه النسخة من الطلب.", "D-01"),
    ("6", "Fewer than 5 wrong tries?", "هل المحاولات الخاطئة أقل من خمس؟", "PR system", "نظام الطلبات",
     "Yes: the signer tries again. No: signing is locked.", "إن كانت أقل يعيد الموقّع المحاولة، وإلا يُوقف التوقيع.", "Q-24"),
    ("7", "Lock signing", "إيقاف التوقيع", "PR system", "نظام الطلبات",
     "Locks signing for this user for 15 minutes and alerts them by email.", "يوقف التوقيع لهذا المستخدم ربع ساعة وينبهه بالبريد.", "Q-24"),
]

STILL_TO_MODEL = [
    ("Suppliers: who can be used, how they are added and checked.", "الموردون: من يُعتمد منهم، وكيف يُضاف المورد ويُتحقق منه."),
    ("Quotations: requests for quotation, comparison, choosing a supplier.", "عروض الأسعار: طلبها والمقارنة بينها واختيار المورد."),
    ("Purchase order: creation, approval, sending to the supplier.", "أمر الشراء: إنشاؤه واعتماده وإرساله إلى المورد."),
    ("Receipt: goods received on site or in store, partial deliveries, returns.", "الاستلام: استلام البضاعة في الموقع أو المستودع، والتسليم الجزئي، والمرتجعات."),
    ("Supplier invoice: matching against PO and receipt.", "فاتورة المورد: مطابقتها مع أمر الشراء والاستلام."),
    ("Year-end output for accounting (D-23).", "مخرجات نهاية السنة للمحاسبة (D-23)."),
]
