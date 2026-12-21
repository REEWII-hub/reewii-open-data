# -*- coding: utf-8 -*-
"""docs/index.html 去 Dataverse：JSON-LD identifier/sameAs 改 Zenodo，正文链接改撤回说明。"""
import io, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(ROOT, "docs", "index.html")
h = io.open(p, "r", encoding="utf-8", newline="").read()
before = h.count("10.7910")

h = h.replace('"identifier":"10.7910/DVN/QESCI5"', '"identifier":"10.5281/zenodo.25448057"')
h = h.replace('"sameAs":["https://doi.org/10.7910/DVN/QESCI5"', '"sameAs":["https://doi.org/10.5281/zenodo.25243603"')
h = h.replace(
    '  Same data on <a href="https://doi.org/10.7910/DVN/QESCI5" target="_blank" rel="noopener">Harvard Dataverse</a>,',
    '  Same data in Zenodo (the Harvard Dataverse copy was withdrawn in December 2026),'
)
h = h.replace('"description":"24 tables of US furniture dimensions',
              '"description":"25 tables of US furniture dimensions')

io.open(p, "w", encoding="utf-8", newline="").write(h)
print("before=%d after=%d bytes=%d" % (before, h.count("10.7910"), len(h.encode("utf-8"))))
