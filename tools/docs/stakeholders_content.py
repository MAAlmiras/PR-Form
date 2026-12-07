"""Stakeholder map and tables, English and Arabic. Edit here, then run build_docs.py."""
from __future__ import annotations

from shared import esc

W, H = 1120, 660
NAVY, SAND, MUTED, RED700, ORANGE = "#0b2a3c", "#ffeee8", "#5e7580", "#9b3317", "#df5323"

# boxes: (x, y, w, h, style, title, [lines])   style: sand | box | dash | dark
BOXES = [
    (60, 200, 260, 96, "sand", ("Applicants", "مقدّمو الطلبات"),
     [("Project and section managers,", "مديرو المشاريع والأقسام،"), ("HR, accounts and other departments", "والموارد البشرية والحسابات وغيرها")]),
    (60, 352, 260, 96, "sand", ("Store manager", "أمين المستودع"),
     [("Matches requests to stock,", "يطابق الطلبات بالمخزون"), ("receives and issues materials", "ويستلم المواد ويصرفها")]),
    (60, 504, 260, 96, "sand", ("Procurement manager", "مدير المشتريات"),
     [("Receives the signed request", "يستلم الطلب الموقّع"), ("by email; can return it", "بالبريد، ويستطيع إرجاعه")]),
    (60, 34, 260, 88, "box", ("Driver, technician, courier", "السائق أو الفني أو المندوب"),
     [("No account; signs notes with a", "بلا حساب، يوقّع المستندات"), ("finger on the store's phone", "بإصبعه على جوال المستودع")]),
    (440, 290, 250, 120, "dark", ("Procurement + store systems", "نظاما المشتريات والمستودع"),
     [("Two systems, each with its own", "نظامان لكل منهما قاعدة"), ("database; integrated, one sign-in", "بياناته، متكاملان بدخول واحد")]),
    (440, 40, 250, 88, "box", ("Super admin", "المشرف العام"),
     [("Technical admin, sees and", "المسؤول التقني، يطّلع على كل"), ("controls everything (D-12)", "شيء ويتحكم فيه (D-12)")]),
    (440, 520, 250, 88, "box", ("Viewers", "المطّلعون"),
     [("Finance, accounting and upper", "المالية والمحاسبة والإدارة"), ("management, read only", "العليا، للاطلاع فقط")]),
    (820, 40, 270, 96, "box", ("Microsoft 365", "Microsoft 365"),
     [("Sign-in for every user; shared", "الدخول لكل المستخدمين، وبريد"), ("mailbox sends codes and emails", "مشترك يرسل الرموز والتنبيهات")]),
    (820, 260, 270, 96, "box", ("Accounting", "المحاسبة"),
     [("Uses the procurement output", "تعتمد على مخرجات المشتريات"), ("at year end (D-23)", "في نهاية السنة (D-23)")]),
    (820, 420, 270, 88, "box", ("Suppliers, subsidiaries", "الموردون والشركات التابعة"),
     [("Deliver or collect materials;", "يسلّمون المواد أو يستلمونها،"), ("quotations and POs in phase 2", "والعروض والأوامر في المرحلة الثانية")]),
    (820, 550, 270, 80, "dash", ("Odoo (later phase)", "Odoo (مرحلة لاحقة)"),
     [("Accounting backend (D-24)", "النظام الخلفي للمحاسبة (D-24)")]),
]

# edges: (path d, class, marker_start, marker_end)   class: ln | lnd | hand
EDGES = [
    ("M110 296V352", "hand", False, True),
    ("M110 448V504", "hand", False, True),
    ("M300 504C340 470 340 330 300 296", "hand", False, True),
    ("M565 128V290", "ln", False, True),
    ("M320 248C380 248 400 320 440 322", "ln", False, True),
    ("M320 400H440", "ln", False, True),
    ("M320 552C390 552 410 420 470 410", "ln", False, True),
    ("M565 520V410", "ln", True, True),
    ("M820 100C760 110 720 220 670 290", "ln", True, True),
    ("M690 330H820", "ln", False, True),
    ("M690 390C740 400 770 450 820 460", "ln", True, True),
    ("M60 78H40V400H60", "ln", False, True),
    ("M690 400C760 430 760 560 820 585", "lnd", False, True),
]

