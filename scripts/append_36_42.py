# -*- coding: utf-8 -*-
"""Append batch-4 record + structural audit findings to both docs (idempotent, raw strings)."""
import io

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
LEDGER = ROOT + r"\REEWII-外链台账-2026-12-17.md"
MASTER = ROOT + r"\SEO-GEO-网站与外链资产总清单-2026-12-18.md"


def append(path, marker, block):
    s = io.open(path, encoding="utf-8").read()
    if marker in s:
        print("skip:", marker); return
    io.open(path, "w", encoding="utf-8").write(s.rstrip() + "\n\n" + block.strip() + "\n")
    print("appended:", marker)


append(LEDGER, "SEC-36-42", r"""
## §36.42 集合层补齐第二轮：正文累计 65 篇 + 结构问题取证（2026-12-20）

<!-- SEC-36-42 -->

### 一、本轮写入（全部读回校验）

| 项 | 数量 | 结果 |
|---|---|---|
| 集合正文（手写，先取真实在售商品） | 29 | 29/29 读回一致，73-90 词 |
| 修复自动生成 Meta Description 病句 | 7 | 7/7（含 `outdoor`） |
| 补 `outdoor` 集合 SEO title | 1 | `Outdoor Furniture & Patio Decor | ReeWii` |

- 第四批 29 个：`christmas-stocking-holders`、`canning`、`specialty-cookware`、`fondue`、`lids`、
  `steamers`、`electric-kettles`、`meat-grinders`、`lunch-boxes`、`pots-pans`、`toaster-oven-cookware`、
  `tea-kettles`、`griddles`、`cooktops`、`appliance-cooktops-ovens`、`juicers`、`iced-tea-machines`、
  `fall-wreaths`、`fall-bed-throws`、`fall-front-door`、`christmas-pillows-throws`、`au-gratin-pans`、
  `fall-artificial-trees`、`outdoor-doormats`、`fall-table-runners`、`tagines`、`ice-cream-machines`、
  `combination-water-boilers-warmers`、`thanksgiving-decor`。
- **累计 65 篇集合正文**（14 + 13 + 9 + 29）。全站 1,008 个集合中，SEO title/description 覆盖 **1,008/1,008**；
  仍无可用正文的 79 个（清单 `dist\collections_still_thin.json`），其中 30 个是 `desc=0` 的 style × room 家具集合。
- 自动生成的 Meta Description 里"including {商品名}"有 6 条把商品名截断成病句
  （`appliance-juicers-ice-makers` 只剩 "1"、`appliance-mixers-grinders` 只剩 "Classic Series 4"），已逐条换成手写描述。

### 二、环境变更（重要）

本地代理 `127.0.0.1:7890` 已关闭（进程不存在），本轮所有 API 调用走**直连**。Admin API 不依赖出口 IP，
写入正常；**站外账号（Blogger/Substack/Dev.to 等）仍需代理在线时的美国 IP 23.247.137.192**。
为此新增 `scripts\rwsock.py`：先探测 7890，通则走代理隧道，不通则直连，已有脚本统一改为调用它。

### 三、集合结构审计（只取证，未动手）

`scripts\audit_collection_overlap.py` 对 117 个集合各取前 250 个商品 ID 做两两重叠：

- **完全重复（同一批商品两个页）**：`fall-gifts` = `fall-gift-basket`（20/20）；
  `fall-kitchen-textiles` = `fall-dish-cloths-dish-towels`（11/11）。
- **近乎重复**：`contemporary-dining-room-furniture` 与 `contemporary-kitchen-furniture` 48 件里重 47；
  `mid-century-modern-dining-room-furniture` 与 `...-kitchen-furniture` 41 件里重 38；
  `farmhouse-dining-room-furniture` 与 `...-kitchen-furniture` 48 件里重 41。
- **子集关系（父/子页，属正常但会稀释权重）**：`electric-kettles` ⊂ `kettles-tea-machines`、
  `appliance-juicers-ice-makers` ⊃ `ice-makers` 与 `juicers`、`balloons` ∩ `party-packs` 250/250。
- **错标（主类型与集合名不符）**：`blenders` 72% 是 Meat Grinders；`contemporary-living-room-furniture` 88% 是 Lighting Fixtures；
  `industrial-living-room-furniture` 51% 是 Lighting Fixtures；`fall-tablescape-dining` 62% 是 Flameless Candles；
  `espresso-machines` 里是滴滤机与咖啡桶；`food-sanitizer` 里是 3 台蒸馏水机。

结论：这批问题不是文案能救的，**必须先合并重复集合（301 + 删除）或改选品规则**，再写正文。
""")

append(MASTER, "SEC-0-15-B4", r"""
<!-- SEC-0-15-B4 -->

- 集合正文第四批 29 篇上线（读回 29/29）。**累计 65 篇，全站 1,008 个集合 SEO 覆盖 1,008/1,008。**
- 仍无正文 79 个（`dist\collections_still_thin.json`），其中 30 个为 `desc=0` 的 style × room 集合，等结构决策。
- 修复 6 条商品名截断的 Meta Description，另补 `outdoor` 的 SEO title。
- 结构问题（待决策）：`fall-gifts`=`fall-gift-basket`、`fall-kitchen-textiles`=`fall-dish-cloths-dish-towels` 完全重复；
  contemporary / mid-century / farmhouse 的 dining 与 kitchen 集合重合 85-98%；`blenders`（72% 绞肉机）、
  `contemporary-living-room-furniture`（88% 灯具）等 6 个集合名实不符。
- 环境：本地代理已关，脚本改走 `rwsock.py` 自适应（有代理用代理，无则直连）。站外账号仍必须美国 IP。
- 遗留：238 个集合 SEO title 超过 60 字符（既有文案，非本轮生成），是否统一压到 60 以内待定。
""")
