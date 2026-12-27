# -*- coding: utf-8 -*-
"""确认首页 FAQ 区块在 HTML 里的位置与结构（是否在 footer 前、是否独立 section、问题行是否可折叠）。"""
import re
import urllib.request

OP = urllib.request.build_opener(urllib.request.ProxyHandler({}))
UA = {"User-Agent": "Mozilla/5.0", "Cache-Control": "no-cache"}
html = OP.open(urllib.request.Request("https://reewii.com/?cb=layout1", headers=UA), timeout=150).read().decode("utf-8", "ignore")

i_faq = html.find("Common Questions About Shopping at ReeWii")
i_foot = html.find("<footer")
print("FAQ 位置:", i_faq, "| footer 位置:", i_foot, "| 在 footer 之前:", 0 < i_faq < i_foot)

seg = html[max(0, i_faq - 3000):i_faq + 6000]
print("\n最近的 section id 属性:", re.findall(r'id="[^"]*shopify-section[^"]*"', seg)[-2:])
print("faq class 容器数:", seg.count('class="faq section-'))
print("问题行（heading）出现:", len(re.findall(r'faq__item', seg)))
print("details/summary 折叠:", seg.count("<details"), seg.count("<summary"))
print("\n片段预览:")
print(re.sub(r"\s+", " ", seg[max(0, 3000 - 1500):3000 + 900])[:1200])