# edge labels: (x, y, text, colour)
LABELS = [
    (120, 330, ("1 signs and sends", "١ يوقّع ويرسل"), RED700),
    (120, 482, ("2 sends lines to buy", "٢ يرسل بنود الشراء"), RED700),
    (214, 452, ("procurement returns", "المشتريات تُرجع"), RED700),
    (575, 196, ("creates companies,", "ينشئ الشركات"), NAVY),
    (575, 214, ("users, roles, settings", "والمستخدمين والأدوار"), NAVY),
    (330, 236, ("raises, signs, revises", "يرفع ويوقّع ويعدّل"), NAVY),
    (346, 390, ("stock check", "فحص المخزون"), NAVY),
    (362, 528, ("starts the purchase", "يبدأ الشراء"), NAVY),
    (575, 470, ("views", "اطلاع"), NAVY),
    (720, 200, ("sign-in, email", "الدخول والبريد"), NAVY),
    (700, 322, ("year-end output", "مخرجات نهاية السنة"), NAVY),
    (752, 404, ("delivery notes", "مستندات الحركة"), NAVY),
    (66, 146, ("signs on the spot", "يوقّع في الموقع"), NAVY),
    (742, 540, ("sync", "مزامنة"), MUTED),
]
COMPANY = (24, 150, 330, 480, ("Inside each company (for example Lizam Construction)", "داخل كل شركة (مثل لزام للمقاولات)"))


def map_svg(lang: str) -> str:
    ar = lang == "ar"
    i = 1 if ar else 0
    mx = (lambda x: W - x) if ar else (lambda x: x)
    anchor = ' text-anchor="start" direction="rtl"' if ar else ""  # in RTL, start is the right edge
    o = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="{esc(("Stakeholder relationship map", "خريطة العلاقة بين أصحاب العلاقة")[i])}" xmlns="http://www.w3.org/2000/svg">',
         f'<defs><marker id="ar-{lang}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="{NAVY}"/></marker>'
         f'<marker id="ar2-{lang}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="{ORANGE}"/></marker></defs>',
         '<style>text{font-family:"HT Rakik",system-ui,sans-serif;fill:#0b2a3c}.t{font-weight:600;font-size:16px}.s{font-size:13px;fill:#5e7580}.e{font-size:13px;paint-order:stroke;stroke:#fff;stroke-width:5px}</style>']
    x, y, w, h, title = COMPANY
    o.append(f'<rect x="{mx(x + w) if ar else x}" y="{y}" width="{w}" height="{h}" rx="18" fill="none" stroke="{NAVY}" stroke-width="1.2" stroke-dasharray="3 5"/>')
    o.append(f'<text x="{mx(x + 20)}" y="{y + 28}" class="s"{anchor}>{esc(title[i])}</text>')
    # edges, mirrored as a group for Arabic
    o.append(f'<g transform="translate({W},0) scale(-1,1)">' if ar else "<g>")
    for d, cls, ms, me in EDGES:
        stroke = {"ln": f'stroke="{NAVY}" stroke-width="1.5"', "lnd": f'stroke="{MUTED}" stroke-width="1.5" stroke-dasharray="6 5"',
                  "hand": f'stroke="{ORANGE}" stroke-width="2.5"'}[cls]
        mk = f"ar2-{lang}" if cls == "hand" else f"ar-{lang}"
        o.append(f'<path d="{d}" fill="none" {stroke}{f" marker-start=\"url(#{mk})\"" if ms else ""}{f" marker-end=\"url(#{mk})\"" if me else ""}/>')
    o.append("</g>")
    for bx, by, bw, bh, style, title, lines in BOXES:
        rx = mx(bx + bw) if ar else bx
        fill = {"sand": f'fill="{SAND}" stroke="{NAVY}"', "box": f'fill="#fff" stroke="{NAVY}"',
                "dash": f'fill="#fff" stroke="{MUTED}" stroke-dasharray="6 5"', "dark": f'fill="{NAVY}" stroke="{NAVY}"'}[style]
        o.append(f'<rect x="{rx}" y="{by}" width="{bw}" height="{bh}" rx="14" {fill} stroke-width="1.5"/>')
        tc = f' style="fill:{SAND}"' if style == "dark" else ""
        sc = ' style="fill:#a7b4b9"' if style == "dark" else ""
        tx = mx(bx + 20)
        o.append(f'<text x="{tx}" y="{by + 32}" class="t"{anchor}{tc}>{esc(title[i])}</text>')
        for k, line in enumerate(lines):
            o.append(f'<text x="{tx}" y="{by + 56 + k * 19}" class="s"{anchor}{sc}>{esc(line[i])}</text>')
    for lx, ly, text, colour in LABELS:
        o.append(f'<text x="{mx(lx)}" y="{ly}" class="e"{anchor} style="fill:{colour}">{esc(text[i])}</text>')
    o.append("</svg>")
    return "".join(o)


