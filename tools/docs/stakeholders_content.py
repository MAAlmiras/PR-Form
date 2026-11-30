"""Stakeholder map and tables, English and Arabic. Edit here, then run build_docs.py."""
from __future__ import annotations

from shared import esc

W, H = 1120, 660
NAVY, SAND, MUTED, RED700, ORANGE = "#0b2a3c", "#ffeee8", "#5e7580", "#9b3317", "#df5323"

# boxes: (x, y, w, h, style, title, [lines])   style: sand | box | dash | dark
BOXES = [
    (60, 200, 260, 96, "sand", ("Requesters", "مقدّمو الطلبات"),
     [("Project and section managers,", "مديرو المشاريع والأقسام،"), ("HR, accounts and other departments", "والموارد البشرية والحسابات وغيرها")]),
    (60, 352, 260, 96, "sand", ("Store manager", "أمين المستودع"),
     [("Checks stock before anything", "يفحص المخزون قبل شراء"), ("is bought", "أي شيء")]),
    (60, 504, 260, 96, "sand", ("Procurement team", "فريق المشتريات"),
     [("Approves requests, then runs", "يعتمد الطلبات ثم يدير"), ("the procurement cycle", "دورة المشتريات")]),
    (440, 290, 250, 120, "dark", ("Procurement system", "نظام المشتريات"),
     [("Requests, signing, sealed PDFs,", "الطلبات والتوقيع والملفات المختومة"), ("audit trail, later the full cycle", "وسجل التدقيق، ثم الدورة كاملة")]),
    (440, 40, 250, 88, "box", ("Super admin", "المشرف العام"),
     [("Technical admin, sees and", "المسؤول التقني، يطّلع على كل"), ("controls everything (D-12)", "شيء ويتحكم فيه (D-12)")]),
    (440, 520, 250, 88, "dash", ("Management, audit", "الإدارة والمراجعة"),
     [("Read-only view, if needed (Q-07)", "اطلاع فقط عند الحاجة (Q-07)")]),
    (820, 40, 270, 96, "box", ("Microsoft 365", "Microsoft 365"),
     [("Sign-in for every user; shared", "الدخول لكل المستخدمين، وبريد"), ("mailbox sends codes and emails", "مشترك يرسل الرموز والتنبيهات")]),
    (820, 260, 270, 96, "box", ("Accounting", "المحاسبة"),
     [("Uses the procurement output", "تعتمد على مخرجات المشتريات"), ("at year end (D-23)", "في نهاية السنة (D-23)")]),
    (820, 420, 270, 88, "dash", ("Suppliers", "الموردون"),
     [("Quotations, POs, invoices (cycle", "عروض الأسعار وأوامر الشراء والفواتير"), ("still to be described)", "(لم تُوصف الدورة بعد)")]),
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
    ("M565 520V410", "lnd", False, True),
    ("M820 100C760 110 720 220 670 290", "ln", True, True),
    ("M690 330H820", "ln", False, True),
    ("M690 390C740 400 770 450 820 460", "lnd", True, True),
    ("M690 400C760 430 760 560 820 585", "lnd", False, True),
]

