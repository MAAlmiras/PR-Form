# Project conventions

- Write all project documents (concept board, PRD, process maps, plans, reviews, reports) as self-contained HTML files under `docs/`, not Markdown.
- Every document follows the Almiras design system (artifact "Almiras" design system: navy, sand, orange for emphasis only; Bricolage Grotesque for English headlines, HT Rakik for Arabic headlines and all body text) and is bilingual, English and Arabic, with a language switch.
- Arabic text is written natively in simple Modern Standard Arabic (use the arabic-writer skill): no em dashes, no word-for-word translation.
- Documents are generated: edit the content in `tools/docs/*_content.py`, then run `python tools/docs/build_docs.py` (needs `pip install -r tools/requirements.txt`; Playwright uses the preinstalled Chromium).
- Process maps are BPMN 2.0: defined in `tools/docs/process_content.py`, drawn as inline SVG in the HTML, and exported as `.bpmn` XML (English and Arabic) in `docs/bpmn/`.
- The only Markdown files allowed are this `CLAUDE.md` and installed skills under `.claude/skills/`, because the tooling requires them.
- Start every session by reading `docs/concept.html` (and `docs/prd.html` once it exists).