KEY = [
    (f'<svg width="34" height="10" aria-hidden="true"><path d="M0 5h34" stroke="{ORANGE}" stroke-width="2.5"/></svg>', ("Hand-over of a request", "انتقال الطلب من شخص إلى آخر")),
    (f'<svg width="34" height="10" aria-hidden="true"><path d="M0 5h34" stroke="{NAVY}" stroke-width="1.5"/></svg>', ("In scope now", "ضمن النطاق الحالي")),
    (f'<svg width="34" height="10" aria-hidden="true"><path d="M0 5h34" stroke="{MUTED}" stroke-width="1.5" stroke-dasharray="6 5"/></svg>', ("Later, or still open", "لاحقًا، أو ما زال مفتوحًا")),
]

# (name, who, does, matters, scope(now|later|open), refs)
PEOPLE = [
    (("Applicant", "مقدّم الطلب"), ("Project and section managers; also HR, accounts, the store and other departments", "مديرو المشاريع والأقسام، ومعهم الموارد البشرية والحسابات والمستودع وغيرها"),
     ("Creates requests with attachments, signs them, corrects returned ones, can withdraw or cancel, sends someone to collect in-stock items", "ينشئ الطلبات بمرفقاتها ويوقّعها، ويصحح ما يُرجَع منها، ويستطيع سحبها أو إلغاءها، ويرسل من يستلم المواد المتوفرة"),
     ("Fast entry on a phone from site, even offline; knowing what comes from the store and what will be bought", "إدخال سريع من الجوال في الموقع ولو دون اتصال، ومعرفة ما سيُصرف من المستودع وما سيُشترى"), "now", "D-64, D-67, D-68, D-78, D-85"),
    (("Store manager", "أمين المستودع"), ("One store for now (D-54)", "مستودع واحد حاليًا (D-54)"),
     ("Confirms per line how much is available, signs and passes the request on; never returns it. Prepares goods received and material issue notes", "يؤكد لكل بند الكمية المتوفرة ويوقّع ويمرر الطلب دون أن يُرجعه، ويعدّ إيصالات الاستلام والصرف"),
     ("Quick stock check, search by name or code, clear list of what is waiting", "فحص سريع للمخزون، وبحث بالاسم أو الرقم، وقائمة واضحة بما ينتظره"), "now", "D-52, D-62, D-63, D-82"),
    (("General manager", "المدير العام"), ("Company general manager", "المدير العام للشركة"),
     ("Approves requests above a threshold and can return them, whole or line by line; phase 2", "يعتمد الطلبات التي تتجاوز الحد ويستطيع إرجاعها كاملة أو بنودًا منها، في المرحلة الثانية"),
     ("Only sees what needs a decision", "لا يصله إلا ما يحتاج قرارًا"), "later", "D-65, D-96"),
    (("Procurement manager", "مدير المشتريات"), ("Per company", "في كل شركة"),
     ("Receives the signed request by email, does not sign it, can return the whole request or single lines; starts the purchase (phase 2)", "يستلم الطلب الموقّع بالبريد دون أن يوقّع عليه، ويستطيع إرجاعه كاملًا أو بنودًا منه، ثم يبدأ الشراء (المرحلة الثانية)"),
     ("Clean, signed requests with only the lines still to buy", "طلبات موقّعة ونظيفة لا تضم إلا ما يلزم شراؤه"), "now", "D-53, D-63, D-66"),
    (("Delegate", "المفوَّض"), ("A colleague chosen from the Microsoft 365 directory", "زميل يُختار من دليل Microsoft 365"),
     ("Acts on a user's behalf until the delegation expires; every action is recorded", "يتصرف نيابة عن المستخدم حتى انتهاء التفويض، ويُسجَّل كل ما يفعله"),
     ("Clear notice by email of what they can do and until when", "بريد واضح بما يستطيع فعله وحتى متى"), "now", "D-60, A-26"),
    (("Driver, technician, courier", "السائق أو الفني أو المندوب"), ("Delivers to the store, or collects from it for a project", "يسلّم المواد إلى المستودع، أو يستلمها منه لصالح مشروع"),
     ("Inspects the materials, signs the note with a finger on the store's phone and has a photo taken; has no account", "يفحص المواد ويوقّع الإيصال بإصبعه على جوال المستودع وتُلتقط له صورة، ولا يملك حسابًا"),
     ("Signing takes seconds, on the spot", "توقيع سريع في المكان نفسه"), "now", "D-39, D-77"),
    (("Super admin", "المشرف العام"), ("The technical admin", "المسؤول التقني"),
     ("Records the group and its companies, users and roles, company settings and the platform mailboxes; reassigns a waiting step when someone is absent; loads the inventory from Excel; sees everything", "يسجّل المجموعة وشركاتها والمستخدمين والأدوار وإعدادات الشركات وصناديق بريد المنصة، ويعيد إسناد الخطوة المنتظرة عند غياب صاحبها، ويحمّل المخزون من Excel، ويطّلع على كل شيء"),
     ("Control, easy setup, clean data", "تحكم كامل وإعداد سهل وبيانات نظيفة"), "now", "D-12, D-50, D-58, D-65, D-76, D-83"),
    (("Viewers", "المطّلعون"), ("Finance, accounting and upper management", "المالية والمحاسبة والإدارة العليا"),
     ("Read-only view of requests, stock and reports", "اطلاع على الطلبات والمخزون والتقارير دون تعديل"),
     ("Oversight, stock value, spend", "الرقابة وقيمة المخزون والإنفاق"), "now", "D-61"),
    (("Suppliers, subsidiaries", "الموردون والشركات التابعة"), ("External companies and group companies", "شركات خارجية وشركات من المجموعة"),
     ("Appear as the from or to party on store notes; subsidiaries can own stock kept in the store", "يظهرون طرفًا مرسلًا أو مستلمًا في إيصالات المستودع، ويمكن أن تملك الشركات التابعة مخزونًا محفوظًا فيه"),
     ("Clear records of what was handed over and who owns it", "توثيق واضح لما سُلّم ولمن ملكيته"), "now", "D-38, D-55, D-83"),
    (("Microsoft 365", "Microsoft 365"), ("System", "نظام"),
     ("Sign-in, the directory for delegation, and the shared mailbox for codes and notifications", "الدخول، ودليل الموظفين للتفويض، والبريد المشترك للرموز والتنبيهات"),
     ("Least-privilege access, limited to the shared mailbox", "أقل صلاحيات ممكنة، محصورة في البريد المشترك"), "now", "D-05, D-09, D-60"),
    (("Odoo", "Odoo"), ("System", "نظام"),
     ("Accounting backend in phase 3", "النظام الخلفي للمحاسبة في المرحلة الثالثة"),
     ("Clean, Odoo-ready data", "بيانات نظيفة وجاهزة للربط"), "later", "D-24, D-26"),
]

