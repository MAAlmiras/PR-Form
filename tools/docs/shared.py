"""Shared shell for project documents: Almiras design system, bilingual English / Arabic.

Every page is a single self-contained HTML file (fonts and logos embedded) with both
languages in the source. A CSS-only switch shows one language at a time, so the page
works without JavaScript; a tiny script only remembers the choice.

Design system rules applied (Almiras README):
  navy carries the brand, sand gives warmth, orange only for emphasis and indicators;
  English headlines Bricolage Grotesque Bold, Arabic headlines HT Rakik SemiBold,
  body HT Rakik; Arabic body 17px / 1.9; no coloured strips on cards; sentence case.
"""
from __future__ import annotations

import base64
import html as _html
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BRAND = ROOT / "prototype" / "pdf" / "brand"


def _uri(path: Path, mime: str) -> str:
    return f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode()


def esc(s: str) -> str:
    return _html.escape(s, quote=True)


_RID = __import__("re").compile(r"(?<![-\w>])([A-Z]{1,4}-\d+[a-z]?)(?![-\w])")


def rid(html: str) -> str:
    """Keep codes like D-08 or PM-03 whole and isolated inside Arabic text (no break at the hyphen,
    correct bracket order). Only for HTML text, never for SVG."""
    return _RID.sub(r'<bdi class="rid">\1</bdi>', html)


def L(en: str, ar: str, raw: bool = False) -> str:
    """Inline bilingual text. raw=True when the strings already contain markup."""
    e, a = (en, ar) if raw else (esc(en), esc(ar))
    return f'<span class="en" lang="en">{e}</span><span class="ar" lang="ar" dir="rtl">{rid(a)}</span>'


def B(tag: str, en: str, ar: str, cls: str = "", raw: bool = False) -> str:
    """Block bilingual element: one element per language."""
    e, a = (en, ar) if raw else (esc(en), esc(ar))
    a = rid(a)
    c = f" {cls}" if cls else ""
    return (f'<{tag} class="en{c}" lang="en">{e}</{tag}>'
            f'<{tag} class="ar{c}" lang="ar" dir="rtl">{a}</{tag}>')


