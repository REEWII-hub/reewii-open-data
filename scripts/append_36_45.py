# -*- coding: utf-8 -*-
"""Idempotently append section 36.45 to the ledger doc."""
import io

DOC = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"

BLOCK = r"""
---

## §36.45 集合正文第四轮（18 篇）与重复页判定修正

### 一、本批正文（`scripts\write_thin_collection_copy7.py`，80–93 词，写入后逐字符读回一致）

`traditional-home-furniture`、`traditional-kitchen-furniture`、`industrial-bedroom-furniture`、
`industrial-kitchen-furniture`、`minimalist-bedroom-` / `minimalist-living-room-` /
`minimalist-dining-room-` / `minimalist-home-` / `minimalist-kitchen-furniture`、
`appliance-juicers-ice-makers`、`appliance-specialty`、`mixers`、`ice-makers`、
`holiday-occ-halloween`、`advent-calendars`、`fall-flameless-candles`、`fall-decor-over-50`、
`rustic-small-space-furniture`。

**累计 106 篇**（14+13+9+29+11+12+18），空描述集合 131 → **38**。

### 二、重复页判定修正（重要）

上一轮我用"名字像"推断 `shop-*` 与主集合是重复页，本轮按前 250 个商品 id 实测，结论要改：

| 对比 | 件数 | 前 250 件重叠 | 结论 |
| --- | --- | --- | --- |
| `bedroom` / `shop-bedroom` | 4647 / 3117 | 3 | 两套不同选品，**不是重复页** |
| `living-room` / `shop-living-room` | 1510 / 2694 | 5 | 不是重复页 |
| `dining-kitchen` / `dining-and-kitchen` | 1701 / 2946 | 0 | 不是重复页 |
| `office` / `home-office` | 396 / 317 | 165（66%） | 重度重叠，需合并或改选品 |
| `storage` / `shop-storage` | 1377 / 1851 | 180（72%） | 重度重叠，同上 |
| `lighting` / `shop-lighting` | 8624 / 4252 | 77（31%） | 部分重叠，可保留但需差异化 |
| `mid-century-modern-dining-room-furniture` / `...-kitchen-furniture` | 48 / 41 | 38 | 确认重复 |

即：6 组 `shop-*` 里只有 `office`、`storage`、`lighting` 三组需要处理，另外三组是真实的并行选品，
上一轮给它们做的"标题意图区分"是必要且正确的，但**不需要合并**。

### 三、确认整页重复（5 对，建议 301，未执行）

`fall-gifts` = `fall-gift-basket`（20/20）、`fall-kitchen-textiles` = `fall-dish-cloths-dish-towels`（11/11）、
`farmhouse-dining-room-furniture` ⊃ `farmhouse-kitchen-furniture`（41/48）、
`contemporary-dining-room-furniture` = `contemporary-kitchen-furniture`（47/48）、
`mid-century-modern-dining-room-furniture` ⊃ `...-kitchen-furniture`（38/41）。

处置清单已单独成文：`ReeWii-集合重复与错配处置清单-2026-12-20.md`（含 301 目标页、重叠证据、
18 个选品错配集合的改法、剩余 38 个空正文集合的归类）。**301 不可逆，等人工确认后再执行。**

### 四、剩余 38 个空正文集合的构成

- 18 个选品与集合名不符（`contemporary-living-room` 42/48 灯具、`industrial-home` 7/24 吊链、
  `industrial-outdoor` 8/13 挂衣架、`kitchen` 19/48 绞肉机、`blenders` 72% 绞肉机、`leather-sofas`/`velvet-sofas`
  多为沙发套、`artificial-flowers`、`ornament-storage`、`fall-tablescape-dining` 等）——改选品再写。
- 9 个属上面 5 对重复页（两侧都空或留空等合并）。
- 其余为 SKU 过少（`dishwashers` 1 件、`food-sanitizer` 3 件、`espresso-machines` 4 件、`boho-kitchen` 4 件）
  或 `balloons` / `party-packs` 这类同一批商品互相重叠的大集合。
"""

if "§36.45 集合正文第四轮" in io.open(DOC, encoding="utf-8").read():
    print("already appended, skip")
else:
    with io.open(DOC, "a", encoding="utf-8") as f:
        f.write(BLOCK)
    s = io.open(DOC, encoding="utf-8").read()
    print("appended. chars:", len(s), "| control chars:", sum(1 for c in s if ord(c) < 32 and c not in "\n\r\t"))