RACI_COLS = [("Applicant", "مقدّم الطلب"), ("Store manager", "أمين المستودع"),
             ("Procurement manager", "مدير المشتريات"), ("Driver or technician", "السائق أو الفني"), ("Systems", "الأنظمة"), ("Super admin", "المشرف العام")]
RACI = [
    (("Set up companies, users, roles, settings", "إعداد الشركات والمستخدمين والأدوار والإعدادات"), ["", "", "", "", "", "R"]),
    (("Load inventory from Excel", "تحميل المخزون من Excel"), ["", "C", "", "", "C", "R"]),
    (("Create and sign request", "إنشاء الطلب وتوقيعه"), ["R", "I", "", "", "C", ""]),
    (("Confirm what is available and sign", "تأكيد المتوفر والتوقيع"), ["I", "R", "", "", "C", ""]),
    (("Receive signed request", "استلام الطلب الموقّع"), ["I", "", "R", "", "C", ""]),
    (("Accept request (closes phase 1)", "قبول الطلب (يُغلق المرحلة الأولى)"), ["I", "", "A", "", "", ""]),
    (("Return request or lines", "إرجاع الطلب أو بنود منه"), ["I", "", "R", "", "", ""]),
    (("Correct, resubmit, withdraw or cancel", "التصحيح أو إعادة الإرسال أو السحب أو الإلغاء"), ["R", "I", "I", "", "", ""]),
    (("Reassign a waiting step (absence)", "إعادة إسناد خطوة منتظرة (غياب)"), ["", "I", "I", "", "", "R"]),
    (("Issue in-stock materials (material issue note)", "صرف المواد المتوفرة (إيصال صرف مواد)"), ["I", "R", "", "C", "C", ""]),
    (("Receive materials (goods received note)", "استلام المواد (إيصال استلام مواد)"), ["", "R", "I", "C", "C", ""]),
]
RACI_KEY = {"R": ("Does the work", "ينفّذ"), "A": ("Approves, accountable", "يعتمد ويتحمل المسؤولية"),
            "C": ("Consulted", "يُستشار"), "I": ("Informed", "يُبلَّغ")}
