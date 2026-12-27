# -*- coding: utf-8 -*-
"""打印 robots.txt 里 Bytespider / meta-externalagent 两段上下文与 Sitemap 行。"""
import re
import urllib.request

OP = urllib.request.build_opener(urllib.request.ProxyHandler({}))
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)", "Cache-Control": "no-cache"}
txt = OP.open(urllib.request.Request("https://reewii.com/robots.txt?v=2", headers=UA),
              timeout=60).read().decode("utf-8", "ignore")
lines = txt.splitlines()
for i, ln in enumerate(lines):
    if re.search(r"(?i)(Bytespider|meta-externalagent)", ln):
        print("\n--- 行 %d ---" % (i + 1))
        for j in range(max(0, i - 4), min(len(lines), i + 6)):
            print("%4d | %s" % (j + 1, lines[j]))
print("\n=== Sitemap 行 ===")
for ln in lines:
    if ln.lower().startswith("sitemap"):
        print(" ", ln)
print("\n=== 末尾 12 行 ===")
for ln in lines[-12:]:
    print(" |", ln)
