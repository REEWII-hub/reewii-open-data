# -*- coding: utf-8 -*-
"""Idempotently append section 36.47 to the ledger doc."""
import io

DOC = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"

BLOCK = r"""
---

## §36.47 模板正文清理第二至四批（30 篇）与新增重复簇

### 一、本轮替换的 30 个模板页

批次 9（`write_template_batch9.py`，10 篇）：`party-and-celebration-party-packs-and-favors`、`jar-candles-soy`、
`bedroom-furniture-sets-queen`、`home-office-desks-and-workstations`、`dining-and-kitchen-chairs-stools-and-benches`、
`dressers`、`sideboards-and-buffets-kitchen`、`wall-decor-and-plaques`、`lighted-and-neon-signs-marquee`、
`pillowcases-and-protectors`。

批次 10（`write_template_batch10.py`，11 篇）：`home-d-cor-home-fragrance`、`storage-shelving-and-bookcases`、
`dining-tables-round`、`wind-chimes-and-bells-chime`、`bath-and-laundry-bath-textiles`、`novelty-lamps-lantern`、
`furniture-sets`、`headboards`、`dining-tables-rectangular`、`artificial-plants-and-trees-tree`、
`artificial-plants-and-trees-flower`。

批次 11（`write_template_batch11.py`，9 篇）：`candles`、`jar-candles-gift`、
`outdoor-and-garden-fire-pits-and-grills`、`comforter-and-bedding-sets`、`bedding-and-textiles-bed-sheets`、
`balloons-foil`、`storage-bench`、`platform-beds-queen`、`wine-racks-and-cabinets`。

每篇 79–91 词，全部取自真实在售商品的具体规格（BTU 数、盎司数、英寸尺寸、承重磅数），写入后逐字符读回一致。
**模板正文 127 → 88 个，覆盖商品 33,230 → 10,200。**

### 二、本批新增的两个重复簇（未写，等合并/降级）

- `candles`（174）与 `jar-candles-soy`（370）、`jar-candles-gift`（141）三者的**前 250 件重叠均为 0**，
  是三个不同香型的独立选品，因此三个都写了正文（各写各的香型与规格，不共用句式）。
- `party-packs-and-favors`（143）与已写的 `party-and-celebration-party-packs-and-favors`（389）**重叠 87/143（61%）**，
  属同一批商品两个页面，未写正文，待合并。
- `holiday-decorations`（抽样 20 件里 17 件是户外水景喷泉）——选品完全错位，未写正文。
- `bed-sheets-2` 与 `bedding-and-textiles-bed-sheets`（20/20 平单床单）疑似重复，未写 `bed-sheets-2`。

### 三、当前全站状态

| 指标 | 数值 |
| --- | --- |
| 集合总数 | 1,008 |
| SEO 标题 > 60 字符 | 0 |
| SEO 标题重名 | 0 |
| 有可用正文（≥60 字符） | 970 |
| 空/过短正文 | 38 |
| 仍是模板正文 | 88（其中约 15 个属选品错配，需先改选品） |
| 正文平均词数 | 98 |
| 手写正文累计 | 106 篇 |

回滚依据：每批 `dist\template_rewrite_plan*.json` 内含 handle/id/旧词数/新正文；
旧模板正文可由 `find_template_bodies.py` 的判定规则与文档 §36.46 复原特征。
"""

if "§36.47 模板正文清理第二至四批" in io.open(DOC, encoding="utf-8").read():
    print("already appended, skip")
else:
    with io.open(DOC, "a", encoding="utf-8") as f:
        f.write(BLOCK)
    s = io.open(DOC, encoding="utf-8").read()
    print("appended. chars:", len(s), "| control chars:", sum(1 for c in s if ord(c) < 32 and c not in "\n\r\t"))
