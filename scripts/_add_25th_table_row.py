# -*- coding: utf-8 -*-
"""补第 25 张表（lighting-placement）到 docs/index.html 的表清单，并修 cfpages 镜像注记里的 24 tables。"""
import io
import os
import re

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
DOC = os.path.join(ROOT, "docs", "index.html")
LI = ('    <li><a href="https://reewii.com/pages/lighting-placement" target="_blank" rel="noopener">'
      'Lighting Placement Heights</a> <span class="n">12 rows</span></li>\n')

d = io.open(DOC, encoding="utf-8", newline="").read()
i = d.find('<section class="alltables">')
j = d.find("</ul>", i)
seg = d[i:j]
print("list rows before:", seg.count("<li>"), "| has lighting:", "lighting-placement" in seg)

if "lighting-placement" not in seg:
    # 插在 Accounting/Closet 之类最后一项之后，保持与其它行同样缩进
    d = d[:j] + LI + d[j:]

# 页面上其它 "24" 口径
for pat in (r"\bBrowse 24 open tables\b", r"<li><b>24</b>tables</li>", r"\b24 open tables\b"):
    if re.search(pat, d):
        d = re.sub(pat, lambda m: m.group(0).replace("24", "25"), d)
        print("fixed stat:", pat)

io.open(DOC, "w", encoding="utf-8", newline="").write(d)
i = d.find('<section class="alltables">')
j = d.find("</ul>", i)
print("list rows after:", d[i:j].count("<li>"), "| has lighting:", "lighting-placement" in d[i:j])
print("rows sum hint: 25 tables listed =>", d.count("rows</span></li>"))

# cfpages 注记
P = os.path.join(ROOT, "scripts", "differentiate_mirrors.py")
t = io.open(P, encoding="utf-8").read()
print("differentiate 'the 24 tables':", t.count("the 24 tables"))
t2 = t.replace("the 24 tables", "the 25 tables")
if t2 != t:
    io.open(P, "w", encoding="utf-8").write(t2)
    print("cfpages note fixed")