# edge labels: (x, y, text, colour)
LABELS = [
    (120, 330, ("1 signs and sends", "١ يوقّع ويرسل"), RED700),
    (120, 482, ("2 signs stock check", "٢ يوقّع فحص المخزون"), RED700),
    (214, 452, ("either returns", "أيٌّ منهما يُرجع"), RED700),
    (575, 196, ("creates companies,", "ينشئ الشركات"), NAVY),
    (575, 214, ("users, roles, settings", "والمستخدمين والأدوار"), NAVY),
    (330, 236, ("raises, signs, revises", "يرفع ويوقّع ويعدّل"), NAVY),
    (346, 390, ("stock check", "فحص المخزون"), NAVY),
    (362, 520, ("approves, signs,", "يعتمد ويوقّع"), NAVY),
    (362, 538, ("raises PO", "ويصدر أمر الشراء"), NAVY),
    (575, 470, ("views", "اطلاع"), MUTED),
    (720, 200, ("sign-in, email", "الدخول والبريد"), NAVY),
    (700, 322, ("year-end output", "مخرجات نهاية السنة"), NAVY),
    (752, 404, ("RFQs, POs", "عروض وأوامر شراء"), MUTED),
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
    (("Requester", "مقدّم الطلب"), ("Project and section managers; also HR, accounts and other departments", "مديرو المشاريع والأقسام، ومعهم الموارد البشرية والحسابات وغيرها"),
     ("Creates requests, signs them, revises returned requests, follows progress", "ينشئ الطلبات ويوقّعها، ويعدّل ما يُرجَع منها، ويتابع سيرها"),
     ("Fast entry on a phone from site, few steps, knowing where the request is", "إدخال سريع من الجوال في الموقع، بخطوات قليلة، ومعرفة مكان الطلب في كل لحظة"), "now", "D-13, D-14, Q-04, Q-05"),
    (("Store manager", "أمين المستودع"), ("One or more per company", "واحد أو أكثر في كل شركة"),
     ("Enters quantity available in store per line, signs or returns", "يدخل الكمية المتوفرة لكل بند، ثم يوقّع أو يُرجع الطلب"),
     ("Quick stock check, no retyping, clear list of what is waiting", "فحص سريع للمخزون دون إعادة كتابة، وقائمة واضحة بما ينتظره"), "now", "D-07, Q-08, Q-09, A-04"),
    (("Procurement team", "فريق المشتريات"), ("Per company", "في كل شركة"),
     ("Reviews, approves and signs; then runs the procurement cycle", "يراجع ويعتمد ويوقّع، ثم يدير دورة المشتريات"),
     ("Complete, approved requests; what remains to buy; audit trail", "طلبات مكتملة ومعتمدة، ومعرفة ما بقي للشراء، وسجل تدقيق"), "now", "D-07, D-21, Q-15"),
    (("Super admin", "المشرف العام"), ("The technical admin", "المسؤول التقني"),
     ("Creates companies, users and roles; sets company settings (logo, CR, colours); sees everything", "ينشئ الشركات والمستخدمين والأدوار، ويضبط إعدادات كل شركة (الشعار والسجل التجاري والألوان)، ويطّلع على كل شيء"),
     ("Control, easy setup, nothing hidden", "تحكم كامل وإعداد سهل ووضوح تام"), "now", "D-11, D-12, Q-03"),
    (("Accounting", "المحاسبة"), ("Group or company accountants", "محاسبو المجموعة أو الشركات"),
     ("Receives the procurement output at year end", "تستلم مخرجات المشتريات في نهاية السنة"),
     ("Complete, consistent data they can rely on", "بيانات مكتملة ومتسقة يمكن الاعتماد عليها"), "now", "D-23"),
    (("Management, audit", "الإدارة والمراجعة"), ("To be confirmed", "يُحدد لاحقًا"),
     ("Read-only view of requests and reports", "اطلاع على الطلبات والتقارير دون تعديل"),
     ("Oversight, cycle times, spend", "الرقابة، ومدة الدورة، وحجم الإنفاق"), "open", "Q-07"),
    (("Suppliers", "الموردون"), ("External companies", "شركات خارجية"),
     ("Receive requests for quotation and POs; send quotations and invoices", "تستلم طلبات عروض الأسعار وأوامر الشراء، وترسل العروض والفواتير"),
     ("Clear orders, timely payment", "أوامر واضحة وسداد في الموعد"), "later", "D-21"),
    (("Microsoft 365", "Microsoft 365"), ("System", "نظام"),
     ("Sign-in; shared mailbox sends email codes and notifications", "الدخول، وبريد مشترك يرسل الرموز والتنبيهات"),
     ("Least-privilege access, limited to the shared mailbox", "أقل صلاحيات ممكنة، محصورة في البريد المشترك"), "now", "D-05, D-09, A-01"),
    (("Odoo", "Odoo"), ("System", "نظام"),
     ("Accounting backend; receives procurement documents", "النظام الخلفي للمحاسبة، يستقبل مستندات المشتريات"),
     ("Clean, Odoo-ready data", "بيانات نظيفة وجاهزة للربط"), "later", "D-24, D-26"),
]

RACI_COLS = [("Requester", "مقدّم الطلب"), ("Store manager", "أمين المستودع"), ("Procurement", "المشتريات"),
             ("PR system", "نظام الطلبات"), ("Super admin", "المشرف العام"), ("Accounting", "المحاسبة")]
RACI = [
    (("Set up company, users, roles, settings", "إعداد الشركة والمستخدمين والأدوار والإعدادات"), ["", "", "", "", "R", ""]),
    (("Create and sign request", "إنشاء الطلب وتوقيعه"), ["R", "I", "", "C", "", ""]),
    (("Check stock and sign", "فحص المخزون والتوقيع"), ["I", "R", "I", "", "", ""]),
    (("Return a request", "إرجاع الطلب"), ["I", "R", "R", "", "", ""]),
    (("Revise and re-sign", "التعديل وإعادة التوقيع"), ["R", "I", "", "", "", ""]),
    (("Approve and sign", "الاعتماد والتوقيع"), ["I", "I", "A", "", "", ""]),
    (("Seal PDF and send to signers", "ختم ملف PDF وإرساله للموقّعين"), ["I", "I", "I", "R", "", ""]),
    (("Procurement cycle (to be described)", "دورة المشتريات (تُوصف لاحقًا)"), ["I", "", "R", "", "", "C"]),
    (("Year-end output", "مخرجات نهاية السنة"), ["", "", "R", "C", "", "A"]),
]
RACI_KEY = {"R": ("Does the work", "ينفّذ"), "A": ("Approves, accountable", "يعتمد ويتحمل المسؤولية"),
            "C": ("Consulted", "يُستشار"), "I": ("Informed", "يُبلَّغ")}
