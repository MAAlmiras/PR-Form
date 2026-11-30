"""Render BPMN 2.0 XML to static SVG with bpmn-js in headless Chromium.

The SVG is embedded straight into the HTML documents, so the diagrams show without
JavaScript, print well, and can be read by people and tools alike. Arabic diagrams get
proper right-to-left text: each label line is re-anchored and given direction="rtl".
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from playwright.sync_api import sync_playwright

from shared import BRAND, _uri

VENDOR = Path(__file__).resolve().parents[1] / "bpmn" / "vendor"

PAGE = """<!doctype html><html><head><meta charset="utf-8">
<style>
@font-face{font-family:"HT Rakik";font-weight:400;src:url(__R400__) format("woff2")}
@font-face{font-family:"HT Rakik";font-weight:600;src:url(__R600__) format("woff2")}
__CSS__
body{margin:0} .c{width:3200px;height:1600px}
</style>
<script>__JS__</script></head><body></body></html>"""

RENDER_JS = """async (jobs) => {
  await document.fonts.load('13px "HT Rakik"', 'abc');
  await document.fonts.load('13px "HT Rakik"', 'عربي');
  const out = {};
  for (const [key, xml, rtl] of jobs) {
    const el = document.createElement('div'); el.className = 'c'; document.body.appendChild(el);
    const v = new BpmnJS({container: el, textRenderer: {
      defaultStyle: {fontFamily: '"HT Rakik", Arial, sans-serif', fontSize: 13, lineHeight: 1.3},
      externalStyle: {fontFamily: '"HT Rakik", Arial, sans-serif', fontSize: 12, lineHeight: 1.3}}});
    await v.importXML(xml);
    if (rtl) {
      el.querySelectorAll('text').forEach(t => {
        const spans = [...t.querySelectorAll('tspan')];
        const widths = spans.map(s => s.getComputedTextLength());
        t.setAttribute('direction', 'rtl');
        t.style.direction = 'rtl';
        spans.forEach((s, i) => s.setAttribute('x', (parseFloat(s.getAttribute('x') || '0') + widths[i]).toFixed(1)));
      });
    }
    const {svg} = await v.saveSVG();
    out[key] = svg; v.destroy(); el.remove();
  }
  return out;
}"""


def _prefix_ids(svg: str, prefix: str) -> str:
    """Make ids unique per SVG so several diagrams can live in one page."""
    svg = re.sub(r'id="([^"]+)"', lambda m: f'id="{prefix}-{m.group(1)}"', svg)
    svg = re.sub(r'url\(#([^)]+)\)', lambda m: f'url(#{prefix}-{m.group(1)})', svg)
    svg = re.sub(r'href="#([^"]+)"', lambda m: f'href="#{prefix}-{m.group(1)}"', svg)
    return svg


def render(jobs: list[tuple[str, str, bool]]) -> dict[str, str]:
    """jobs: (key, bpmn_xml, rtl). Returns key -> inline-ready <svg>."""
    page = (PAGE.replace("__R400__", _uri(BRAND / "fonts/HTRakik-Regular.woff2", "font/woff2"))
                .replace("__R600__", _uri(BRAND / "fonts/HTRakik-SemiBold.woff2", "font/woff2"))
                .replace("__CSS__", (VENDOR / "diagram-js.css").read_text() + (VENDOR / "bpmn-js.css").read_text())
                .replace("__JS__", (VENDOR / "bpmn-navigated-viewer.production.min.js").read_text().replace("</script", "<\\/script")))
    with sync_playwright() as p:
        browser = p.chromium.launch()
        pg = browser.new_page()
        pg.set_content(page, wait_until="load")
        svgs = pg.evaluate(RENDER_JS, [list(j) for j in jobs])
        browser.close()
    result = {}
    for key, svg in svgs.items():
        svg = svg[svg.index("<svg"):]
        svg = _prefix_ids(svg, key)
        svg = svg.replace("<svg ", f'<svg role="img" aria-label="{key}" ', 1)
        result[key] = svg
    return result


if __name__ == "__main__":
    print(json.dumps(list(render([("t", "<bad/>", False)]).keys())))
