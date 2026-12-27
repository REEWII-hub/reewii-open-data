# -*- coding: utf-8 -*-
"""Idempotently append SEC-0-15-B5 to the asset-list doc."""
import io

DOC = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\SEO-GEO-网站与外链资产总清单-2026-12-18.md"

BLOCK = r"""
<!-- SEC-0-15-B5 -->

- **集合 SEO 标题全站收敛完成**：238 条超 60 字符的标题压到 22–59（`core[:49] + " | ReeWii"`，尾部弱词循环剥离，
  `& Word` 残尾整段丢弃，`360°` 移除保证纯 ASCII），166 条 `- ReeWii` 后缀统一为 `| ReeWii`，11 组 22 个重名集合
  改为意图不同但口径诚实的标题。终态复核：**1,008 个集合 0 条超 60、0 组重名、后缀 1,008/1,008 统一 `| ReeWii`**，
  238 条逐条读回值与计划完全一致。回滚依据为 `dist\title_rewrite_plan.json` / `suffix_normalise_plan.json` / `dup_title_fix_plan.json`。
- 集合正文新增 23 篇（批次 5：11 篇家居/节庆礼品与厨房小件；批次 6：12 篇 style × room 家具），全部写入后逐字符读回一致。
  **累计 88 篇手写正文，仍无正文的集合 79 -> 56。**
- 新证据：48 件的 17 个 style × room 集合**各自是独立商品集**（与 `rustic-dining` 重叠 0–7/48），此前"风格标签没维护"的怀疑不成立。
- 确认两对整页重复：`farmhouse-kitchen-furniture` ⊂ `farmhouse-dining-room-furniture`（41/48）、
  `contemporary-kitchen-furniture` = `contemporary-dining-room-furniture`（47/48）；这两对只给 dining 写正文，kitchen 留空等合并。
- 选品错配、故意不写正文：`contemporary-living-room-furniture`（42/48 灯具）、`contemporary-dining/kitchen`（42/48 卧室套装）、
  `mid-century-modern-living-room-furniture`（20/48 抽屉柜）、`kitchen`（19/48 绞肉机）。
- 剩余 56 个空正文集合里约 30 个属"选品错配或重复页"，需先改选品规则或做 301 合并（合并需人工拍板，不自行删除）。
"""

if "SEC-0-15-B5" in io.open(DOC, encoding="utf-8").read():
    print("already appended, skip")
else:
    with io.open(DOC, "a", encoding="utf-8") as f:
        f.write(BLOCK)
    s = io.open(DOC, encoding="utf-8").read()
    print("appended. chars:", len(s), "| control chars:", sum(1 for c in s if ord(c) < 32 and c not in "\n\r\t"))
