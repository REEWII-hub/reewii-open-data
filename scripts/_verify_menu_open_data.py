# -*- coding: utf-8 -*-
"""线上复核：首页主菜单里是否还挂着 Open Data。"""
import io, re, sys, urllib.request

OP = urllib.request.build_opener(urllib.request.ProxyHandler({}))
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36",
      "Cache-Control": "no-cache", "Pragma": "no-cache"}


def get(u):
    return OP.open(urllib.request.Request(u, headers=UA), timeout=150).read().decode("utf-8", "ignore")


html = None
for cb in range(1, 4):
    try:
        html = get("https://reewii.com/?cb=menu%d" % cb)
        break
    except Exception as e:
        print("retry %d: %s" % (cb, str(e)[:60]))
if html is None:
    raise SystemExit("homepage fetch failed")

print("html bytes:", len(html))
# 1) 主菜单区块：找到 Furniture 那个 menu 容器
idx = html.find("Furniture")
print("first 'Furniture' at", idx)

occ = [m.start() for m in re.finditer(r"Open Data", html)]
print("'Open Data' 出现次数:", len(occ))
for p in occ[:10]:
    print("  ...", re.sub(r"\s+", " ", html[max(0, p - 120):p + 60]))

od = [m.start() for m in re.finditer(r"/pages/open-data", html)]
print("'/pages/open-data' 出现次数:", len(od))
for p in od[:10]:
    print("  ...", re.sub(r"\s+", " ", html[max(0, p - 120):p + 60]))
