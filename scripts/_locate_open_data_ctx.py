# -*- coding: utf-8 -*-
"""定位线上残存的 Open Data 属于哪个菜单（主菜单 / 锁定副本 / 抽屉）。"""
import re, sys, urllib.request

OP = urllib.request.build_opener(urllib.request.ProxyHandler({}))
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36",
      "Cache-Control": "no-cache", "Pragma": "no-cache"}


def get(u):
    return OP.open(urllib.request.Request(u, headers=UA), timeout=150).read().decode("utf-8", "ignore")


html = get("https://reewii.com/?cb=mx%s" % (sys.argv[1] if len(sys.argv) > 1 else "1"))
print("bytes", len(html))

for kw in ("main-menu-locked", '"main-menu"', "drawer"):
    print("%-18s %d" % (kw, html.count(kw)))

print("\n---- windows around 'Open Data' ----")
for m in re.finditer(r"Open Data", html):
    p = m.start()
    w = html[max(0, p - 700):p + 80]
    w = re.sub(r"\s+", " ", w)
    print("\n@%d ...%s" % (p, w[-700:]))
