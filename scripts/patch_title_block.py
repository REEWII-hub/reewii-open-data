# -*- utf-8 -*-
"""Collapse the <title> block in layout/theme.liquid to one line so the rendered title has no stray newlines."""
import io, re, sys

PATH = r"theme_snapshot\pdp\layout__theme.liquid"
s = io.open(PATH, encoding="utf-8", newline="").read()
NEW = (
    '<title>{%- if rw_seo_title != blank -%}{{- rw_seo_title -}}{%- else -%}{{ page_title }}'
    '{%- if current_tags %} &ndash; tagged "{{ current_tags | join: \', \' }}"{% endif -%}'
    '{%- if current_page != 1 %} &ndash; Page {{ current_page }}{% endif -%}'
    '{%- if page_title.size < 49 -%}{%- unless page_title contains shop.name %} &ndash; {{ shop.name }}{% endunless -%}{%- endif -%}'
    '{%- endif -%}</title>'
)
m = re.search(r"(?s)<title>.*?</title>", s)
if not m:
    sys.exit("no title block")
old = m.group(0)
if old == NEW:
    print("already compact"); sys.exit(0)
s2 = s[:m.start()] + NEW + s[m.end():]
io.open(PATH, "w", encoding="utf-8", newline="").write(s2)
print("replaced %d chars -> %d chars; file %d -> %d" % (len(old), len(NEW), len(s), len(s2)))
print("newline inside title now:", "\n" in NEW)