CSS = r"""
@font-face{font-family:"HT Rakik";font-weight:400;src:url(__RAKIK400__) format("woff2")}
@font-face{font-family:"HT Rakik";font-weight:600;src:url(__RAKIK600__) format("woff2")}
@font-face{font-family:"Bricolage Grotesque";font-weight:700;src:url(__BRIC700__) format("truetype")}
:root{color-scheme:light dark;
--navy:#0b2a3c;--sand:#ffeee8;--orange:#df5323;--red-700:#9b3317;
--surface:light-dark(#ffffff,#0b2a3c);--surface-sand:light-dark(#ffeee8,#081c26);
--ink:light-dark(#0b2a3c,#ffeee8);--ink-muted:light-dark(#5e7580,#a7b4b9);
--line:light-dark(#d9dfe2,#23485c);--warn:light-dark(#9b3317,#efa78b)}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}
html,body{margin:0}
body{background:var(--surface);color:var(--ink);font:400 15px/1.6 "HT Rakik",system-ui,sans-serif}
.lang-radio{position:absolute;opacity:0;pointer-events:none}
/* language switch: CSS only */
body:not(:has(#lang-ar:checked)) .ar{display:none!important}
body:has(#lang-ar:checked) .en{display:none!important}
body:has(#lang-ar:checked) .doc{direction:rtl;font-size:17px;line-height:1.9}
.ar{font-family:"HT Rakik","Geeza Pro",Tahoma,sans-serif}
h1,h2,h3{font-family:"Bricolage Grotesque","HT Rakik",system-ui,sans-serif;font-weight:700;letter-spacing:-.02em;margin:0}
h1 .ar,h2 .ar,h3 .ar,h1.ar,h2.ar,h3.ar{font-family:"HT Rakik",sans-serif;font-weight:600;letter-spacing:0}
h1{font-size:clamp(30px,5vw,40px);line-height:1.1}
h1 .ar{font-size:clamp(30px,5vw,38px);line-height:1.35}
h2{font-size:24px;line-height:1.2;margin:52px 0 10px}
h2 .ar{line-height:1.45}
h3{font-size:18px;line-height:1.25;margin:28px 0 8px}
code{font-size:.9em;direction:ltr;unicode-bidi:isolate}
bdi.rid{white-space:nowrap;direction:ltr;unicode-bidi:isolate}
a{color:inherit}
.band{padding-left:max(5vw,16px,env(safe-area-inset-left,0px));padding-right:max(5vw,16px,env(safe-area-inset-right,0px))}
.wrap{max-width:1240px;margin:0 auto}
.top{background:var(--navy);color:var(--sand);padding-block:22px 34px}
.bar{display:flex;justify-content:space-between;align-items:center;gap:16px;flex-wrap:wrap;margin-bottom:28px}
.bar img{height:30px;display:block}
.switch{display:inline-flex;background:rgba(255,238,232,.1);border-radius:999px;padding:3px}
.switch label{cursor:pointer;padding:6px 16px;border-radius:999px;font-weight:600;font-size:14px;color:#a7b4b9;min-height:36px;display:inline-flex;align-items:center}
body:not(:has(#lang-ar:checked)) .switch label[for=lang-en],body:has(#lang-ar:checked) .switch label[for=lang-ar]{background:var(--sand);color:var(--navy)}
body:has(.lang-radio:focus-visible) .switch{outline:2px solid var(--orange);outline-offset:2px}
.top p{color:#a7b4b9;max-width:75ch;margin:10px 0 0}
.meta{display:flex;flex-wrap:wrap;gap:6px 22px;margin-top:18px;font-size:14px;color:#a7b4b9}
.meta b{color:var(--sand);font-weight:600}
.meta a{color:var(--sand)}
.docnav{display:flex;flex-wrap:wrap;gap:8px;margin-top:20px}
.docnav a{color:var(--sand);text-decoration:none;font-size:14px;font-weight:600;border:1px solid rgba(255,238,232,.25);border-radius:999px;padding:6px 14px}
.docnav a[aria-current=page]{background:var(--sand);color:var(--navy);border-color:var(--sand)}
main.band{padding-block:8px 72px}
p.lead{max-width:80ch;color:var(--ink-muted);margin:0 0 14px}
.scroll{overflow-x:auto}
table{width:100%;border-collapse:collapse;font-size:15px;margin-top:12px}
th{text-align:start;font-weight:600;background:var(--surface-sand);padding:9px 12px;border-bottom:1px solid var(--ink)}
td{padding:9px 12px;border-bottom:1px solid var(--line);vertical-align:top;text-align:start}
td.id{white-space:nowrap;font-weight:600;direction:ltr;unicode-bidi:isolate}
td.refs{font-size:13px;color:var(--ink-muted);white-space:nowrap}
.c{text-align:center!important}
.panel{background:var(--surface-sand);border-radius:14px;padding:16px 20px}
.panel ul{margin:6px 0 0;padding-inline-start:20px}
.tag{display:inline-flex;align-items:center;gap:6px;font-size:13px;font-weight:600;white-space:nowrap}
.tag::before{content:"";width:8px;height:8px;border-radius:50%;background:var(--line)}
.tag.now::before{background:var(--orange)}
.tag.prd::before{background:var(--ink)}
.tag.later{color:var(--ink-muted)}
.tag.done{color:var(--ink-muted)}
.tag.done::before{background:none;border:1.5px solid var(--ink-muted);box-sizing:border-box}
.tag.revised::before{background:var(--orange)}
.counts{display:flex;flex-wrap:wrap;gap:10px;margin-top:20px}
.counts div{background:rgba(255,238,232,.08);border-radius:12px;padding:10px 16px}
.counts b{display:block;font:700 26px/1.2 "Bricolage Grotesque",sans-serif;color:var(--sand)}
.counts span{font-size:14px;color:#a7b4b9}
footer{color:var(--ink-muted);font-size:14px;margin-top:48px}
@media(max-width:600px){table{font-size:14px}th,td{padding:8px 6px}h2{margin-top:40px}}
@media print{.switch,.docnav{display:none}}
"""

