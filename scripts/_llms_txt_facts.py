# -*- coding: utf-8 -*-
"""检查 llms.txt 是否覆盖购物侧关键事实（发货地、运费、退货、品类、尺寸数据），并列出目录结构。"""
import re
import urllib.request

OP = urllib.request.build_opener(urllib.request.ProxyHandler({}))
UA = {"User-Agent": "Mozilla/5.0", "Cache-Control": "no-cache"}
txt = OP.open(urllib.request.Request("https://reewii.com/llms.txt?cb=1", headers=UA), timeout=120).read().decode("utf-8", "ignore")
print("长度:", len(txt), "| 行数:", txt.count("\n"))

print("\n=== 标题结构 ===")
for ln in txt.split("\n"):
    if ln.startswith("#"):
        print("  ", ln[:110])

KEYS = ["El Monte", "free shipping", "no minimum", "30 days", "30-day", "return", "refund",
        "business days", "white glove", "assembly", "warranty", "CC BY 4.0", "25 "]
print("\n=== 关键事实命中 ===")
low = txt.lower()
for k in KEYS:
    idx = low.find(k.lower())
    print("  %-14s %s" % (k, ("✓ " + txt[max(0, idx - 60):idx + 90].replace("\n", " ")) if idx >= 0 else "✗ 未出现"))
