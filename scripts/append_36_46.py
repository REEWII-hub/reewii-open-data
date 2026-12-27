# -*- coding: utf-8 -*-
"""Idempotently append section 36.46 to the ledger doc."""
import io

DOC = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"

BLOCK = r"""
---

## §36.46 模板正文盘查与入口页重写（新发现，规模最大的一块）

### 一、发现

用两条规则识别模板生成的正文（开头 `^(shop the|discover|browse|bring home|explore).*reewii`
且正文含 `dependable pieces designed for real homes` / `designed to bring lasting function and quiet style` /
`durable construction and details chosen for daily living` / `clean-lined and modern pieces built for real homes`
之一），全站命中 **127 个集合、覆盖 33,230 个商品**。这些页面正文 100–140 词，
但**开头 60 字符完全相同的就有 43 组、涉及 115 个集合**，属典型模板重复内容——
比空描述更伤，因为既不是空白也不是原创。脚本：`scripts\find_template_bodies.py`，
清单：`dist\template_bodies.json`。

### 二、本轮已重写 9 个高 SKU 入口页（`scripts\write_template_hubs8.py`）

`sale`（5,223 件）、`shop-bedroom`（3,117）、`bedding-and-textiles`（2,347）、
`bedroom-beds-and-bed-frames`（1,825）、`living-room-sofas-and-sectionals`（1,506）、
`outdoor-and-garden`（1,038）、`bedding-and-textiles-pillows-and-cushions`（871）、
`party-and-celebration-banners-and-photo-props`（526）、`lighting-string-and-led-lights`（424）。

每篇 82–90 词，全部基于该集合真实在售商品的具体规格（例如电动毯的 ETL 与 460 GSM、
14 英寸平台床的下方净空、79 英寸沙发床的睡长、太阳能串灯 80 英尺 240 灯珠），
写入后逐字符读回一致，9/9 无报错。

### 三、剩余 118 个模板页（按 SKU 排）

最大三个：`dining-and-kitchen`（2,946，抽样 20 件里 15 件是保温饭盒，**选品错配，不能写**）、
`bedding-and-textiles-bedding-and-blankets`（1,253，与已重写的 `bedding-and-textiles` 是同一批毯类，属父子重复）、
`living-room-chairs-and-seating`（415，抽样以折叠沙发床与床架为主，同样错配）。

结论：118 个里能直接写的约 100 个，需先改选品或合并的约 18 个。后续按 SKU 顺序继续，
每批 8–12 篇，同一流程（先取真实商品再写、写后读回比对）。
"""

if "§36.46 模板正文盘查" in io.open(DOC, encoding="utf-8").read():
    print("already appended, skip")
else:
    with io.open(DOC, "a", encoding="utf-8") as f:
        f.write(BLOCK)
    s = io.open(DOC, encoding="utf-8").read()
    print("appended. chars:", len(s), "| control chars:", sum(1 for c in s if ord(c) < 32 and c not in "\n\r\t"))