DOCS = [
    ("concept.html", "Concept board", "لوحة المفهوم"),
    ("prd.html", "PRD: phase 1", "وثيقة المتطلبات: المرحلة الأولى"),
    ("review-prd-v0.1.html", "PRD review", "مراجعة الوثيقة"),
    ("plan-phase1.html", "Implementation plan", "خطة التنفيذ"),
    ("review-plan-gate.html", "Plan gate review", "مراجعة بوابة الخطة"),
    ("review-build-1a.html", "Build 1A review", "مراجعة البناء 1A"),
    ("process-procurement.html", "Process maps", "مخططات الإجراءات"),
    ("stakeholders.html", "Stakeholders", "أصحاب العلاقة"),
]

SCRIPT = """<script>
{
const r = document.getElementById("lang-ar"), e = document.getElementById("lang-en");
const apply = () => { const ar = r.checked; document.documentElement.lang = ar ? "ar" : "en"; document.documentElement.dir = ar ? "rtl" : "ltr"; };
try { if (localStorage.getItem("almiras-doc-lang") === "ar") r.checked = true; } catch (_) {}
apply();
[r, e].forEach(x => x.addEventListener("change", () => { apply(); try { localStorage.setItem("almiras-doc-lang", r.checked ? "ar" : "en"); } catch (_) {} }));
}
</script>"""


def page(file: str, title: tuple[str, str], intro: tuple[str, str], meta: list[tuple[str, str, str]],
         body: str, extra_head: str = "", extra_end: str = "", counts: str = "") -> str:
    """meta: list of (label_en, label_ar, value_html)."""
    css = (CSS.replace("__RAKIK400__", _uri(BRAND / "fonts/HTRakik-Regular.woff2", "font/woff2"))
              .replace("__RAKIK600__", _uri(BRAND / "fonts/HTRakik-SemiBold.woff2", "font/woff2"))
              .replace("__BRIC700__", _uri(BRAND / "fonts/BricolageGrotesque-Bold.ttf", "font/ttf")))
    logo_en = _uri(BRAND / "logos/almiras-logo-en-white.png", "image/png")
    logo_ar = _uri(BRAND / "logos/almiras-logo-ar-white.png", "image/png")
    nav = "".join(
        f'<a href="{f}"{" aria-current=page" if f == file else ""}>{L(en, ar)}</a>' for f, en, ar in DOCS)
    meta_html = "".join(f"<span>{L(le, la)} <b>{v}</b></span>" for le, la, v in meta)
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title[0])} · {esc(title[1])}</title>
<!-- Generated by tools/docs/build_docs.py. Edit the generator content, then rebuild. -->
<style>{css}</style>
{extra_head}
</head>
<body>
<input type="radio" name="lang" id="lang-en" class="lang-radio" checked aria-label="English">
<input type="radio" name="lang" id="lang-ar" class="lang-radio" aria-label="العربية">
<div class="doc">
<header class="top band"><div class="wrap">
  <div class="bar">
    <img class="en" src="{logo_en}" alt="Almiras"><img class="ar" src="{logo_ar}" alt="المراس">
    <div class="switch" role="group" aria-label="Language"><label for="lang-en">English</label><label for="lang-ar" lang="ar">العربية</label></div>
  </div>
  <h1>{L(*title)}</h1>
  {B("p", *intro)}
  <div class="meta">{meta_html}</div>
  {counts}
  <nav class="docnav" aria-label="Project documents">{nav}</nav>
</div></header>
<main class="band"><div class="wrap">
{body}
<footer>{L("Project documents are written in HTML, in English and Arabic (D-20, D-27). Almiras design system.", "تُكتب وثائق المشروع بصيغة HTML بالعربية والإنجليزية (D-20، D-27)، وفق نظام التصميم الخاص بالمراس.")}</footer>
</div></main>
</div>
{SCRIPT}
{extra_end}
</body>
</html>
"""


def table(headers: list[tuple[str, str]], rows: list[list[str]], cls: str = "", col_cls: list[str] | None = None) -> str:
    """rows are lists of ready HTML cells."""
    col_cls = col_cls or [""] * len(headers)
    th = "".join(f'<th class="{c}">{L(*h)}</th>' for h, c in zip(headers, col_cls))
    trs = "".join("<tr>" + "".join(f'<td class="{c}">{v}</td>' for v, c in zip(r, col_cls)) + "</tr>" for r in rows)
    return f'<div class="scroll"><table class="{cls}"><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table></div>'
