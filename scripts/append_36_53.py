# -*- coding: utf-8 -*-
"""Idempotent append: section 36.53 (product meta descriptions batch 1+2)."""
import io, json, os

DOC = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"
BASE = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
MARK = "<!-- §36.53 -->"

b1 = json.load(io.open(BASE + r"\dist\product_meta_desc_batch1.json", encoding="utf-8"))
b2 = json.load(io.open(BASE + r"\dist\product_meta_desc_batch2.json", encoding="utf-8"))
tot = b1 + b2
mx = max(p["chars"] for p in tot)
avg = round(sum(p["chars"] for p in tot) / len(tot), 1)

BLOCK = MARK + r"""
## §36.53 商品 Meta Description 第二批（36 + 30 = 66 条）

- 范围：`dist\meta_desc_candidates.json` 前 66 位（PDP 正文 ≥700 字符、按正文长度降序）。品类集中在 Dressers / Nightstands / Dining Table Sets / Bathroom Vanities。
- 写法：品类 + 标题里可核实的规格（抽屉数、尺寸、门型、导轨类型）+ 一条可执行的测量或安装提醒；不写价格、不写排名与无据宣称、不使用句式模板。
- 长度：66 条全部 ≤160 字符（最长 %d，均长 %.1f）；其中 4 条首轮 161–164 已二次压短（150/152/153/142）。
- 写入：`productUpdate(seo.description)`，按商品 id 写入并逐条读回比对，66/66 一致、0 报错。
- 回滚依据：`dist\product_meta_desc_batch1.json`、`dist\product_meta_desc_batch2.json`（含 id / handle / 文案 / 字符数）。
- 全站剩余无 Meta 商品：7,788（起点 7,854）。
""" % (mx, avg)

doc = io.open(DOC, encoding="utf-8").read()
if MARK in doc:
    print("already appended")
else:
    io.open(DOC, "a", encoding="utf-8").write(BLOCK)
    print("appended, doc length ->", os.path.getsize(DOC))
